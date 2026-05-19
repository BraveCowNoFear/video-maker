from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from video_pipeline_common import cjk_count, read_json, segment_text, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--skip-ab-gate", action="store_true")
    return parser.parse_args()


def require_ab(root: Path, skip: bool) -> None:
    if skip:
        return
    path = root / "voice_jobs" / "qwen_ab_audition.json"
    if not path.exists():
        raise RuntimeError("Missing voice_jobs/qwen_ab_audition.json. Run generate_qwen_ab_audition.py and approve a variant.")
    data = read_json(path)
    if data.get("status") != "passed" or not data.get("selected_variant_id"):
        raise RuntimeError("qwen_ab_audition.json must have status=passed and selected_variant_id before master synthesis.")


def collect_text(root: Path) -> list[dict]:
    segments = read_json(root / "content" / "segments.json", [])
    items = [{"id": str(item.get("id") or f"s{idx:02d}"), "text": segment_text(item)} for idx, item in enumerate(segments, 1)]
    items = [item for item in items if item["text"]]
    if items:
        return items
    script = read_json(root / "content" / "script.json", {})
    beats = script.get("beats") if isinstance(script, dict) else []
    return [
        {"id": str(beat.get("id") or f"b{idx:02d}"), "text": str(beat.get("tts_text") or beat.get("spoken_text") or "").strip()}
        for idx, beat in enumerate(beats, 1)
        if str(beat.get("tts_text") or beat.get("spoken_text") or "").strip()
    ]


def estimate_feasibility(root: Path, text: str, qwen: dict) -> None:
    timeout = int(qwen.get("synthesis_timeout_sec") or 900)
    sec_per_cjk = float(qwen.get("estimated_runtime_sec_per_cjk_char") or 2.4)
    chars = cjk_count(text)
    estimated = max(chars, 1) * sec_per_cjk
    status = "passed" if estimated <= timeout else "blocked"
    write_json(
        root / "voice_jobs" / "qwen_feasibility.json",
        {
            "version": "v2",
            "status": status,
            "cjk_chars": chars,
            "estimated_runtime_sec": round(estimated, 2),
            "configured_timeout_sec": timeout,
            "recovery": "shorten tts_text, raise qwen.synthesis_timeout_sec, or explicitly choose a chunked fast mode",
        },
    )
    if status != "passed":
        raise RuntimeError(f"Qwen feasibility blocked: estimated {estimated:.1f}s > timeout {timeout}s")


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project = read_json(root / "content" / "project.json")
    qwen = project.get("qwen") or {}
    items = collect_text(root)
    if not items:
        raise RuntimeError("No TTS text found in segments.json or script.json")

    qwen_python = Path(str(qwen.get("python_executable") or ""))
    model_dir = Path(str(qwen.get("model_dir") or ""))
    if not qwen_python.exists():
        raise FileNotFoundError(f"Missing Qwen python: {qwen_python}")
    if not model_dir.exists():
        raise FileNotFoundError(f"Missing Qwen model: {model_dir}")
    if not str(qwen.get("speaker") or "").strip():
        raise RuntimeError("content/project.json qwen.speaker must be selected before master synthesis")

    full_text = "\n\n".join(item["text"] for item in items)
    estimate_feasibility(root, full_text, qwen)
    require_ab(root, args.skip_ab_gate)

    out = root / "audio" / "master.wav"
    status_path = root / "voice_jobs" / "qwen_master_status.json"
    if out.exists() and not args.force:
        status = read_json(status_path, {}) if status_path.exists() else {}
        if status.get("status") == "passed" and status.get("mode") == "master-track":
            print(f"[skip] {out}")
            return
        raise RuntimeError("audio/master.wav exists without passed master status; rerun with --force")

    runner = r'''
import argparse, json
from pathlib import Path
import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

parser = argparse.ArgumentParser()
parser.add_argument("--job", required=True)
args = parser.parse_args()
job = json.loads(Path(args.job).read_text(encoding="utf-8-sig"))

dtype = {"bfloat16": torch.bfloat16, "float16": torch.float16, "float32": torch.float32}[job["dtype"]]
model = Qwen3TTSModel.from_pretrained(
    job["model_dir"],
    device_map="cuda:0" if torch.cuda.is_available() else "cpu",
    dtype=dtype,
    attn_implementation=job["attn_implementation"],
)
wavs, sample_rate = model.generate_custom_voice(
    text=job["text"],
    language=job["language"],
    speaker=job["speaker"],
    instruct=job["runtime_instruct"],
)
audio = np.asarray(wavs[0], dtype=np.float32).reshape(-1)
out = Path(job["output"])
out.parent.mkdir(parents=True, exist_ok=True)
sf.write(out, audio, sample_rate)
print(out)
'''

    job = {
        "model_dir": str(model_dir),
        "output": str(out),
        "text": full_text,
        "speaker": qwen.get("speaker"),
        "language": qwen.get("language") or "Chinese",
        "runtime_instruct": qwen.get("runtime_instruct") or "",
        "attn_implementation": qwen.get("attn_implementation") or "sdpa",
        "dtype": qwen.get("dtype") or "bfloat16",
    }
    timeout = max(int(qwen.get("synthesis_timeout_sec") or 900), 60)
    write_json(status_path, {"version": "v2", "status": "running", "mode": "master-track", "timeout_sec": timeout, "output": str(out)})
    with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as jf:
        json.dump(job, jf, ensure_ascii=False)
        job_path = Path(jf.name)
    with tempfile.NamedTemporaryFile("w", suffix=".py", encoding="utf-8", delete=False) as rf:
        rf.write(runner)
        runner_path = Path(rf.name)
    try:
        subprocess.run([str(qwen_python), str(runner_path), "--job", str(job_path)], check=True, timeout=timeout)
        write_json(status_path, {"version": "v2", "status": "passed", "mode": "master-track", "output": str(out)})
    except subprocess.TimeoutExpired:
        write_json(status_path, {"version": "v2", "status": "timed_out", "mode": "master-track", "timeout_sec": timeout, "output": str(out)})
        raise
    except subprocess.CalledProcessError as exc:
        write_json(status_path, {"version": "v2", "status": "failed", "mode": "master-track", "returncode": exc.returncode, "output": str(out)})
        raise
    finally:
        job_path.unlink(missing_ok=True)
        runner_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
