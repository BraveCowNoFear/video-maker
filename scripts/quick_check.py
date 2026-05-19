from __future__ import annotations

import argparse
from pathlib import Path

from video_pipeline_common import project_paths, read_json, segment_text


MOTION_SCENE_WORDS = ("mechanism", "proof", "contradiction", "机制", "证明", "反直觉", "推导", "因果")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--phase", default="pre-render", choices=["draft", "pre-render", "publish", "post-submit"])
    return parser.parse_args()


def is_blank(value: object) -> bool:
    return str(value or "").strip() in {"", "todo", "tbd", "to-be-filled", "placeholder"}


def is_passed(value: object) -> bool:
    return str(value or "").strip().lower() in {"passed", "pass"}


def item_id(item: object) -> str:
    if isinstance(item, dict):
        return str(item.get("id") or item.get("event_id") or item.get("motion_event_id") or "").strip()
    return str(item or "").strip()


def require_json(path: Path, failures: list[str], label: str) -> dict:
    if not path.exists():
        failures.append(f"missing {label}: {path}")
        return {}
    data = read_json(path, {})
    if not isinstance(data, dict):
        failures.append(f"{label} must be a JSON object")
        return {}
    return data


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    paths = project_paths(root)
    failures: list[str] = []
    warnings: list[str] = []

    for name, path in paths.items():
        if not path.exists():
            failures.append(f"missing {name}: {path}")

    if failures:
        for item in failures:
            print(f"[FAIL] {item}")
        raise SystemExit(1)

    contract = read_json(paths["content_contract"])
    evidence = read_json(paths["evidence_map"])
    script = read_json(paths["script"])
    visual = read_json(paths["visual_plan"])
    segments = read_json(paths["segments"])
    qa = read_json(paths["qa_report"])
    strict = args.phase != "draft"

    for key in ("root_question", "false_easy_answer", "why_it_is_hard", "answer_shape", "primary_evidence_carrier"):
        if is_blank(contract.get(key)):
            (failures if strict else warnings).append(f"content_contract.{key} is blank")
    claims = evidence.get("claims") if isinstance(evidence, dict) else []
    if not isinstance(claims, list) or not claims:
        (failures if strict else warnings).append("evidence_map.claims[] is empty")
    else:
        for claim in claims:
            if is_blank(claim.get("claim")) or is_blank(claim.get("proof_anchor")):
                failures.append(f"claim {claim.get('id', '?')} lacks claim/proof_anchor")
            if not claim.get("source_refs") and claim.get("support_type") != "inference":
                failures.append(f"claim {claim.get('id', '?')} lacks source_refs")

    beats = script.get("beats") if isinstance(script, dict) else []
    if args.phase != "draft" and (not isinstance(beats, list) or not beats):
        failures.append("script.beats[] is empty")
    for beat in beats if isinstance(beats, list) else []:
        if is_blank(beat.get("tts_text") or beat.get("spoken_text")):
            failures.append(f"script beat {beat.get('id', '?')} lacks tts/spoken text")
        audit = beat.get("gpt_tone_audit") or {}
        if args.phase != "draft" and audit.get("status") not in {"passed", "pass"}:
            failures.append(f"script beat {beat.get('id', '?')} lacks passed gpt_tone_audit")

    scenes = visual.get("scenes") if isinstance(visual, dict) else []
    scene_by_id = {str(item.get("id")): item for item in scenes if isinstance(item, dict)}
    if args.phase != "draft" and not scene_by_id:
        failures.append("visual_plan.scenes[] is empty")

    valid_owners = {"imagegen", "sidecar-code", "real-evidence", "hybrid-layered"}
    for scene in scene_by_id.values():
        sid = scene.get("id", "?")
        owner = scene.get("visual_owner")
        if owner not in valid_owners:
            failures.append(f"scene {sid} has invalid visual_owner")
        source = scene.get("visual_source") or {}
        if owner != "real-evidence" and is_blank(source.get("path")):
            warnings.append(f"scene {sid} has no visual_source.path yet")
        motion = scene.get("motion") or {}
        text = " ".join(str(scene.get(k) or "") for k in ("cognitive_change", "visual_owner"))
        requires_motion = motion.get("required") is True or any(word in text for word in MOTION_SCENE_WORDS)
        if args.phase != "draft" and requires_motion and not motion.get("events"):
            failures.append(f"scene {sid} requires semantic motion but motion.events[] is empty")

    if args.phase != "draft":
        if not isinstance(segments, list) or not segments:
            failures.append("segments.json is empty")
        for segment in segments if isinstance(segments, list) else []:
            sid = str(segment.get("id") or "?")
            if is_blank(segment_text(segment)):
                failures.append(f"segment {sid} has no narration text")
            if segment.get("visual_owner") not in valid_owners:
                failures.append(f"segment {sid} has invalid visual_owner")
            owner = segment.get("visual_owner")
            source = str(segment.get("visual_source") or "")
            if owner in {"imagegen", "sidecar-code", "hybrid-layered"} and not source:
                failures.append(f"segment {sid} needs visual_source")
            scene_motion = scene_by_id.get(sid, {}).get("motion", {})
            scene_requires_motion = scene_motion.get("required") is True
            if scene_requires_motion and not segment.get("motion_events"):
                failures.append(f"segment {sid} drops required motion_events")
            motion_events = segment.get("motion_events") or []
            spoken_triggers = segment.get("spoken_triggers") or []
            event_ids = {item_id(item) for item in motion_events}
            event_ids.discard("")
            trigger_refs = {
                item_id((trigger or {}).get("motion_event_id") if isinstance(trigger, dict) else trigger)
                for trigger in spoken_triggers
            }
            trigger_refs.discard("")
            missing_events = sorted(trigger_refs - event_ids)
            if missing_events:
                failures.append(f"segment {sid} has spoken_triggers for missing motion_events: {', '.join(missing_events)}")
            if scene_requires_motion:
                if event_ids and not trigger_refs:
                    failures.append(f"segment {sid} has required motion_events but no spoken_triggers")
                orphan_events = sorted(event_ids - trigger_refs)
                if orphan_events:
                    failures.append(f"segment {sid} has motion_events without spoken_triggers: {', '.join(orphan_events)}")

    if args.phase in {"publish", "post-submit"}:
        if qa.get("go_no_go") != "go":
            failures.append("qa_report.go_no_go must be go for publish")
        if qa.get("blockers"):
            failures.append("qa_report.blockers is not empty")
        required_checks = ["content", "evidence", "visual_pixels", "semantic_motion", "audio", "cover", "publish_handoff"]
        checks = qa.get("checks") if isinstance(qa, dict) else {}
        if not isinstance(checks, dict):
            failures.append("qa_report.checks must be an object")
        else:
            for key in required_checks:
                if not is_passed(checks.get(key)):
                    failures.append(f"qa_report.checks.{key} must be passed for publish")
        visual_fixes = qa.get("visual_fixes", []) if isinstance(qa, dict) else []
        if isinstance(visual_fixes, list):
            for fix in visual_fixes:
                if isinstance(fix, dict) and str(fix.get("status") or "").strip().lower() == "routed_back":
                    failures.append(f"visual fix still routed_back: {fix.get('artifact_path', '?')}")
        else:
            failures.append("qa_report.visual_fixes must be a list")
        for rel in [
            "audio/master.wav",
            "voice_jobs/qwen_ab_audition.json",
            "voice_jobs/qwen_feasibility.json",
            "voice_jobs/qwen_master_status.json",
            "publish/cover.png",
            "publish/bilibili_publish_job.json",
        ]:
            if not (root / rel).exists():
                failures.append(f"missing publish artifact: {rel}")
        ab = require_json(root / "voice_jobs" / "qwen_ab_audition.json", failures, "qwen_ab_audition")
        if ab and (ab.get("status") != "passed" or is_blank(ab.get("selected_variant_id"))):
            failures.append("qwen_ab_audition.json must have status=passed and selected_variant_id")
        feasibility = require_json(root / "voice_jobs" / "qwen_feasibility.json", failures, "qwen_feasibility")
        if feasibility and feasibility.get("status") != "passed":
            failures.append("qwen_feasibility.json status must be passed")
        master = require_json(root / "voice_jobs" / "qwen_master_status.json", failures, "qwen_master_status")
        if master and (master.get("status") != "passed" or master.get("mode") != "master-track"):
            failures.append("qwen_master_status.json must have status=passed and mode=master-track")
        project = read_json(paths["project"])
        voice_review = project.get("voice_review") if isinstance(project, dict) else {}
        if not isinstance(voice_review, dict):
            failures.append("content/project.json voice_review must be an object")
        else:
            if voice_review.get("full_audio_review_status") != "passed":
                failures.append("project.voice_review.full_audio_review_status must be passed")
            if voice_review.get("human_like_delivery") is not True:
                failures.append("project.voice_review.human_like_delivery must be true")
            if voice_review.get("ai_voice_detectability") != "not_detectable":
                failures.append("project.voice_review.ai_voice_detectability must be not_detectable")

    if args.phase == "post-submit":
        result = require_json(root / "publish" / "bilibili_submission_result.json", failures, "bilibili_submission_result")
        if result:
            if result.get("status") != "submitted":
                failures.append("bilibili_submission_result.status must be submitted")
            if is_blank(result.get("bvid")) and is_blank(result.get("result_url")) and is_blank(result.get("progress_url")):
                failures.append("bilibili_submission_result must record bvid, result_url, or progress_url")
            visible = result.get("visible_verification") or {}
            for key in ["one_upload_task", "custom_cover_visible", "metadata_checked", "tags_landed", "intro_checked"]:
                if visible.get(key) is not True:
                    failures.append(f"bilibili_submission_result.visible_verification.{key} must be true")

    for item in warnings:
        print(f"[WARN] {item}")
    for item in failures:
        print(f"[FAIL] {item}")
    if failures:
        raise SystemExit(1)
    print(f"[OK] video-maker-v2 quick_check phase={args.phase}")


if __name__ == "__main__":
    main()
