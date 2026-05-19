from __future__ import annotations

import argparse
import os
import re
import shutil
from pathlib import Path

from video_pipeline_common import write_json


DEFAULT_ROOT = Path(
    os.environ.get("VIDEO_MAKER_PROJECTS_ROOT", Path.home() / "Desktop" / "Video Maker" / "bilibili projects")
)
DEFAULT_QWEN_ROOT = Path(
    os.environ.get("VIDEO_MAKER_QWEN_ROOT", Path.home() / "Desktop" / "Video Making" / "TTS" / "qwen3-tts-1.7b")
)
RUNTIME_INSTRUCT = (
    "自然中文科技讲解口播；保持同一声线、气质、语速和停顿。"
    "开头直接进入正文；英文名和缩写按中文语境自然带过。"
    "避免乱码、外语混入、播音腔和 AI 读稿感。"
)
PROJECT_SCRIPT_NAMES = [
    "video_pipeline_common.py",
    "quick_check.py",
    "prepare_remotion_props.py",
    "generate_qwen_ab_audition.py",
    "generate_tts_local_qwen.py",
    "generate_tts_publish.py",
    "prepare_publish_job.py",
    "record_bilibili_submission.py",
    "record_voice_profile.py",
    "render_all.ps1",
    "render_remotion.ps1",
]


def slugify(value: str) -> str:
    text = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return text or "video-maker-v2-project"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", help="Project root. Defaults under Bilibili projects.")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--slug")
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def write_if_missing(path: Path, payload, force: bool) -> None:
    if path.exists() and not force:
        return
    write_json(path, payload)


def copy_scripts(root: Path) -> None:
    script_root = Path(__file__).resolve().parent
    out = root / "scripts"
    out.mkdir(parents=True, exist_ok=True)
    for name in PROJECT_SCRIPT_NAMES:
        src = script_root / name
        if src.exists():
            shutil.copy2(src, out / name)


def main() -> None:
    args = parse_args()
    slug = slugify(args.slug or args.topic)
    root = Path(args.root).resolve() if args.root else (DEFAULT_ROOT / slug).resolve()

    for rel in [
        "content",
        "audio",
        "voice_jobs",
        "publish",
        "remotion/public/audio",
        "remotion/public/assets/imagegen",
        "remotion/src",
        "remotion_frames",
    ]:
        (root / rel).mkdir(parents=True, exist_ok=True)

    write_if_missing(
        root / "content" / "project.json",
        {
            "version": "v2",
            "topic": args.topic,
            "slug": slug,
            "output_name": f"{slug}.mp4",
            "voice_provider": "local-qwen",
            "preview_voice_provider": "preview-edge-tts",
            "qwen": {
                "python_executable": str(DEFAULT_QWEN_ROOT / ".venv" / "Scripts" / "python.exe"),
                "model_dir": str(DEFAULT_QWEN_ROOT / "models" / "Qwen3-TTS-12Hz-1.7B-CustomVoice"),
                "profile": "",
                "speaker": "",
                "language": "Chinese",
                "runtime_instruct": RUNTIME_INSTRUCT,
                "attn_implementation": "sdpa",
                "dtype": "bfloat16",
                "synthesis_timeout_sec": 900,
                "estimated_runtime_sec_per_cjk_char": 2.4,
            },
            "remotion": {
                "composition_id": "VideoMaker",
                "fps": 30,
                "width": 1920,
                "height": 1080,
            },
            "publish": {
                "platform": "bilibili",
                "cover_path": "publish/cover.png",
                "browser": "edge-stable",
            },
            "voice_review": {
                "full_audio_review_status": "pending",
                "human_like_delivery": False,
                "ai_voice_detectability": "pending",
                "notes": "",
            },
        },
        args.force,
    )
    write_if_missing(
        root / "content" / "content_contract.json",
        {
            "version": "v2",
            "status": "draft",
            "topic": args.topic,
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
        },
        args.force,
    )
    write_if_missing(root / "content" / "evidence_map.json", {"version": "v2", "status": "draft", "claims": []}, args.force)
    write_if_missing(
        root / "content" / "script.json",
        {"version": "v2", "status": "draft", "voice_direction": {"speaker": "", "pace": "", "tone": "", "avoid": []}, "beats": []},
        args.force,
    )
    write_if_missing(
        root / "content" / "visual_plan.json",
        {"version": "v2", "status": "draft", "visual_language": "", "cover_strategy": "", "scenes": []},
        args.force,
    )
    write_if_missing(root / "content" / "segments.json", [], args.force)
    write_if_missing(
        root / "content" / "qa_report.json",
        {
            "version": "v2",
            "status": "pending",
            "checks": {
                "content": "pending",
                "evidence": "pending",
                "visual_pixels": "pending",
                "semantic_motion": "pending",
                "audio": "pending",
                "cover": "pending",
                "publish_handoff": "pending",
            },
            "reviewed_artifacts": [],
            "visual_fixes": [],
            "blockers": [],
            "go_no_go": "pending",
        },
        args.force,
    )
    write_if_missing(
        root / "publish" / "bilibili_submission_result.json",
        {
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
        },
        args.force,
    )
    (root / "publish" / "cover_prompt.md").write_text(
        f"# Cover Prompt\n\nTopic: {args.topic}\n\nWrite the episode-specific imagegen prompt here after QA and title lock.\n",
        encoding="utf-8",
    )
    (root / "publish_notes.md").write_text(
        "# Publish Notes\n\n- Title candidates:\n- Tags:\n- Intro:\n- Cover text:\n",
        encoding="utf-8",
    )
    copy_scripts(root)
    print(root)


if __name__ == "__main__":
    main()
