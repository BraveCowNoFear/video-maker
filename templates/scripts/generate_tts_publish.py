from __future__ import annotations

import argparse
import asyncio
import subprocess
import sys
from pathlib import Path

from video_pipeline_common import (
    load_project,
    local_qwen_ready,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument(
        "--provider",
        default="auto",
        choices=["auto", "local-qwen", "preview-edge-tts", "edge-preview", "edge-tts"],
    )
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def normalize_provider(value: str) -> str:
    provider = str(value or "auto").strip().lower()
    if provider in {"edge-preview", "edge-tts", "preview-edge"}:
        return "preview-edge-tts"
    return provider or "auto"


def choose_provider(root: Path, project: dict, segments: list[dict], requested: str) -> str:
    requested = normalize_provider(requested)
    if requested != "auto":
        return requested
    if local_qwen_ready(project):
        return "local-qwen"
    return "preview-edge-tts"


def run_local_qwen(root: Path, force: bool) -> None:
    audition = root / "scripts" / "generate_qwen_ab_audition.py"
    if audition.exists():
        subprocess.run([sys.executable, str(audition), "--root", str(root)], check=True)
    cmd = [sys.executable, str(root / "scripts" / "generate_tts_local_qwen.py"), "--root", str(root)]
    if force:
        cmd.append("--force")
    subprocess.run(cmd, check=True)


def run_edge_preview(root: Path, force: bool) -> None:
    cmd = [sys.executable, str(root / "scripts" / "generate_tts_edge.py"), "--root", str(root)]
    if force:
        cmd.append("--force")
    subprocess.run(cmd, check=True)


async def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project, segments = load_project(root)
    provider = choose_provider(root, project, segments, args.provider)

    if provider == "local-qwen":
        print("[tts] provider=local-qwen")
        run_local_qwen(root, args.force)
        return

    print("[tts] provider=preview-edge-tts")
    run_edge_preview(root, args.force)


if __name__ == "__main__":
    asyncio.run(main())
