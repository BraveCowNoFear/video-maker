from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

from video_pipeline_common import (
    DEFAULT_PROJECT_ROOT,
    PROJECT_SCRIPT_NAMES,
    default_content_contract,
    default_project,
    default_qa_report,
    default_script,
    default_submission_result,
    default_visual_plan,
    write_json_if_missing,
)


def slugify(value: str) -> str:
    text = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return text or "video-maker-project"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", help="Project root. Defaults under Bilibili projects.")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--slug")
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def ensure_dirs(root: Path) -> None:
    for rel in [
        "content",
        "audio",
        "voice_jobs",
        "publish",
        "visuals/imagegen",
        "visuals/motion_canvas",
        "visuals/manim",
        "visuals/threejs",
        "visuals/blender",
        "renders",
        "frames",
        "out",
    ]:
        (root / rel).mkdir(parents=True, exist_ok=True)


def copy_scripts(root: Path) -> None:
    script_root = Path(__file__).resolve().parent
    out = root / "scripts"
    out.mkdir(parents=True, exist_ok=True)
    for name in PROJECT_SCRIPT_NAMES:
        src = script_root / name
        if src.exists():
            shutil.copy2(src, out / name)


def write_seed_artifacts(root: Path, topic: str, slug: str, force: bool) -> None:
    write_json_if_missing(root / "content" / "project.json", default_project(topic, slug), force)
    write_json_if_missing(root / "content" / "content_contract.json", default_content_contract(topic), force)
    write_json_if_missing(root / "content" / "evidence_map.json", {"version": "v2", "status": "draft", "claims": []}, force)
    write_json_if_missing(root / "content" / "script.json", default_script(), force)
    write_json_if_missing(root / "content" / "visual_plan.json", default_visual_plan(), force)
    write_json_if_missing(root / "content" / "segments.json", [], force)
    write_json_if_missing(root / "content" / "render_manifest.json", {"version": "v3", "status": "draft", "clips": []}, force)
    write_json_if_missing(root / "content" / "qa_report.json", default_qa_report(), force)
    write_json_if_missing(root / "publish" / "bilibili_submission_result.json", default_submission_result(), force)


def main() -> None:
    args = parse_args()
    slug = slugify(args.slug or args.topic)
    root = Path(args.root).resolve() if args.root else (DEFAULT_PROJECT_ROOT / slug).resolve()
    ensure_dirs(root)
    write_seed_artifacts(root, args.topic, slug, args.force)
    copy_scripts(root)
    print(root)


if __name__ == "__main__":
    main()
