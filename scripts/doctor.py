from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from pathlib import Path

from video_pipeline_common import env_value, read_json


DEFAULT_FFMPEG = Path(r"C:\Program Files\File Converter\ffmpeg.exe")
DEFAULT_BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe")
DEFAULT_MANIM = Path(r"C:\Users\Clr\.cache\video-maker\manim-venv\Scripts\manim.exe")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", help="Optional project root for project-specific render settings.")
    return parser.parse_args()


def status(label: str, ok: bool, detail: str = "") -> bool:
    mark = "OK" if ok else "FAIL"
    print(f"[{mark}] {label}{': ' + detail if detail else ''}")
    return ok


def warn(label: str, detail: str = "") -> None:
    print(f"[WARN] {label}{': ' + detail if detail else ''}")


def command_version(command: list[str], timeout: int = 10) -> str:
    try:
        result = subprocess.run(command, text=True, capture_output=True, timeout=timeout)
    except Exception as exc:
        return f"unavailable: {exc}"
    text = (result.stdout or result.stderr or "").strip().splitlines()
    return text[0] if text else f"exit={result.returncode}"


def ffmpeg_is_old(version_line: str) -> bool:
    parts = version_line.split()
    if len(parts) < 3 or parts[0].lower() != "ffmpeg":
        return False
    major = parts[2].split(".", 1)[0]
    return major.isdigit() and int(major) < 4


def project_render_config(root: str | None) -> dict:
    if not root:
        return {}
    project_path = Path(root).resolve() / "content" / "project.json"
    if not project_path.exists():
        return {}
    project = read_json(project_path)
    return project.get("render", {}) if isinstance(project, dict) else {}


def find_existing(values: list[str | None]) -> str:
    for value in values:
        if value and Path(value).exists():
            return str(value)
        if value and shutil.which(value):
            return str(shutil.which(value))
    return ""


def main() -> None:
    args = parse_args()
    render = project_render_config(args.root)
    ok = True

    has_minimax_key = bool(env_value("MINIMAX_API_KEY"))
    ok &= status("MINIMAX_API_KEY", has_minimax_key, "available" if has_minimax_key else "set before publish TTS")

    node = shutil.which("node")
    npm = shutil.which("npm")
    ok &= status("node", node is not None, node or "missing")
    ok &= status("npm", npm is not None, npm or "missing")

    ffmpeg = find_existing([os.environ.get("VIDEO_MAKER_FFMPEG"), render.get("ffmpeg_path"), str(DEFAULT_FFMPEG), shutil.which("ffmpeg")])
    ok &= status("ffmpeg", bool(ffmpeg), ffmpeg or "set VIDEO_MAKER_FFMPEG or render.ffmpeg_path")
    if ffmpeg:
        version = command_version([ffmpeg, "-version"])
        print(f"[INFO] ffmpeg.version: {version}")
        if ffmpeg_is_old(version):
            warn("ffmpeg is old", "prefer a current full FFmpeg build via VIDEO_MAKER_FFMPEG")
        if "Tecplot" in ffmpeg:
            warn("ffmpeg points to Tecplot", "set VIDEO_MAKER_FFMPEG to a full FFmpeg build before rendering")

    blender = find_existing([render.get("blender_path"), os.environ.get("VIDEO_MAKER_BLENDER"), shutil.which("blender"), str(DEFAULT_BLENDER)])
    status("blender", bool(blender), blender or "optional unless a scene uses blender")
    if blender:
        print(f"[INFO] blender.version: {command_version([blender, '--version'])}")

    manim = find_existing([render.get("manim_path"), os.environ.get("VIDEO_MAKER_MANIM"), str(DEFAULT_MANIM), shutil.which("manim")])
    if manim:
        status("manim", True, manim)
        print(f"[INFO] manim.version: {command_version([manim, '--version'])}")
    else:
        warn("manim", "missing; install/repair C:\\Users\\Clr\\.cache\\video-maker\\manim-venv for math/vector scenes")

    if npm:
        for package in ["@motion-canvas/core", "three"]:
            print(f"[INFO] npm package check hint: install {package} in a project when that engine is selected")

    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
