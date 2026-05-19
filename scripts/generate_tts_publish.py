from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from video_pipeline_common import read_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--provider", default="auto", choices=["auto", "local-qwen", "preview-edge-tts"])
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--skip-ab-gate", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project = read_json(root / "content" / "project.json")
    provider = args.provider
    if provider == "auto":
        provider = project.get("voice_provider") or "local-qwen"
    if provider != "local-qwen":
        raise RuntimeError("video-maker-v2 only supports preview-edge-tts as a manual fallback; implement/accept it explicitly before publish.")
    cmd = [sys.executable, str(root / "scripts" / "generate_tts_local_qwen.py"), "--root", str(root)]
    if args.force:
        cmd.append("--force")
    if args.skip_ab_gate:
        cmd.append("--skip-ab-gate")
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
