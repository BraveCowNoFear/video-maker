from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

DEFAULT_PROJECT_ROOT = Path(r"C:\Users\Clr\Desktop\Video Maker\bilibili projects")
VALID_VISUAL_OWNERS = {"imagegen", "sidecar-code", "real-evidence", "hybrid-layered"}
VALID_VISUAL_ENGINES = {
    "imagegen",
    "motion_canvas",
    "manim",
    "threejs",
    "blender",
    "real_evidence",
    "hybrid_layered",
}
REQUIRED_QA_CHECKS = [
    "content",
    "evidence",
    "visual_pixels",
    "semantic_motion",
    "audio",
    "cover",
    "publish_handoff",
]
MOTION_SCENE_WORDS = ("mechanism", "proof", "contradiction", "机制", "证明", "反直觉", "推导", "因果")
PROJECT_SCRIPT_NAMES = [
    "video_pipeline_common.py",
    "quick_check.py",
    "doctor.py",
    "prepare_render_manifest.py",
    "sample_visual_pixels.py",
    "generate_tts_commercial.py",
    "prepare_publish_job.py",
    "record_bilibili_submission.py",
    "record_voice_profile.py",
    "sync_project_scripts.py",
    "render_all.ps1",
    "render_sidecars.ps1",
    "assemble_ffmpeg.ps1",
]

RUNTIME_INSTRUCT = (
    "自然中文科技讲解口播；保持同一声线、气质、语速和停顿。"
    "开头直接进入正文；英文名和缩写按中文语境自然带过。"
    "避免乱码、外语混入、播音腔和 AI 读稿感。"
)
SCIENCE_FEMALE_TTS_STYLE = {
    "persona": "中文科普女声，像懂行但不端着的讲解者，把复杂问题讲得亲近、清楚、有一点好奇心。",
    "delivery": [
        "语气亲近、清楚、略带好奇；不要电台播音腔、客服腔、短视频夸张腔。",
        "句子短一些；一个句子只承担一个解释动作。",
        "关键转折前用 0.20-0.35 秒停顿；概念定义后用 0.30-0.45 秒停顿。",
        "英文术语和缩写按中文语境自然带过，不故意拉长。",
        "允许一点温和的情绪起伏，但不要把音效当表演。",
    ],
    "inline_controls": {
        "short_pause": "<#0.20#>",
        "concept_pause": "<#0.35#>",
        "section_pause": "<#0.70#>",
    },
}

