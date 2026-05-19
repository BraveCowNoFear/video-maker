from __future__ import annotations

import argparse
import json
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--provider", default="")
    parser.add_argument("--voice-name", default="")
    parser.add_argument("--locale", default="")
    parser.add_argument("--source-type", default="")
    parser.add_argument("--review-status", default="unreviewed")
    parser.add_argument("--full-audio-review-status", default="")
    parser.add_argument("--ai-voice-detectability", default="")
    parser.add_argument("--human-like-delivery", default="")
    parser.add_argument("--mechanical-pause-absent", default="")
    parser.add_argument("--broadcast-tone-score", default="")
    parser.add_argument("--emotion-flatness-score", default="")
    parser.add_argument("--recovery-action-required", default="")
    parser.add_argument("--recovery-loop-completed", default="")
    parser.add_argument("--note", action="append", default=[])
    return parser.parse_args()


def parse_review_value(value: str) -> object:
    lowered = str(value).strip().lower()
    if lowered in {"true", "yes", "1", "passed", "pass", "ok"}:
        return True
    if lowered in {"false", "no", "0", "failed", "fail"}:
        return False
    return value


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    path = root / "content" / "project.json"
    project = json.loads(path.read_text(encoding="utf-8-sig"))
    profile = project.setdefault("voice_profile", {})
    profile["provider"] = args.provider
    profile["voice_name"] = args.voice_name
    profile["locale"] = args.locale
    profile["source_type"] = args.source_type
    profile["review_status"] = args.review_status
    optional_fields = {
        "full_audio_review_status": args.full_audio_review_status,
        "ai_voice_detectability": args.ai_voice_detectability,
        "human_like_delivery": args.human_like_delivery,
        "mechanical_pause_absent": args.mechanical_pause_absent,
        "broadcast_tone_score": args.broadcast_tone_score,
        "emotion_flatness_score": args.emotion_flatness_score,
        "recovery_action_required": args.recovery_action_required,
        "recovery_loop_completed": args.recovery_loop_completed,
    }
    boolean_fields = {"human_like_delivery", "mechanical_pause_absent", "recovery_action_required", "recovery_loop_completed"}
    for key, value in optional_fields.items():
        if value != "":
            profile[key] = parse_review_value(value) if key in boolean_fields else value
    if args.note:
        profile["review_notes"] = args.note
    path.write_text(json.dumps(project, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
