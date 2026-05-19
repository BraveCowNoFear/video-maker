from __future__ import annotations

import argparse
import json
from pathlib import Path

from video_pipeline_common import load_project, segment_narration_text


VARIANTS = [
    {
        "variant_id": "project_instruct",
        "qwen_instruct_delta": "Use the episode-specific voice contract and keep one continuous human delivery.",
    },
    {
        "variant_id": "sentence_split_variant",
        "qwen_instruct_delta": "Test whether clearer spoken clauses and pause placement sound more natural for this script.",
    },
    {
        "variant_id": "delivery_variant",
        "qwen_instruct_delta": "Test an alternate delivery based on this episode's intended viewer relationship; avoid announcer, customer-service, or ad-read tone.",
    },
]


SAMPLE_SPECS = [
    ("opening_context", "opening hook and first model setup"),
    ("densest_explanation", "dense terminology, numbers, model names, or mechanism explanation"),
    ("closing_or_transfer", "closing transfer rule and emotional baseline"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--mark-passed", action="store_true")
    parser.add_argument("--selected-variant-id", default="")
    return parser.parse_args()


def cjk_count(text: str) -> int:
    return sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")


def clip_text(text: str, max_cjk: int) -> str:
    if cjk_count(text) <= max_cjk:
        return text.strip()
    out: list[str] = []
    count = 0
    for ch in text:
        out.append(ch)
        if "\u4e00" <= ch <= "\u9fff":
            count += 1
        if count >= max_cjk:
            break
    return "".join(out).strip()


def choose_samples(project: dict, segments: list[dict]) -> list[dict]:
    texts = [segment_narration_text(item, project) for item in segments]
    texts = [text for text in texts if text.strip()]
    if not texts:
        raise RuntimeError("No narration text found in segments.json")

    local_qwen = ((project.get("voice_settings") or {}).get("local_qwen") or {})
    opening = texts[0]
    ending = texts[-1]
    middle_pool = texts[1:-1] or texts
    dense = max(middle_pool, key=cjk_count)

    source_texts = {
        "opening_context": opening,
        "densest_explanation": dense,
        "closing_or_transfer": ending,
    }
    samples: list[dict] = []
    for sample_id, purpose in SAMPLE_SPECS:
        configured_max = ((local_qwen.get("ab_sample_max_cjk") or {}).get(sample_id) if isinstance(local_qwen.get("ab_sample_max_cjk"), dict) else None)
        try:
            max_cjk = int(configured_max)
        except (TypeError, ValueError):
            max_cjk = max(80, cjk_count(source_texts[sample_id]) // 2)
        text = clip_text(source_texts[sample_id], max_cjk)
        samples.append(
            {
                "sample_id": sample_id,
                "purpose": purpose,
                "target_cjk_chars": max_cjk,
                "text": text,
                "cjk_chars": cjk_count(text),
            }
        )
    return samples


def build_jobs(samples: list[dict], root: Path) -> list[dict]:
    jobs: list[dict] = []
    for sample in samples:
        for variant in VARIANTS:
            job_id = f"{sample['sample_id']}__{variant['variant_id']}"
            jobs.append(
                {
                    "job_id": job_id,
                    "sample_id": sample["sample_id"],
                    "variant_id": variant["variant_id"],
                    "text": sample["text"],
                    "qwen_instruct_delta": variant["qwen_instruct_delta"],
                    "expected_output_path": str((root / "voice_jobs" / "ab_samples" / f"{job_id}.wav").resolve()),
                    "review_status": "pending",
                    "notes": "",
                }
            )
    return jobs


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    out_path = root / "voice_jobs" / "qwen_ab_audition.json"
    if out_path.exists() and not args.force:
        data = json.loads(out_path.read_text(encoding="utf-8-sig"))
    else:
        project, segments = load_project(root)
        samples = choose_samples(project, segments)
        data = {
            "version": "v1",
            "status": "needs_generation",
            "provider": "local-qwen",
            "mode": "short-sample-ab-before-master",
            "samples": samples,
            "variants": VARIANTS,
            "jobs": build_jobs(samples, root),
            "selected_variant_id": "",
            "decision_notes": "",
            "publish_gate": "status must be passed and selected_variant_id must be set before master-track synthesis",
        }

    if args.mark_passed:
        selected = args.selected_variant_id.strip()
        if not selected:
            raise RuntimeError("--mark-passed requires --selected-variant-id")
        valid = {item["variant_id"] for item in VARIANTS}
        if selected not in valid:
            raise RuntimeError(f"Unknown selected variant: {selected}")
        data["status"] = "passed"
        data["selected_variant_id"] = selected

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(out_path)


if __name__ == "__main__":
    main()
