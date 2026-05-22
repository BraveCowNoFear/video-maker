from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from pathlib import Path

from video_pipeline_common import read_json, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--input", help="Video file to sample. Defaults to out/<output_name>.")
    return parser.parse_args()


def find_ffmpeg(render: dict) -> str:
    for value in [
        os.environ.get("VIDEO_MAKER_FFMPEG"),
        render.get("ffmpeg_path"),
        r"C:\Program Files\File Converter\ffmpeg.exe",
        shutil.which("ffmpeg"),
    ]:
        if value and Path(value).exists():
            return str(value)
        if value and shutil.which(value):
            return str(shutil.which(value))
    raise SystemExit("ffmpeg not found")


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project = read_json(root / "content" / "project.json")
    render = project.get("render", {}) if isinstance(project, dict) else {}
    video = Path(args.input).resolve() if args.input else root / "out" / str(project.get("output_name", "video.mp4"))
    if not video.exists():
        raise SystemExit(f"missing input video: {video}")

    ffmpeg = find_ffmpeg(render)
    frames_dir = root / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    pattern = frames_dir / "sample_%03d.png"
    command = [
        ffmpeg,
        "-y",
        "-i",
        str(video),
        "-vf",
        "fps=1/5,scale=480:-1",
        "-frames:v",
        "24",
        str(pattern),
    ]
    result = subprocess.run(command)
    if result.returncode != 0:
        raise SystemExit(result.returncode)
    frames = sorted(str(path.relative_to(root)) for path in frames_dir.glob("sample_*.png"))
    report = {"version": "v3", "input": str(video), "frames": frames}
    out = root / "content" / "visual_pixel_samples.json"
    write_json(out, report)
    print(out)


if __name__ == "__main__":
    main()
