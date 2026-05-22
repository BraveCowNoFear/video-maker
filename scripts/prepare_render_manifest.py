from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from video_pipeline_common import read_json, segment_text, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    return parser.parse_args()


def scene_engine(scene: dict[str, Any]) -> str:
    source = scene.get("visual_source") if isinstance(scene, dict) else {}
    if not isinstance(source, dict):
        source = {}
    return str(scene.get("visual_engine") or source.get("kind") or "").strip()


def scene_source(scene: dict[str, Any]) -> dict[str, Any]:
    source = scene.get("visual_source") if isinstance(scene, dict) else {}
    return source if isinstance(source, dict) else {}


def default_output(scene_id: str, engine: str) -> str:
    return f"renders/{scene_id}.mp4"


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project = read_json(root / "content" / "project.json")
    visual_plan = read_json(root / "content" / "visual_plan.json")
    segments = read_json(root / "content" / "segments.json", [])
    scenes = {
        str(scene.get("id")): scene
        for scene in visual_plan.get("scenes", [])
        if isinstance(scene, dict) and scene.get("id")
    }

    clips: list[dict[str, Any]] = []
    for index, segment in enumerate(segments if isinstance(segments, list) else []):
        if not isinstance(segment, dict):
            continue
        scene_id = str(segment.get("id") or f"s{index + 1:02d}")
        scene = scenes.get(scene_id, {})
        engine = str(segment.get("visual_engine") or scene_engine(scene) or "").strip()
        source = scene_source(scene)
        output = str(segment.get("render_output") or scene.get("render_output") or default_output(scene_id, engine)).strip()
        render_command = scene.get("render_command") if isinstance(scene.get("render_command"), dict) else {}
        clips.append(
            {
                "id": scene_id,
                "index": index,
                "engine": engine,
                "duration": segment.get("duration"),
                "start": segment.get("start"),
                "narration": segment_text(segment),
                "visual_source": segment.get("visual_source") or source.get("path") or "",
                "render_output": output,
                "render_command": render_command,
                "sample_frames": scene.get("sample_frames", []),
                "motion_events": segment.get("motion_events", []),
                "spoken_triggers": segment.get("spoken_triggers", []),
            }
        )

    manifest = {
        "version": "v3",
        "status": "ready" if clips else "draft",
        "render": project.get("render", {}),
        "clips": clips,
    }
    out = root / "content" / "render_manifest.json"
    write_json(out, manifest)
    print(out)


if __name__ == "__main__":
    main()
