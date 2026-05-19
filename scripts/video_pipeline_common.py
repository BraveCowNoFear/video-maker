from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def read_json(path: Path, default: Any | None = None) -> Any:
    if not path.exists():
        if default is not None:
            return default
        raise FileNotFoundError(path)
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cjk_count(text: str) -> int:
    return sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")


def segment_text(item: dict) -> str:
    for key in ("tts_text", "spoken_text", "voice", "narration", "text"):
        value = str(item.get(key) or "").strip()
        if value:
            return value
    return ""


def project_paths(root: Path) -> dict[str, Path]:
    return {
        "project": root / "content" / "project.json",
        "content_contract": root / "content" / "content_contract.json",
        "evidence_map": root / "content" / "evidence_map.json",
        "script": root / "content" / "script.json",
        "visual_plan": root / "content" / "visual_plan.json",
        "segments": root / "content" / "segments.json",
        "qa_report": root / "content" / "qa_report.json",
    }
