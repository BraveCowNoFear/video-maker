from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path


CODEX_HOME = Path(r"C:\Users\Clr\.codex")
CONFIG_PATH = CODEX_HOME / "config.toml"


def check_native_spawn_agent() -> dict:
    return {
        "backend": "native_spawn_agent",
        "status": "runtime_tool_check_required",
        "note": "Available only inside the current Codex tool surface; if spawn_agent is listed, video-maker should use it first.",
    }


def check_openspace() -> dict:
    try:
        text = CONFIG_PATH.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return {
            "backend": "openspace_execute_task_if_available",
            "status": "not_configured",
            "config_path": str(CONFIG_PATH),
        }
    configured = "openspace" in text.lower()
    return {
        "backend": "openspace_execute_task_if_available",
        "status": "configured" if configured else "not_configured",
        "config_path": str(CONFIG_PATH),
        "note": "Use only when the OpenSpace tools are actually exposed in the current session.",
    }


def check_codex_exec() -> dict:
    codex = shutil.which("codex") or shutil.which("codex.exe")
    if not codex:
        return {
            "backend": "codex_exec_child_process_if_available",
            "status": "not_found_on_path",
        }
    try:
        result = subprocess.run(
            [codex, "--version"],
            text=True,
            capture_output=True,
            timeout=10,
        )
    except PermissionError as exc:
        return {
            "backend": "codex_exec_child_process_if_available",
            "status": "blocked",
            "path": codex,
            "error": str(exc),
            "workaround": "Copy codex.exe to a temp directory before invoking child processes, per ERR-20260413-011.",
        }
    except subprocess.TimeoutExpired:
        return {
            "backend": "codex_exec_child_process_if_available",
            "status": "timeout",
            "path": codex,
        }
    output = (result.stdout + result.stderr).strip()
    blocked = result.returncode != 0 and "access is denied" in output.lower()
    return {
        "backend": "codex_exec_child_process_if_available",
        "status": "blocked" if blocked else ("available" if result.returncode == 0 else "error"),
        "path": codex,
        "returncode": result.returncode,
        "output": output[:1000],
        "workaround": "Copy codex.exe to a temp directory before invoking child processes."
        if blocked
        else "",
    }


def main() -> int:
    checks = [
        check_native_spawn_agent(),
        check_openspace(),
        check_codex_exec(),
    ]
    available = [
        item["backend"]
        for item in checks
        if item["status"] in {"available", "configured", "runtime_tool_check_required"}
    ]
    report = {
        "delegation_backends": checks,
        "recommended_policy": "Use the first available backend; only report a blocker if every backend is unavailable.",
        "candidate_backends": available,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
