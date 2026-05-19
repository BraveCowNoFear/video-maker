from __future__ import annotations

import argparse
from pathlib import Path

from video_pipeline_common import read_json, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--full-audio-review-status", default="passed")
    parser.add_argument("--human-like-delivery", action="store_true")
    parser.add_argument("--ai-voice-detectability", default="not_detectable")
    parser.add_argument("--notes", default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project_path = root / "content" / "project.json"
    project = read_json(project_path)
    project["voice_review"] = {
        "full_audio_review_status": args.full_audio_review_status,
        "human_like_delivery": bool(args.human_like_delivery),
        "ai_voice_detectability": args.ai_voice_detectability,
        "notes": args.notes,
    }
    write_json(project_path, project)
    print(project_path)


if __name__ == "__main__":
    main()
