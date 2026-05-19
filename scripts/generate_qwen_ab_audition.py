from __future__ import annotations

import argparse
from pathlib import Path

from video_pipeline_common import cjk_count, read_json, segment_text, write_json


VARIANTS = [
    {"variant_id": "direct_natural", "instruct_delta": "自然中文讲解，直接进入正文。"},
    {"variant_id": "clear_pauses", "instruct_delta": "短句和停顿更清楚，避免播音腔。"},
    {"variant_id": "warmer_explainer", "instruct_delta": "更像真人解释给聪明观众听，克制但不冷。"},
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--mark-passed", action="store_true")
    parser.add_argument("--selected-variant-id", default="")
    return parser.parse_args()


def clip_cjk(text: str, max_cjk: int = 90) -> str:
    out: list[str] = []
    count = 0
    for ch in text:
        out.append(ch)
        if "\u4e00" <= ch <= "\u9fff":
            count += 1
        if count >= max_cjk:
            break
    return "".join(out).strip()


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    path = root / "voice_jobs" / "qwen_ab_audition.json"
    if path.exists() and not args.force:
        data = read_json(path)
    else:
        segments = read_json(root / "content" / "segments.json", [])
        texts = [segment_text(item) for item in segments if segment_text(item)]
        if not texts:
            script = read_json(root / "content" / "script.json", {})
            texts = [str(beat.get("tts_text") or beat.get("spoken_text") or "").strip() for beat in script.get("beats", [])]
            texts = [text for text in texts if text]
        if not texts:
            raise RuntimeError("No TTS text found in segments.json or script.json")
        sample_sources = [texts[0], max(texts, key=cjk_count), texts[-1]]
        jobs = []
        for idx, sample in enumerate(sample_sources, 1):
            for variant in VARIANTS:
                job_id = f"sample{idx:02d}__{variant['variant_id']}"
                jobs.append(
                    {
                        "job_id": job_id,
                        "variant_id": variant["variant_id"],
                        "text": clip_cjk(sample),
                        "instruct_delta": variant["instruct_delta"],
                        "expected_output_path": str((root / "voice_jobs" / "ab_samples" / f"{job_id}.wav").resolve()),
                        "review_status": "pending",
                        "notes": "",
                    }
                )
        data = {
            "version": "v2",
            "status": "needs_generation",
            "provider": "local-qwen",
            "jobs": jobs,
            "variants": VARIANTS,
            "selected_variant_id": "",
            "decision_notes": "",
        }
    if args.mark_passed:
        selected = args.selected_variant_id.strip()
        if selected not in {item["variant_id"] for item in VARIANTS}:
            raise RuntimeError("--selected-variant-id must be one of the known variants")
        data["status"] = "passed"
        data["selected_variant_id"] = selected
    write_json(path, data)
    print(path)


if __name__ == "__main__":
    main()
