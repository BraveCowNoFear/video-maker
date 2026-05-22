from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from video_pipeline_common import (
    MOTION_SCENE_WORDS,
    REQUIRED_QA_CHECKS,
    VALID_VISUAL_ENGINES,
    VALID_VISUAL_OWNERS,
    project_paths,
    read_json,
    segment_text,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--phase", default="pre-render", choices=["draft", "pre-render", "publish", "post-submit"])
    return parser.parse_args()


def is_blank(value: object) -> bool:
    return str(value or "").strip().lower() in {"", "todo", "tbd", "to-be-filled", "placeholder"}


def is_passed(value: object) -> bool:
    return str(value or "").strip().lower() in {"passed", "pass"}


def item_id(item: object) -> str:
    if isinstance(item, dict):
        return str(item.get("id") or item.get("event_id") or item.get("motion_event_id") or "").strip()
    return str(item or "").strip()


def require_json(path: Path, failures: list[str], label: str) -> dict[str, Any]:
    if not path.exists():
        failures.append(f"missing {label}: {path}")
        return {}
    data = read_json(path, {})
    if not isinstance(data, dict):
        failures.append(f"{label} must be a JSON object")
        return {}
    return data


def add_by_phase(phase: str, warnings: list[str], failures: list[str], message: str) -> None:
    (failures if phase != "draft" else warnings).append(message)


def mentions_remotion(value: Any) -> bool:
    return "remotion" in json.dumps(value, ensure_ascii=False, sort_keys=True).lower()


def mentions_html_visualization(value: Any) -> bool:
    text = json.dumps(value, ensure_ascii=False, sort_keys=True).lower()
    blocked = ("html2d", "html/css", "react", "next.js", "nextjs", "shadcn")
    if any(item in text for item in blocked):
        return True
    return "html" in text and any(item in text for item in ("visual", "scene", "render", "sidecar"))


def check_required_files(paths: dict[str, Path], failures: list[str]) -> bool:
    for name, path in paths.items():
        if not path.exists():
            failures.append(f"missing {name}: {path}")
    return not failures


def check_contract(contract: dict[str, Any], phase: str, warnings: list[str], failures: list[str]) -> None:
    for key in ("root_question", "false_easy_answer", "why_it_is_hard", "answer_shape", "primary_evidence_carrier"):
        if is_blank(contract.get(key)):
            add_by_phase(phase, warnings, failures, f"content_contract.{key} is blank")


def check_project(project: dict[str, Any], failures: list[str]) -> None:
    render = project.get("render") if isinstance(project, dict) else {}
    if isinstance(render, dict) and mentions_remotion(render):
        failures.append("project.render must not reference Remotion for new video-maker projects")
    if isinstance(render, dict) and mentions_html_visualization(render):
        failures.append("project.render must not use HTML/CSS/html2d/frontend pages as the visualization layer")


def check_evidence(evidence: dict[str, Any], phase: str, warnings: list[str], failures: list[str]) -> set[str]:
    claims = evidence.get("claims") if isinstance(evidence, dict) else []
    claim_ids: set[str] = set()
    if not isinstance(claims, list) or not claims:
        add_by_phase(phase, warnings, failures, "evidence_map.claims[] is empty")
        return claim_ids
    for claim in claims:
        if not isinstance(claim, dict):
            failures.append("evidence_map.claims[] items must be objects")
            continue
        cid = claim.get("id", "?")
        if is_blank(cid):
            failures.append("evidence_map.claims[] item lacks id")
        else:
            claim_ids.add(str(cid))
        if is_blank(claim.get("claim")) or is_blank(claim.get("proof_anchor")):
            failures.append(f"claim {cid} lacks claim/proof_anchor")
        if not claim.get("source_refs") and claim.get("support_type") != "inference":
            failures.append(f"claim {cid} lacks source_refs")
        if phase != "draft" and is_blank(claim.get("overclaim_boundary")):
            failures.append(f"claim {cid} lacks overclaim_boundary")
    return claim_ids


def check_script(script: dict[str, Any], phase: str, failures: list[str], claim_ids: set[str]) -> set[str]:
    beats = script.get("beats") if isinstance(script, dict) else []
    beat_ids: set[str] = set()
    if phase != "draft" and (not isinstance(beats, list) or not beats):
        failures.append("script.beats[] is empty")
    for beat in beats if isinstance(beats, list) else []:
        if not isinstance(beat, dict):
            failures.append("script.beats[] items must be objects")
            continue
        bid = beat.get("id", "?")
        if is_blank(bid):
            failures.append("script.beats[] item lacks id")
        else:
            beat_ids.add(str(bid))
        for ref in beat.get("claim_refs") or []:
            if claim_ids and str(ref) not in claim_ids:
                failures.append(f"script beat {bid} references missing claim {ref}")
        if is_blank(beat.get("tts_text") or beat.get("spoken_text")):
            failures.append(f"script beat {bid} lacks tts/spoken text")
        audit = beat.get("gpt_tone_audit") or {}
        if phase != "draft" and (not isinstance(audit, dict) or audit.get("status") not in {"passed", "pass"}):
            failures.append(f"script beat {bid} lacks passed gpt_tone_audit")
    return beat_ids


def scene_requires_motion(scene: dict[str, Any]) -> bool:
    motion = scene.get("motion") or {}
    text = " ".join(str(scene.get(k) or "") for k in ("cognitive_change", "visual_owner"))
    return (isinstance(motion, dict) and motion.get("required") is True) or any(word in text for word in MOTION_SCENE_WORDS)


def check_visual_plan(
    visual: dict[str, Any],
    phase: str,
    warnings: list[str],
    failures: list[str],
    beat_ids: set[str],
) -> dict[str, dict[str, Any]]:
    scenes = visual.get("scenes") if isinstance(visual, dict) else []
    scene_by_id: dict[str, dict[str, Any]] = {}
    if not isinstance(scenes, list):
        failures.append("visual_plan.scenes must be a list")
        return scene_by_id
    for scene in scenes:
        if not isinstance(scene, dict):
            failures.append("visual_plan.scenes[] items must be objects")
            continue
        sid = str(scene.get("id") or "").strip()
        if not sid:
            failures.append("visual_plan.scenes[] item lacks id")
            continue
        if beat_ids and sid not in beat_ids:
            warnings.append(f"scene {sid} has no matching script beat")
        scene_by_id[sid] = scene
    if phase != "draft" and not scene_by_id:
        failures.append("visual_plan.scenes[] is empty")

    for sid, scene in scene_by_id.items():
        owner = scene.get("visual_owner")
        if owner not in VALID_VISUAL_OWNERS:
            failures.append(f"scene {sid} has invalid visual_owner")
        source = scene.get("visual_source") or {}
        engine = scene.get("visual_engine")
        if is_blank(engine) and isinstance(source, dict):
            engine = source.get("kind")
        if engine not in VALID_VISUAL_ENGINES:
            failures.append(f"scene {sid} has invalid or missing visual_engine")
        if mentions_remotion(scene):
            failures.append(f"scene {sid} must not reference Remotion or Remotion-style animation")
        if mentions_html_visualization(scene):
            failures.append(f"scene {sid} must not use HTML/CSS/html2d/frontend pages as the visualization layer")
        if owner != "real-evidence" and (not isinstance(source, dict) or is_blank(source.get("path"))):
            add_by_phase(phase, warnings, failures, f"scene {sid} has no visual_source.path yet")
        if isinstance(source, dict) and source.get("kind") and engine in VALID_VISUAL_ENGINES and source.get("kind") != engine:
            failures.append(f"scene {sid} visual_source.kind does not match visual_engine")
        if phase != "draft" and engine in {"manim", "blender", "threejs", "motion_canvas"}:
            render_command = scene.get("render_command") or {}
            if not isinstance(render_command, dict) or is_blank(render_command.get("executable")):
                failures.append(f"scene {sid} uses {engine} but lacks render_command.executable")
        motion = scene.get("motion") or {}
        if phase != "draft" and scene_requires_motion(scene) and (not isinstance(motion, dict) or not motion.get("events")):
            failures.append(f"scene {sid} requires semantic motion but motion.events[] is empty")
    return scene_by_id


def check_segments(
    segments: Any,
    scene_by_id: dict[str, dict[str, Any]],
    phase: str,
    failures: list[str],
) -> None:
    if phase == "draft":
        return
    if not isinstance(segments, list) or not segments:
        failures.append("segments.json is empty")
        return
    for segment in segments:
        if not isinstance(segment, dict):
            failures.append("segments.json items must be objects")
            continue
        sid = str(segment.get("id") or "?")
        if is_blank(segment_text(segment)):
            failures.append(f"segment {sid} has no narration text")
        owner = segment.get("visual_owner")
        if owner not in VALID_VISUAL_OWNERS:
            failures.append(f"segment {sid} has invalid visual_owner")
        engine = segment.get("visual_engine")
        if engine is not None and engine not in VALID_VISUAL_ENGINES:
            failures.append(f"segment {sid} has invalid visual_engine")
        if mentions_remotion(segment):
            failures.append(f"segment {sid} must not reference Remotion or Remotion-style animation")
        if mentions_html_visualization(segment):
            failures.append(f"segment {sid} must not use HTML/CSS/html2d/frontend pages as the visualization layer")
        if scene_by_id and sid not in scene_by_id:
            failures.append(f"segment {sid} has no matching visual_plan scene")
        if owner in {"imagegen", "sidecar-code", "hybrid-layered"} and not str(segment.get("visual_source") or ""):
            failures.append(f"segment {sid} needs visual_source")
        check_motion_sync(segment, scene_by_id.get(sid, {}), failures)


def check_motion_sync(segment: dict[str, Any], scene: dict[str, Any], failures: list[str]) -> None:
    sid = str(segment.get("id") or "?")
    scene_motion = scene.get("motion", {}) if isinstance(scene, dict) else {}
    scene_requires = isinstance(scene_motion, dict) and scene_motion.get("required") is True
    if scene_requires and not segment.get("motion_events"):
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
    if scene_requires:
        if event_ids and not trigger_refs:
            failures.append(f"segment {sid} has required motion_events but no spoken_triggers")
        orphan_events = sorted(event_ids - trigger_refs)
        if orphan_events:
            failures.append(f"segment {sid} has motion_events without spoken_triggers: {', '.join(orphan_events)}")


def check_publish(root: Path, project: dict[str, Any], qa: dict[str, Any], failures: list[str]) -> None:
    if qa.get("go_no_go") != "go":
        failures.append("qa_report.go_no_go must be go for publish")
    if qa.get("blockers"):
        failures.append("qa_report.blockers is not empty")
    checks = qa.get("checks") if isinstance(qa, dict) else {}
    if not isinstance(checks, dict):
        failures.append("qa_report.checks must be an object")
    else:
        for key in REQUIRED_QA_CHECKS:
            if not is_passed(checks.get(key)):
                failures.append(f"qa_report.checks.{key} must be passed for publish")

    visual_fixes = qa.get("visual_fixes", []) if isinstance(qa, dict) else []
    if not isinstance(visual_fixes, list):
        failures.append("qa_report.visual_fixes must be a list")
    else:
        for fix in visual_fixes:
            if isinstance(fix, dict) and str(fix.get("status") or "").strip().lower() == "routed_back":
                failures.append(f"visual fix still routed_back: {fix.get('artifact_path', '?')}")

    require_publish_files(root, failures)
    check_tts_manifests(root, failures)
    check_voice_review(project, failures)


def require_publish_files(root: Path, failures: list[str]) -> None:
    for rel in [
        "audio/master.wav",
        "voice_jobs/tts_audition.json",
        "voice_jobs/tts_feasibility.json",
        "voice_jobs/tts_master_status.json",
        "publish/cover.png",
        "publish/bilibili_publish_job.json",
    ]:
        if not (root / rel).exists():
            failures.append(f"missing publish artifact: {rel}")


def check_tts_manifests(root: Path, failures: list[str]) -> None:
    ab = require_json(root / "voice_jobs" / "tts_audition.json", failures, "tts_audition")
    if ab and (ab.get("status") != "passed" or is_blank(ab.get("selected_voice_id"))):
        failures.append("tts_audition.json must have status=passed and selected_voice_id")
    feasibility = require_json(root / "voice_jobs" / "tts_feasibility.json", failures, "tts_feasibility")
    if feasibility and feasibility.get("status") != "passed":
        failures.append("tts_feasibility.json status must be passed")
    master = require_json(root / "voice_jobs" / "tts_master_status.json", failures, "tts_master_status")
    if master and (master.get("status") != "passed" or master.get("mode") != "master-track"):
        failures.append("tts_master_status.json must have status=passed and mode=master-track")


def check_voice_review(project: dict[str, Any], failures: list[str]) -> None:
    voice_review = project.get("voice_review") if isinstance(project, dict) else {}
    if not isinstance(voice_review, dict):
        failures.append("content/project.json voice_review must be an object")
        return
    if voice_review.get("full_audio_review_status") != "passed":
        failures.append("project.voice_review.full_audio_review_status must be passed")
    if voice_review.get("human_like_delivery") is not True:
        failures.append("project.voice_review.human_like_delivery must be true")
    if voice_review.get("ai_voice_detectability") != "not_detectable":
        failures.append("project.voice_review.ai_voice_detectability must be not_detectable")


def check_post_submit(root: Path, failures: list[str]) -> None:
    result = require_json(root / "publish" / "bilibili_submission_result.json", failures, "bilibili_submission_result")
    if not result:
        return
    if result.get("status") != "submitted":
        failures.append("bilibili_submission_result.status must be submitted")
    if is_blank(result.get("bvid")) and is_blank(result.get("result_url")) and is_blank(result.get("progress_url")):
        failures.append("bilibili_submission_result must record bvid, result_url, or progress_url")
    visible = result.get("visible_verification") or {}
    for key in ["one_upload_task", "custom_cover_visible", "metadata_checked", "tags_landed", "intro_checked"]:
        if not isinstance(visible, dict) or visible.get(key) is not True:
            failures.append(f"bilibili_submission_result.visible_verification.{key} must be true")


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    paths = project_paths(root)
    failures: list[str] = []
    warnings: list[str] = []

    if not check_required_files(paths, failures):
        print_results(args.phase, warnings, failures)

    project = read_json(paths["project"])
    contract = read_json(paths["content_contract"])
    evidence = read_json(paths["evidence_map"])
    script = read_json(paths["script"])
    visual = read_json(paths["visual_plan"])
    segments = read_json(paths["segments"])
    qa = read_json(paths["qa_report"])

    check_project(project, failures)
    check_contract(contract, args.phase, warnings, failures)
    claim_ids = check_evidence(evidence, args.phase, warnings, failures)
    beat_ids = check_script(script, args.phase, failures, claim_ids)
    scene_by_id = check_visual_plan(visual, args.phase, warnings, failures, beat_ids)
    check_segments(segments, scene_by_id, args.phase, failures)
    if args.phase in {"publish", "post-submit"}:
        check_publish(root, project, qa, failures)
    if args.phase == "post-submit":
        check_post_submit(root, failures)
    print_results(args.phase, warnings, failures)


def print_results(phase: str, warnings: list[str], failures: list[str]) -> None:
    for item in warnings:
        print(f"[WARN] {item}")
    for item in failures:
        print(f"[FAIL] {item}")
    if failures:
        raise SystemExit(1)
    print(f"[OK] video-maker quick_check phase={phase}")


if __name__ == "__main__":
    main()
