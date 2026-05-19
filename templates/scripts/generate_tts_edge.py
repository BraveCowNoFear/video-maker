from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

import edge_tts

from video_pipeline_common import join_voice_blocks, load_project


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


async def synthesize(text: str, out_path: Path, voice: str, rate: str, pitch: str) -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(str(out_path))


async def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project, segments = load_project(root)
    edge_cfg = ((project.get("voice_settings") or {}).get("edge_preview") or {})
    voice = str(edge_cfg.get("voice") or "zh-CN-XiaoxiaoNeural")
    rate = str(edge_cfg.get("rate") or "+2%")
    pitch = str(edge_cfg.get("pitch") or "+0Hz")

    out_dir = root / "audio"
    out_dir.mkdir(parents=True, exist_ok=True)

    out_path = out_dir / "master.mp3"
    if out_path.exists() and not args.force:
        print(f"[skip] {out_path}")
        return
    text = join_voice_blocks(segments, project)
    await synthesize(text, out_path, voice, rate, pitch)
    print(f"[ok] {out_path}")


if __name__ == "__main__":
    asyncio.run(main())
