from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request
from pathlib import Path

from video_pipeline_common import env_value, read_json, segment_text, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--provider", default="minimax", choices=["minimax"])
    parser.add_argument("--mode", default="master", choices=["audition", "master"])
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--skip-ab-gate", action="store_true")
    return parser.parse_args()


def collect_texts(root: Path) -> list[str]:
    segments = read_json(root / "content" / "segments.json", [])
    if isinstance(segments, list):
        texts = [segment_text(item) for item in segments if isinstance(item, dict)]
        texts = [item for item in texts if item]
        if texts:
            return texts

    script = read_json(root / "content" / "script.json", {})
    beats = script.get("beats") if isinstance(script, dict) else []
    if not isinstance(beats, list):
        return []
    texts = [str(beat.get("tts_text") or beat.get("spoken_text") or "").strip() for beat in beats if isinstance(beat, dict)]
    return [item for item in texts if item]


def minimax_payload(config: dict, text: str, voice_id: str) -> dict:
    voice_setting = dict(config.get("voice_setting") or {})
    voice_setting["voice_id"] = voice_id
    payload = {
        "model": config.get("model") or "speech-2.8-hd",
        "text": text,
        "stream": False,
        "language_boost": config.get("language_boost") or "auto",
        "output_format": "hex",
        "voice_setting": voice_setting,
        "audio_setting": config.get("audio_setting")
        or {"sample_rate": 32000, "bitrate": 128000, "format": "wav", "channel": 1},
    }
    for key in ("pronunciation_dict", "voice_modify", "subtitle_enable", "subtitle_type"):
        if key in config:
            payload[key] = config[key]
    return payload


def minimax_tts(config: dict, text: str, voice_id: str, out_path: Path) -> dict:
    api_key_env = str(config.get("api_key_env") or "MINIMAX_API_KEY")
    api_key = env_value(api_key_env)
    if not api_key:
        raise RuntimeError(f"Missing {api_key_env}. Buy MiniMax API access, then set this environment variable.")

    host = str(config.get("api_host") or "https://api.minimax.io/v1/t2a_v2")
    request = urllib.request.Request(
        host,
        data=json.dumps(minimax_payload(config, text, voice_id), ensure_ascii=False).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=int(config.get("request_timeout_sec") or 180)) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"MiniMax TTS HTTP {exc.code}: {detail}") from exc

    status_code = ((result.get("base_resp") or {}).get("status_code"))
    if status_code not in {0, "0", None}:
        if status_code in {2056, "2056"}:
            raise RuntimeError(
                "MiniMax TTS failed with 2056 usage limit exceeded. "
                "Use an API key with Audio Subscription/Credits access, or wait for the quota window to reset."
            )
        raise RuntimeError(f"MiniMax TTS failed: {result}")
    audio_hex = ((result.get("data") or {}).get("audio") or "").strip()
    if not audio_hex:
        raise RuntimeError(f"MiniMax TTS response did not include data.audio: {result}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(bytes.fromhex(audio_hex))
    return result.get("extra_info") or {}


def audition(root: Path, config: dict, texts: list[str]) -> None:
    sample_text = "\n".join(texts)[:360]
    if not sample_text.strip():
        raise RuntimeError("No TTS text found in segments.json or script.json")
    voices = config.get("voice_candidates") or [config.get("default_voice_id")]
    voices = [str(item).strip() for item in voices if str(item or "").strip()]
    if not voices:
        raise RuntimeError("content/project.json commercial_tts.voice_candidates is empty")

    samples = []
    for voice_id in voices:
        safe_name = "".join(ch if ch.isalnum() else "_" for ch in voice_id)[:80]
        out_path = root / "voice_jobs" / "ab_samples" / f"minimax_{safe_name}.wav"
        extra = minimax_tts(config, sample_text, voice_id, out_path)
        samples.append({"voice_id": voice_id, "path": str(out_path), "extra_info": extra})

    write_json(
        root / "voice_jobs" / "tts_audition.json",
        {
            "version": "v2",
            "provider": "minimax",
            "model": config.get("model") or "speech-2.8-hd",
            "status": "needs_review",
            "selected_voice_id": "",
            "style_profile": config.get("style_profile") or {},
            "samples": samples,
            "review_notes": "Listen to samples, set status=passed and selected_voice_id before master generation.",
        },
    )


def selected_voice(root: Path, config: dict, skip_gate: bool) -> str:
    audition_path = root / "voice_jobs" / "tts_audition.json"
    data = read_json(audition_path, {}) if audition_path.exists() else {}
    selected = str((data or {}).get("selected_voice_id") or "").strip()
    if skip_gate:
        return selected or str(config.get("default_voice_id") or "").strip()
    if (data or {}).get("status") != "passed" or not selected:
        raise RuntimeError("voice_jobs/tts_audition.json must have status=passed and selected_voice_id before publish TTS.")
    return selected


def ensure_preapproved_audition(root: Path, config: dict, voice_id: str) -> None:
    audition_path = root / "voice_jobs" / "tts_audition.json"
    existing = read_json(audition_path, {}) if audition_path.exists() else {}
    if isinstance(existing, dict) and existing.get("status") == "passed" and existing.get("selected_voice_id"):
        return
    write_json(
        audition_path,
        {
            "version": "v2",
            "provider": "minimax",
            "model": config.get("model") or "speech-2.8-hd",
            "status": "skipped",
            "selected_voice_id": voice_id,
            "style_profile": config.get("style_profile") or {},
            "samples": [],
            "review_notes": "Created by --skip-ab-gate. This is useful for a fast internal pass but must not satisfy final publish acceptance.",
        },
    )


def master(root: Path, config: dict, texts: list[str], skip_gate: bool, force: bool) -> None:
    out_path = root / "audio" / "master.wav"
    if out_path.exists() and not force:
        raise RuntimeError(f"{out_path} already exists. Re-run with --force to overwrite.")
    full_text = "\n".join(texts).strip()
    if not full_text:
        raise RuntimeError("No TTS text found in segments.json or script.json")
    max_chars = int(config.get("max_sync_chars") or 10000)
    status = {
        "version": "v2",
        "provider": "minimax",
        "model": config.get("model") or "speech-2.8-hd",
        "mode": "master-track",
        "char_count": len(full_text),
        "max_sync_chars": max_chars,
        "status": "pending",
    }
    write_json(root / "voice_jobs" / "tts_feasibility.json", status | {"status": "passed" if len(full_text) <= max_chars else "blocked"})
    if len(full_text) > max_chars:
        raise RuntimeError(f"MiniMax synchronous TTS limit blocked: {len(full_text)} characters > {max_chars}. Use async TTS or shorten tts_text.")
    voice_id = selected_voice(root, config, skip_gate)
    if not voice_id:
        raise RuntimeError("No MiniMax voice_id selected.")
    if skip_gate:
        ensure_preapproved_audition(root, config, voice_id)
    extra = minimax_tts(config, full_text, voice_id, out_path)
    write_json(
        root / "voice_jobs" / "tts_master_status.json",
        status | {"status": "passed", "voice_id": voice_id, "output_path": str(out_path), "extra_info": extra},
    )


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project = read_json(root / "content" / "project.json")
    config = project.get("commercial_tts") if isinstance(project, dict) else {}
    if not isinstance(config, dict) or (config.get("provider") or "minimax") != "minimax":
        raise RuntimeError("content/project.json commercial_tts.provider must be minimax.")
    texts = collect_texts(root)
    if args.mode == "audition":
        audition(root, config, texts)
    else:
        master(root, config, texts, args.skip_ab_gate, args.force)


if __name__ == "__main__":
    main()
