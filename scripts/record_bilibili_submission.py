from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from video_pipeline_common import write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--status", default="submitted", choices=["draft", "submitted", "failed"])
    parser.add_argument("--result-url", default="")
    parser.add_argument("--progress-url", default="")
    parser.add_argument("--bvid", default="")
    parser.add_argument("--screenshot", action="append", default=[])
    parser.add_argument("--notes", default="")
    parser.add_argument("--one-upload-task", action="store_true")
    parser.add_argument("--custom-cover-visible", action="store_true")
    parser.add_argument("--metadata-checked", action="store_true")
    parser.add_argument("--tags-landed", action="store_true")
    parser.add_argument("--intro-checked", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    result = {
        "version": "v2",
        "status": args.status,
        "submitted_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        if args.status == "submitted"
        else "",
        "result_url": args.result_url,
        "progress_url": args.progress_url,
        "bvid": args.bvid,
        "visible_verification": {
            "one_upload_task": bool(args.one_upload_task),
            "custom_cover_visible": bool(args.custom_cover_visible),
            "metadata_checked": bool(args.metadata_checked),
            "tags_landed": bool(args.tags_landed),
            "intro_checked": bool(args.intro_checked),
        },
        "screenshots": args.screenshot,
        "notes": args.notes,
    }
    out = root / "publish" / "bilibili_submission_result.json"
    write_json(out, result)
    print(out)


if __name__ == "__main__":
    main()
