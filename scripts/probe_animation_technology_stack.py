from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import time
from pathlib import Path


STACKS = [
    {
        "id": "remotion",
        "kind": "timeline_renderer",
        "command": ["node", "--version"],
        "notes": "Default renderer; each project should still verify real frame output.",
    },
    {
        "id": "manim",
        "kind": "math_animation",
        "command": ["manim", "--version"],
        "notes": "Good for exact formula/geometry/state-space sidecars when installed.",
    },
    {
        "id": "motion_canvas",
        "kind": "timeline_animation",
        "npm_package": "@motion-canvas/core",
        "notes": "Good for deterministic diagram tweens; needs Node project integration.",
    },
    {
        "id": "threejs",
        "kind": "webgl_3d",
        "npm_package": "three",
        "notes": "Good for spatial mechanisms and camera/depth-driven explanation.",
    },
    {
        "id": "blender",
        "kind": "3d_modeling_physics",
        "command": ["blender", "--version"],
        "notes": "Good for simple physical visualization when local Blender is installed.",
    },
    {
        "id": "matplotlib",
        "kind": "scientific_python_2d",
        "command": ["python", "-c", "import matplotlib; print(matplotlib.__version__)"],
        "notes": "Good for data curves, trajectories, vector fields, and frame-by-frame scientific plots.",
    },
    {
        "id": "pyvista",
        "kind": "scientific_python_3d",
        "command": ["python", "-c", "import pyvista; print(pyvista.__version__)"],
        "notes": "Good for meshes, point clouds, 3D fields, and simulation snapshot frame sequences.",
    },
    {
        "id": "lottie",
        "kind": "vector_timeline",
        "npm_package": "lottie-web",
        "notes": "Good for reusable icon/process loops if exported deterministically.",
    },
    {
        "id": "rive",
        "kind": "state_machine_vector",
        "npm_package": "@rive-app/canvas",
        "notes": "Good for reusable state machines; less ideal for exact science diagrams.",
    },
    {
        "id": "openai_video_api",
        "kind": "ai_video",
        "env_key": "OPENAI_API_KEY",
        "notes": "Use only for schematic/dynamic concept shots with provenance; do not replace exact evidence or diagrams.",
    },
]


DEFAULT_MANIM = Path(r"C:\Users\Clr\.cache\video-maker\manim-venv\Scripts\manim.exe")
DEFAULT_BLENDER_DIR = Path(r"C:\Program Files\Blender Foundation")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--timeout-sec", type=float, default=12.0)
    return parser.parse_args()


def resolve_command_executable(exe: str) -> str | None:
    resolved = shutil.which(exe)
    if resolved:
        return resolved
    if exe == "manim" and DEFAULT_MANIM.exists():
        return str(DEFAULT_MANIM)
    if exe == "blender" and DEFAULT_BLENDER_DIR.exists():
        candidates = sorted(DEFAULT_BLENDER_DIR.glob("Blender *\\blender.exe"), reverse=True)
        if candidates:
            return str(candidates[0])
    return None


def run_command(command: list[str], timeout_sec: float) -> dict:
    exe = command[0]
    resolved = resolve_command_executable(exe)
    if not resolved:
        return {"available": False, "reason": f"{exe} not found on PATH or video-maker defaults", "command": command}
    start = time.time()
    actual_command = [resolved, *command[1:]]
    try:
        proc = subprocess.run(
            actual_command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"available": False, "reason": "timeout", "command": command, "timeout_sec": timeout_sec}
    output = (proc.stdout or proc.stderr or "").strip().splitlines()
    return {
        "available": proc.returncode == 0,
        "returncode": proc.returncode,
        "command": command,
        "resolved_command": actual_command,
        "elapsed_sec": round(time.time() - start, 3),
        "summary": output[:4],
    }


def npm_view(package: str, timeout_sec: float) -> dict:
    if not shutil.which("npm"):
        return {"available": False, "reason": "npm not found on PATH", "package": package}
    result = run_command(["npm", "view", package, "version"], timeout_sec)
    result["package"] = package
    return result


def probe_stack(stack: dict, timeout_sec: float) -> dict:
    result = {k: v for k, v in stack.items() if k not in {"command", "env_key", "npm_package"}}
    if "command" in stack:
        result["probe"] = run_command(stack["command"], timeout_sec)
    elif "npm_package" in stack:
        result["probe"] = npm_view(stack["npm_package"], timeout_sec)
    elif "env_key" in stack:
        key = stack["env_key"]
        result["probe"] = {
            "available": bool(os.environ.get(key)),
            "env_key_present": bool(os.environ.get(key)),
            "reason": "API key present" if os.environ.get(key) else "API key not configured in environment",
        }
    return result


def main() -> None:
    args = parse_args()
    out = Path(args.out).resolve()
    results = [probe_stack(stack, args.timeout_sec) for stack in STACKS]
    report = {
        "version": "2026-05-05",
        "purpose": "video-maker animation technology stack probe",
        "no_secret_values_recorded": True,
        "results": results,
        "default_recommendation": "choose_visual_owner_per_scene + remotion_final_composition + optional sidecar/imagegen/scientific-python assets",
        "sidecar_policy": "Use sidecar engines when they preserve a render command, visual source provenance, sync/sample evidence, and frame QA artifacts.",
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[ok] animation technology probe -> {out}")


if __name__ == "__main__":
    main()
