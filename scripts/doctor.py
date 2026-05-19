from __future__ import annotations

import shutil
import subprocess
import os
from pathlib import Path


QWEN_ROOT = Path(
    os.environ.get("VIDEO_MAKER_QWEN_ROOT", Path.home() / "Desktop" / "Video Making" / "TTS" / "qwen3-tts-1.7b")
)
QWEN_PYTHON = QWEN_ROOT / ".venv" / "Scripts" / "python.exe"
QWEN_MODEL = QWEN_ROOT / "models" / "Qwen3-TTS-12Hz-1.7B-CustomVoice"


def status(label: str, ok: bool, detail: str = "") -> bool:
    mark = "OK" if ok else "FAIL"
    print(f"[{mark}] {label}{': ' + detail if detail else ''}")
    return ok


def main() -> None:
    ok = True
    ok &= status("Qwen python", QWEN_PYTHON.exists(), str(QWEN_PYTHON))
    ok &= status("Qwen model", QWEN_MODEL.exists(), str(QWEN_MODEL))
    ok &= status("ffmpeg", shutil.which("ffmpeg") is not None, shutil.which("ffmpeg") or "missing")
    ok &= status("node", shutil.which("node") is not None, shutil.which("node") or "missing")
    ok &= status("npm", shutil.which("npm") is not None, shutil.which("npm") or "missing")
    if QWEN_PYTHON.exists():
        code = "import torch, importlib.util; print(torch.__version__, torch.version.cuda, torch.cuda.is_available(), importlib.util.find_spec('qwen_tts') is not None)"
        proc = subprocess.run([str(QWEN_PYTHON), "-c", code], text=True, capture_output=True)
        ok &= status("Qwen imports", proc.returncode == 0, (proc.stdout or proc.stderr).strip())
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
