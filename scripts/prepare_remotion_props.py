from __future__ import annotations

import argparse
from pathlib import Path

from video_pipeline_common import read_json, segment_text, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project = read_json(root / "content" / "project.json")
    segments = read_json(root / "content" / "segments.json", [])
    remotion = project.get("remotion", {})
    props = {
        "project": {
            "topic": project.get("topic"),
            "slug": project.get("slug"),
            "outputName": project.get("output_name"),
        },
        "composition": {
            "id": remotion.get("composition_id", "VideoMaker"),
            "fps": remotion.get("fps", 30),
            "width": remotion.get("width", 1920),
            "height": remotion.get("height", 1080),
        },
        "audio": {"src": "/audio/master.wav"},
        "segments": [
            {
                "id": item.get("id"),
                "start": item.get("start"),
                "duration": item.get("duration"),
                "ttsText": segment_text(item),
                "claimRefs": item.get("claim_refs", []),
                "visualOwner": item.get("visual_owner"),
                "visualSource": item.get("visual_source"),
                "motionEvents": item.get("motion_events", []),
                "spokenTriggers": item.get("spoken_triggers", []),
            }
            for item in segments
        ],
    }
    out = root / "remotion" / "input-props.json"
    write_json(out, props)
    print(out)


if __name__ == "__main__":
    main()
