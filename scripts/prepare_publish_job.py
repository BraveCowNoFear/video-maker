from __future__ import annotations

import argparse
from pathlib import Path

from video_pipeline_common import read_json, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--video")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project = read_json(root / "content" / "project.json")
    qa = read_json(root / "content" / "qa_report.json")
    video = Path(args.video).resolve() if args.video else (root / "out" / str(project.get("output_name") or "video.mp4")).resolve()
    cover = (root / project.get("publish", {}).get("cover_path", "publish/cover.png")).resolve()
    if qa.get("go_no_go") != "go":
        raise RuntimeError("qa_report.go_no_go must be go before preparing publish job")
    if not video.exists():
        raise FileNotFoundError(f"Missing video: {video}")
    if not cover.exists():
        raise FileNotFoundError(f"Missing cover: {cover}")
    submission_result = (root / "publish" / "bilibili_submission_result.json").resolve()
    job = {
        "version": "v2",
        "platform": "bilibili",
        "video_path": str(video),
        "cover_path": str(cover),
        "publish_notes_path": str((root / "publish_notes.md").resolve()),
        "submission_result_path": str(submission_result),
        "browser": project.get("publish", {}).get("browser", "edge-stable"),
        "ui_verification_required": [
            "one upload task",
            "custom cover visible",
            "title/type/partition/tags/intro filled and visibly rechecked",
            "tags landed as chips before submit",
            "submission result URL/progress URL or BV id recorded in bilibili_submission_result.json",
        ],
    }
    out = root / "publish" / "bilibili_publish_job.json"
    write_json(out, job)
    print(out)


if __name__ == "__main__":
    main()
