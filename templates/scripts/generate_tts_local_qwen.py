from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from video_pipeline_common import segment_narration_text


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def choose_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def join_instruction_parts(*parts: str) -> str:
    cleaned: list[str] = []
    seen: set[str] = set()
    for part in parts:
        text = str(part or "").strip()
        if not text or text in seen:
            continue
        seen.add(text)
        cleaned.append(text)
    return " ".join(cleaned)


def parse_int(value: object, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def statement(text: str, suffix: str = "。") -> str:
    cleaned = str(text or "").strip().rstrip("。！？!?；;，,、：:")
    if not cleaned:
        return ""
    return f"{cleaned}{suffix}"


def build_local_qwen_config(project: dict) -> dict:
    local_qwen = ((project.get("voice_settings") or {}).get("local_qwen") or {})
    voice_contract = project.get("voice_contract", {}) or {}
    voice_consistency = project.get("voice_consistency", {}) or {}

    base_instruct = str(local_qwen.get("instruct") or voice_contract.get("qwen_base_instruct") or "").strip()
    identity = str(voice_contract.get("identity") or "").strip()
    core_traits = "、".join(choose_list(voice_contract.get("core_traits")))
    forbidden_traits = "、".join(choose_list(voice_contract.get("forbidden_traits")))
    locked_fields = "、".join(choose_list(voice_consistency.get("lock_fields")))
    baseline_emotion = str(voice_contract.get("baseline_emotion") or "").strip()
    pace = str(voice_contract.get("pace") or "").strip()
    breath = str(voice_contract.get("breath") or "").strip()
    emphasis = str(voice_contract.get("emphasis") or "").strip()
    strategy = str(voice_consistency.get("strategy") or "master-track-preferred").strip()
    fallback_mode = str(voice_consistency.get("fallback_mode") or "fix-master-pass-or-preview-edge").strip()

    instruct = join_instruction_parts(
        base_instruct,
        statement(f"全程保持同一个已选中文声线设定：{identity}") if identity else "全程保持同一个已选中文声线设定。",
        statement(f"本期核心气质为：{core_traits}") if core_traits else "",
        statement(f"禁止出现这些倾向：{forbidden_traits}") if forbidden_traits else "",
        (
            statement(f"情绪基线保持 {baseline_emotion}，语速保持 {pace}，呼吸保持 {breath}，重音规则保持 {emphasis}")
            if any([baseline_emotion, pace, breath, emphasis])
            else ""
        ),
        "如果当前链路支持长段合成，优先像一次性录完整条视频一样生成。",
        statement(f"一致性策略为 {strategy}，退化策略为 {fallback_mode}"),
        statement(f"锁定字段：{locked_fields}") if locked_fields else "",
        "不要在不同场景之间突然变成另一个人、另一种风格或播音腔。",
        "如果样音或 master 听起来像 AI 配音，优先回到口播文本、分句、停顿和 instruct 重做，不靠调音量或后期掩盖。",
    )
    profile = str(local_qwen.get("profile") or "").strip()
    speaker = str(local_qwen.get("speaker") or "").strip()
    if not profile or profile.lower().startswith("to-be"):
        raise RuntimeError("voice_settings.local_qwen.profile must be selected for this episode before local Qwen master synthesis.")
    if not speaker or speaker.lower().startswith("to-be"):
        raise RuntimeError("voice_settings.local_qwen.speaker must be selected for this episode before local Qwen master synthesis.")
    return {
        "profile": profile,
        "speaker": speaker,
        "language": str(local_qwen.get("language") or "Chinese"),
        "format": str(local_qwen.get("format") or "wav"),
        "attn_implementation": str(local_qwen.get("attn_implementation") or "sdpa"),
        "dtype": str(local_qwen.get("dtype") or "bfloat16"),
        "model_dir": str(local_qwen.get("model_dir") or ""),
        "python_executable": str(local_qwen.get("python_executable") or ""),
        "instruct": instruct,
        "synthesis_timeout_sec": parse_int(local_qwen.get("synthesis_timeout_sec"), 900),
        "status_manifest": str(local_qwen.get("status_manifest") or "voice_jobs/qwen_master_status.json"),
        "trim_silence_ms": parse_int(local_qwen.get("trim_silence_ms"), 18),
        "fade_ms": parse_int(local_qwen.get("fade_ms"), 12),
    }


def build_items(project: dict, segments: list[dict]) -> list[dict]:
    items: list[dict] = []
    for item in segments:
        text = segment_narration_text(item, project)
        if not text:
            continue
        items.append(
            {
                "id": str(item.get("id") or f"scene-{len(items) + 1:03d}"),
                "text": text,
            }
        )
    return items


def write_status(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cjk_count(text: str) -> int:
    return sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")


def estimate_voice_feasibility(root: Path, items: list[dict], settings: dict, project: dict) -> dict:
    full_text = "\n\n".join(item["text"] for item in items if item["text"].strip())
    local_qwen = ((project.get("voice_settings") or {}).get("local_qwen") or {})
    chars = len(full_text)
    cjk_chars = cjk_count(full_text)
    timeout_sec = max(parse_int(settings.get("synthesis_timeout_sec"), 900), 60)
    target_cpm = parse_int(local_qwen.get("target_cjk_chars_per_minute"), 0)
    seconds_per_cjk_char = float(local_qwen.get("estimated_runtime_sec_per_cjk_char") or 2.4)
    estimated_audio_sec = (cjk_chars / target_cpm) * 60.0 if cjk_chars and target_cpm > 0 else None
    estimated_runtime_sec = max(cjk_chars, 1) * seconds_per_cjk_char
    safety_ratio = float(local_qwen.get("feasibility_timeout_safety_ratio") or 1.0)
    required_timeout_sec = int(estimated_runtime_sec * safety_ratio)
    status = "passed" if required_timeout_sec <= timeout_sec else "blocked"
    manifest = {
        "status": status,
        "mode": "master-track-feasibility",
        "text_chars": chars,
        "cjk_chars": cjk_chars,
        "target_cjk_chars_per_minute": target_cpm,
        "estimated_audio_sec": round(estimated_audio_sec, 2) if estimated_audio_sec is not None else None,
        "estimated_runtime_sec": round(estimated_runtime_sec, 2),
        "required_timeout_sec": required_timeout_sec,
        "configured_timeout_sec": timeout_sec,
        "runtime_estimate_source": "local Qwen master observations; override via voice_settings.local_qwen.estimated_runtime_sec_per_cjk_char",
        "recovery": "shorten/rewrite tts_text or explicitly raise voice_settings.local_qwen.synthesis_timeout_sec, then regenerate one full master track",
    }
    out = root / "voice_jobs" / "qwen_feasibility.json"
    write_status(out, manifest)
    return manifest


def require_ab_audition_passed(root: Path, project: dict) -> None:
    workflow = project.get("voice_workflow", {}) or {}
    if workflow.get("voice_audition_before_master", True) is False:
        return
    path = root / "voice_jobs" / "qwen_ab_audition.json"
    if not path.exists():
        raise RuntimeError(
            "Missing voice_jobs/qwen_ab_audition.json. Run scripts/generate_qwen_ab_audition.py, listen to the samples, "
            "then mark status=passed and selected_variant_id before generating the single master track."
        )
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    status = str(data.get("status") or "").strip().lower()
    selected = str(data.get("selected_variant_id") or "").strip()
    if status not in {"passed", "pass", "approved"} or not selected:
        raise RuntimeError(
            "voice_jobs/qwen_ab_audition.json must have status=passed and selected_variant_id before master-track synthesis."
        )


def run_qwen_job(root: Path, project: dict, force: bool) -> None:
    segments = json.loads((root / "content" / "segments.json").read_text(encoding="utf-8-sig"))
    items = build_items(project, segments)
    if not items:
        raise RuntimeError("No narration text found in segments.json")

    settings = build_local_qwen_config(project)
    feasibility = estimate_voice_feasibility(root, items, settings, project)
    if feasibility["status"] != "passed":
        raise RuntimeError(
            "Local Qwen master-track feasibility blocked this run: "
            f"estimated_runtime_sec={feasibility['estimated_runtime_sec']} "
            f"configured_timeout_sec={feasibility['configured_timeout_sec']}. "
            "Shorten tts_text or explicitly raise synthesis_timeout_sec."
        )
    require_ab_audition_passed(root, project)
    qwen_python = Path(settings["python_executable"])
    if not qwen_python.exists():
        raise FileNotFoundError(f"Missing Qwen python executable: {qwen_python}")
    model_dir = Path(settings["model_dir"])
    if not model_dir.exists():
        raise FileNotFoundError(f"Missing Qwen model directory: {model_dir}")

    master_output = root / "audio" / "master.wav"
    status_manifest = root / str(settings.get("status_manifest") or "voice_jobs/qwen_master_status.json")
    if master_output.exists() and not force:
        if not status_manifest.exists():
            raise RuntimeError(f"{master_output} exists but {status_manifest} is missing; rerun with --force to rebuild the single master track")
        status = json.loads(status_manifest.read_text(encoding="utf-8-sig"))
        if status.get("status") != "passed" or status.get("mode") != "master-track":
            raise RuntimeError(f"{master_output} exists but Qwen status is not a passed master-track; rerun with --force")
        print(f"[skip] {master_output}")
        return
    timeout_sec = max(parse_int(settings.get("synthesis_timeout_sec"), 900), 60)

    runner = r'''
import argparse
import json
import subprocess
import tempfile
from pathlib import Path
import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

parser = argparse.ArgumentParser()
parser.add_argument("--job-file", required=True)
args = parser.parse_args()

def load_job(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def trim_edges(audio: np.ndarray, sample_rate: int, margin_ms: int) -> np.ndarray:
    if margin_ms <= 0 or audio.size == 0:
        return audio
    threshold = 0.003
    active = np.where(np.abs(audio) > threshold)[0]
    if active.size == 0:
        return audio
    margin = int(sample_rate * margin_ms / 1000)
    start = max(int(active[0]) - margin, 0)
    end = min(int(active[-1]) + margin + 1, len(audio))
    return audio[start:end]


def apply_fade(audio: np.ndarray, sample_rate: int, fade_ms: int) -> np.ndarray:
    if fade_ms <= 0 or audio.size == 0:
        return audio
    samples = min(int(sample_rate * fade_ms / 1000), len(audio) // 2)
    if samples <= 0:
        return audio
    ramp = np.linspace(0.0, 1.0, samples, dtype=np.float32)
    audio[:samples] *= ramp
    audio[-samples:] *= ramp[::-1]
    return audio


def convert_with_ffmpeg(src_wav: Path, dst_audio: Path) -> Path:
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(src_wav),
        "-acodec",
        "libmp3lame",
        "-ab",
        "192k",
        str(dst_audio),
    ]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return dst_audio
    except subprocess.CalledProcessError as exc:
        stderr = exc.stderr.decode("utf-8", errors="ignore")
        if "Unknown encoder" not in stderr:
            raise
        fallback_wav = dst_audio.with_suffix(".wav")
        fallback_wav.write_bytes(src_wav.read_bytes())
        print(f"[warn] ffmpeg mp3 encoder unavailable, wrote wav instead: {fallback_wav}")
        return fallback_wav


def save_audio(audio: np.ndarray, sample_rate: int, output_path: Path, fmt: str) -> Path:
    if fmt == "wav":
        sf.write(output_path, audio, sample_rate)
        return output_path
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
        temp_wav = Path(temp_file.name)
    try:
        sf.write(temp_wav, audio, sample_rate)
        return convert_with_ffmpeg(temp_wav, output_path.with_suffix(".mp3"))
    finally:
        temp_wav.unlink(missing_ok=True)


def synthesize_text(model, text: str, settings: dict) -> tuple[np.ndarray, int]:
    wavs, sample_rate = model.generate_custom_voice(
        text=text,
        language=settings["language"],
        speaker=settings["speaker"],
        instruct=settings["instruct"],
    )
    audio = np.asarray(wavs[0], dtype=np.float32).reshape(-1)
    audio = trim_edges(audio, sample_rate, settings["trim_silence_ms"])
    audio = apply_fade(audio, sample_rate, settings["fade_ms"])
    return audio, sample_rate


job = load_job(args.job_file)
dtype = {
    "bfloat16": torch.bfloat16,
    "float16": torch.float16,
    "float32": torch.float32,
}[job["settings"]["dtype"]]

device_map = "cuda:0" if torch.cuda.is_available() else "cpu"
model = Qwen3TTSModel.from_pretrained(
    job["settings"]["model_dir"],
    device_map=device_map,
    dtype=dtype,
    attn_implementation=job["settings"]["attn_implementation"],
)

print(
    "[qwen3] "
    f"profile={job['settings']['profile']} "
    f"speaker={job['settings']['speaker']} "
    f"language={job['settings']['language']}"
)
print(f"[qwen3] instruct={job['settings']['instruct']}")

output_dir = Path(job["output_dir"])
output_dir.mkdir(parents=True, exist_ok=True)

full_text = "\n\n".join(item["text"] for item in job["items"] if item["text"].strip())
if not full_text:
    raise RuntimeError("No narration text found for master-track synthesis")
master_audio, sample_rate = synthesize_text(model, full_text, job["settings"])
out_path = Path(job["master_output"])
save_audio(master_audio, sample_rate, out_path, "wav")
print(f"[ok] {out_path}")
'''

    job = {
        "output_dir": str((root / "audio").resolve()),
        "master_output": str(master_output.resolve()),
        "items": items,
        "settings": settings,
    }

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as job_file:
        json.dump(job, job_file, ensure_ascii=False, indent=2)
        job_path = Path(job_file.name)
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as runner_file:
        runner_file.write(runner)
        runner_path = Path(runner_file.name)

    try:
        cmd = [
            str(qwen_python),
            str(runner_path),
            "--job-file",
            str(job_path),
        ]
        write_status(
            status_manifest,
            {
                "status": "running",
                "provider": "local-qwen",
                "mode": "master-track",
                "timeout_sec": timeout_sec,
                "item_count": len(items),
                "text_chars": sum(len(item["text"]) for item in items),
                "master_output": str(master_output.resolve()),
            },
        )
        try:
            subprocess.run(cmd, check=True, timeout=timeout_sec)
        except subprocess.TimeoutExpired as exc:
            write_status(
                status_manifest,
                {
                    "status": "timed_out",
                    "provider": "local-qwen",
                    "mode": "master-track",
                    "timeout_sec": timeout_sec,
                    "master_output": str(master_output.resolve()),
                    "recovery": "kill the stalled Qwen process chain, adjust voice_settings.local_qwen.synthesis_timeout_sec or switch to preview-edge-tts for this run, then regenerate a single consistent master track",
                },
            )
            raise RuntimeError(f"Local Qwen master-track synthesis timed out after {timeout_sec} seconds") from exc
        except subprocess.CalledProcessError as exc:
            write_status(
                status_manifest,
                {
                    "status": "failed",
                    "provider": "local-qwen",
                    "mode": "master-track",
                    "returncode": exc.returncode,
                    "master_output": str(master_output.resolve()),
                },
            )
            raise
        write_status(
            status_manifest,
            {
                "status": "passed",
                "provider": "local-qwen",
                "mode": "master-track",
                "master_output": str(master_output.resolve()),
            },
        )
    finally:
        job_path.unlink(missing_ok=True)
        runner_path.unlink(missing_ok=True)


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project = json.loads((root / "content" / "project.json").read_text(encoding="utf-8-sig"))
    (root / "audio").mkdir(parents=True, exist_ok=True)
    run_qwen_job(root, project, args.force)


if __name__ == "__main__":
    main()
