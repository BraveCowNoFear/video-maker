from __future__ import annotations

import json
import os
import re
from pathlib import Path


AUDIO_EXTENSIONS = (".wav", ".mp3")
SPOKEN_TEXT_KEYS = ("tts_text", "spoken_text", "voice_spoken", "narration_text", "voice")


def load_project(root: Path) -> tuple[dict, list[dict]]:
    project = json.loads((root / "content" / "project.json").read_text(encoding="utf-8-sig"))
    segments = json.loads((root / "content" / "segments.json").read_text(encoding="utf-8-sig"))
    return project, segments


def target_language(project: dict) -> str:
    return str(project.get("voice_language") or "zh-CN")


def is_chinese_target(project: dict) -> bool:
    return target_language(project).lower().startswith("zh")


def local_qwen_config(project: dict) -> dict:
    return ((project.get("voice_settings") or {}).get("local_qwen") or {})


def local_qwen_ready(project: dict) -> bool:
    cfg = local_qwen_config(project)
    if not bool(cfg.get("enabled", False)):
        return False
    python_executable = Path(str(cfg.get("python_executable") or ""))
    model_dir = Path(str(cfg.get("model_dir") or ""))
    return python_executable.exists() and model_dir.exists()


def narration_mode(project: dict) -> str:
    workflow = project.get("voice_workflow", {}) or {}
    return str(workflow.get("narration_mode") or "master-track-preferred")


def audio_candidates(root: Path, seg_id: str) -> list[Path]:
    return [root / "audio" / f"{seg_id}{ext}" for ext in AUDIO_EXTENSIONS]


def find_existing_audio(root: Path, seg_id: str) -> Path | None:
    for candidate in audio_candidates(root, seg_id):
        if candidate.exists():
            return candidate
    return None


def find_existing_master_audio(root: Path) -> Path | None:
    for name in ("master.wav", "master.mp3"):
        candidate = root / "audio" / name
        if candidate.exists():
            return candidate
    return None


def normalize_narration_text(text: str, language: str = "zh-CN") -> str:
    cleaned = str(text or "")
    if not cleaned:
        return ""
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = cleaned.replace("\u3000", " ").replace("\xa0", " ")
    cleaned = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", cleaned)
    cleaned = re.sub(r"`([^`]+)`", r"\1", cleaned)
    cleaned = re.sub(r"\*\*([^*]+)\*\*", r"\1", cleaned)
    cleaned = re.sub(r"(?m)^\s{0,3}(?:[-*•]|\d+\.)\s+", "", cleaned)
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    cleaned = re.sub(r"\.\.\.+", "……", cleaned)
    cleaned = re.sub(r"([。！？；，、,.!?;:])\1+", r"\1", cleaned)
    cleaned = re.sub(r"\s+\n", "\n", cleaned)
    cleaned = re.sub(r"\n\s+", "\n", cleaned)
    if language.lower().startswith("zh"):
        cleaned = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", cleaned)
        cleaned = re.sub(r"\s+(?=[，。！？；：、])", "", cleaned)
        cleaned = re.sub(r"(?<=[（《“])\s+", "", cleaned)
    return cleaned.strip()


def segment_narration_text(segment: dict, project: dict | None = None) -> str:
    for key in SPOKEN_TEXT_KEYS:
        value = str(segment.get(key) or "").strip()
        if value:
            language = target_language(project or {}) if project else "zh-CN"
            return normalize_narration_text(value, language=language)
    return ""


def join_voice_blocks(segments: list[dict], project: dict | None = None) -> str:
    parts = [segment_narration_text(item, project) for item in segments]
    return "\n\n".join(part for part in parts if part)