def env_value(name: str) -> str:
    value = os.environ.get(name)
    if value:
        return value
    if sys.platform != "win32":
        return ""
    try:
        import winreg

        for root, subkey in [
            (winreg.HKEY_CURRENT_USER, "Environment"),
            (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
        ]:
            try:
                with winreg.OpenKey(root, subkey) as key:
                    found, _ = winreg.QueryValueEx(key, name)
                    if found:
                        return str(found)
            except OSError:
                continue
    except Exception:
        return ""
    return ""


def read_json(path: Path, default: Any | None = None) -> Any:
    if not path.exists():
        if default is not None:
            return default
        raise FileNotFoundError(path)
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_json_if_missing(path: Path, data: Any, force: bool = False) -> None:
    if path.exists() and not force:
        return
    write_json(path, data)


def write_text_if_missing(path: Path, text: str, force: bool = False) -> None:
    if path.exists() and not force:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def cjk_count(text: str) -> int:
    return sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")


def segment_text(item: dict) -> str:
    for key in ("tts_text", "spoken_text", "voice", "narration", "text"):
        value = str(item.get(key) or "").strip()
        if value:
            return value
    return ""


def project_paths(root: Path) -> dict[str, Path]:
    return {
        "project": root / "content" / "project.json",
        "content_contract": root / "content" / "content_contract.json",
        "evidence_map": root / "content" / "evidence_map.json",
        "script": root / "content" / "script.json",
        "visual_plan": root / "content" / "visual_plan.json",
        "segments": root / "content" / "segments.json",
        "qa_report": root / "content" / "qa_report.json",
    }


def default_project(topic: str, slug: str) -> dict[str, Any]:
    return {
        "version": "v2",
        "topic": topic,
        "slug": slug,
        "output_name": f"{slug}.mp4",
        "voice_provider": "minimax",
        "preview_voice_provider": "preview-edge-tts",
        "commercial_tts": {
            "provider": "minimax",
            "api_key_env": "MINIMAX_API_KEY",
            "api_host": "https://api.minimax.io/v1/t2a_v2",
            "model": "speech-2.8-hd",
            "language_boost": "Chinese",
            "default_voice_id": "Chinese (Mandarin)_Wise_Women",
            "voice_candidates": [
                "Chinese (Mandarin)_Wise_Women",
                "Chinese (Mandarin)_IntellectualGirl",
                "Chinese (Mandarin)_Warm_HeartedGirl",
                "Chinese (Mandarin)_Mature_Woman",
            ],
            "voice_selection_notes": "TTS is the one stable template layer: keep the account voice consistent unless the user explicitly changes it.",
            "runtime_instruct": RUNTIME_INSTRUCT,
            "style_profile": SCIENCE_FEMALE_TTS_STYLE,
            "pronunciation_dict": {"tone": ["B站/B zhan4", "API/A P I", "TTS/T T S", "AI/A I"]},
            "max_sync_chars": 10000,
            "voice_setting": {"speed": 1.15, "vol": 1.0, "pitch": -1, "emotion": "happy"},
            "audio_setting": {"sample_rate": 32000, "bitrate": 128000, "format": "wav", "channel": 1},
        },
        "render": {
            "fps": 30,
            "width": 1920,
            "height": 1080,
            "ffmpeg_path": r"C:\Program Files\File Converter\ffmpeg.exe",
            "blender_path": r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe",
            "manim_path": r"C:\Users\Clr\.cache\video-maker\manim-venv\Scripts\manim.exe",
            "preferred_engines": ["manim", "blender", "motion_canvas", "threejs", "imagegen", "real_evidence"],
            "assembly": "ffmpeg-concat",
        },
        "publish": {"platform": "bilibili", "cover_path": "publish/cover.png", "browser": "edge-stable"},
        "voice_review": {
            "full_audio_review_status": "pending",
            "human_like_delivery": False,
            "ai_voice_detectability": "pending",
            "notes": "",
        },
    }


def default_content_contract(topic: str) -> dict[str, Any]:
    return {
        "version": "v2",
        "status": "draft",
        "topic": topic,
        "root_question": "",
        "false_easy_answer": "",
        "why_it_is_hard": "",
        "audience": "",
        "assumed_knowledge": [],
        "answer_shape": "",
        "primary_evidence_carrier": "",
        "outline": [],
        "transfer_rule": "",
        "do_not_claim": [],
    }


def default_script() -> dict[str, Any]:
    return {
        "version": "v2",
        "status": "draft",
        "voice_direction": {"speaker": "", "pace": "", "tone": "", "avoid": []},
        "beats": [],
    }


def default_visual_plan() -> dict[str, Any]:
    return {"version": "v2", "status": "draft", "visual_language": "", "cover_strategy": "", "scenes": []}


def default_qa_report() -> dict[str, Any]:
    return {
        "version": "v2",
        "status": "pending",
        "checks": {key: "pending" for key in REQUIRED_QA_CHECKS},
        "reviewed_artifacts": [],
        "visual_fixes": [],
        "blockers": [],
        "go_no_go": "pending",
    }


def default_submission_result() -> dict[str, Any]:
    return {
        "version": "v2",
        "status": "draft",
        "submitted_at": "",
        "result_url": "",
        "progress_url": "",
        "bvid": "",
        "visible_verification": {
            "one_upload_task": False,
            "custom_cover_visible": False,
            "metadata_checked": False,
            "tags_landed": False,
            "intro_checked": False,
        },
        "screenshots": [],
        "notes": "",
    }
