from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

from video_pipeline_common import (
    find_existing_master_audio,
    load_project,
)

NON_SEMANTIC_MOTION_VERBS = {
    "pan",
    "zoom",
    "push",
    "push_in",
    "push-in",
    "pull",
    "camera",
    "crop",
    "parallax",
    "fade",
    "dissolve",
}

BAD_ANIMATION_TOKENS = {
    "static_card_over_12s",
    "push_only_or_pan_zoom_only",
    "subtitle_explains_everything",
    "decorative_arrows_without_semantic_type",
    "decorative_character_without_variable_role",
    "formula_appears_without_visual_derivation",
    "imagegen_plate_without_semantic_motion",
}

GPT_TONE_PATTERNS = [
    ("template_reversal", r"不是.{0,24}而是"),
    ("template_you_may_think", r"你可能以为.{0,30}其实"),
    ("empty_key_phrase", r"这背后的关键是"),
    ("fake_setup", r"这就引出了"),
    ("generic_transition", r"让我们(?:先)?来看看"),
    ("video_formula", r"在这个视频中"),
    ("summary_cliche", r"综上所述|总的来说"),
    ("written_register", r"值得注意的是|从某种程度上|对于.{0,12}而言|在.{0,18}过程中"),
    ("translationese", r"这就是为什么|被设计来|有能力去|当.{0,12}涉及到"),
    ("fake_suspense", r"你绝对想不到|接下来才是重点|答案可能.{0,12}想象"),
]

TEMPLATE_POLLUTION_PATTERNS = [
    ("old_roofline_topic", r"TFLOPS|Roofline|roofline|\u663e\u5b58\u5e26\u5bbd|\u7b97\u672f\u5f3a\u5ea6|\u8ba1\u7b97\u5c4b\u9876|\u6bcf\u4e2a byte|\u77e9\u9635\u4e58"),
]


PLACEHOLDER_TEXT_MARKERS = {
    "pending",
    "todo",
    "to-be-selected",
    "to_be_selected",
    "to-be-defined",
    "to_be_defined",
    "tbd",
    "none",
    "n/a",
}


def item_id(item: dict) -> str:
    return str(item.get("id") or item.get("beat_id") or "<unknown>")


def as_list(value: object) -> list:
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return [value]
    return []


def is_blank_or_placeholder(value: object) -> bool:
    text = str(value or "").strip().lower()
    if not text or text in PLACEHOLDER_TEXT_MARKERS or "|" in text:
        return True
    return any(marker in text for marker in ("待定义", "待由", "占位", "to be defined", "to be selected"))


def normalize_sample_label(value: object) -> str:
    text = str(value or "").strip().lower().replace("-", "_").replace(" ", "_")
    if text in {"mid_motion", "middle", "mid"}:
        return "state_mid"
    return text


def has_contract_value(value: object) -> bool:
    if isinstance(value, dict):
        return any(has_contract_value(item) for item in value.values())
    if isinstance(value, list):
        return any(has_contract_value(item) for item in value)
    return not is_blank_or_placeholder(value)


def semantic_motion_events(item: dict) -> list[dict]:
    events: list[dict] = []
    for key in ("motion_events", "arrow_events", "whiteboard_events", "mechanism_layer_events"):
        for event in as_list(item.get(key)):
            if isinstance(event, dict):
                event = dict(event)
                event.setdefault("_source", key)
                events.append(event)
    return events


def event_verb(event: dict) -> str:
    for key in ("verb", "semantic_type", "draw", "erase", "cross_out", "cutaway", "flow", "pulse", "pressure_zone", "zoom_in", "loop_cycle"):
        value = str(event.get(key) or "").strip().lower().replace(" ", "_")
        if value:
            return value
    return ""


def event_id(event: dict) -> str:
    for key in ("id", "event_id", "ref", "name"):
        value = str(event.get(key) or "").strip()
        if value:
            return value
    return ""


def event_start(event: dict) -> float | None:
    for key in ("t_start", "start", "time_sec", "appears_on"):
        value = event.get(key)
        if value in {None, ""}:
            continue
        try:
            return float(value)
        except (TypeError, ValueError):
            return None
    return None


def trigger_ref(trigger: dict) -> str:
    for key in ("motion_event_ref", "visual_event_ref", "event_ref", "target_event_id"):
        value = str(trigger.get(key) or "").strip()
        if value:
            return value
    return ""


def uses_ai_video(item: dict) -> bool:
    text = field_text(item, ("visual_technology_choice", "engine_provenance", "visual_source_contract", "sidecar_render_contract")).lower()
    policy = item.get("ai_video_policy")
    if isinstance(policy, dict):
        explicit = policy.get("ai_video_used")
        if explicit is True or str(explicit).strip().lower() in {"true", "yes", "1", "used"}:
            return True
    return any(token in text for token in ("ai video", "ai_video", "video generation", "veo", "sora", "runway", "pika"))


def event_is_semantic(event: dict) -> bool:
    verb = event_verb(event)
    if not verb or verb in NON_SEMANTIC_MOTION_VERBS:
        return False
    if str(event.get("_source") or "") in {"arrow_events", "whiteboard_events", "mechanism_layer_events"}:
        return True
    return bool(str(event.get("target") or event.get("reason") or event.get("from") or event.get("to") or "").strip())


def segment_requires_semantic_motion(item: dict) -> bool:
    representation = str(item.get("primary_representation") or "").strip().lower().replace("-", "_")
    if representation in {"real_screenshot", "source_document_proof", "latex_source"}:
        return False
    if item.get("semantic_motion_required") is False and str(item.get("semantic_motion_not_required_reason") or "").strip():
        return False
    if representation in {"animation", "remotion_animation", "hybrid", "semantic_motion"}:
        return True
    if any(semantic_motion_events(item)):
        return True
    story_turn = str(item.get("story_turn") or "").strip().lower()
    return story_turn in {"contradiction", "mechanism_model"}


def has_state_triplet(item: dict) -> bool:
    return not (
        is_blank_or_placeholder(item.get("state_before"))
        or is_blank_or_placeholder(item.get("state_mid"))
        or is_blank_or_placeholder(item.get("state_after"))
    )


def has_sample_evidence(item: dict) -> bool:
    if has_state_triplet(item):
        return True
    samples = as_list(item.get("sample_frames"))
    if len([sample for sample in samples if has_contract_value(sample)]) >= 2:
        return True
    sync_contract = item.get("sync_contract")
    if isinstance(sync_contract, dict):
        for key in ("sample_frames", "frame_ranges", "proof_frames", "camera_path_samples", "data_frame_manifest", "sidecar_sample_frames"):
            value = sync_contract.get(key)
            if isinstance(value, list) and len([sample for sample in value if has_contract_value(sample)]) >= 2:
                return True
            if isinstance(value, str) and value.strip() and not is_blank_or_placeholder(value):
                return True
    provenance = item.get("engine_provenance")
    if isinstance(provenance, dict):
        for key in ("render_report", "source_frame_sequence", "sidecar_sample_frames", "data_manifest"):
            if has_contract_value(provenance.get(key)):
                return True
    return False


def has_tracking_target(item: dict) -> bool:
    for key in ("primary_variable", "viewer_should_track_variable", "proof_anchor_ref", "boundary_label", "visual_focus"):
        if not is_blank_or_placeholder(item.get(key)):
            return True
    assertion = item.get("semantic_motion_assertion")
    return isinstance(assertion, dict) and any(
        not is_blank_or_placeholder(assertion.get(key))
        for key in ("viewer_track", "primary_variable", "proof_target", "semantic_delta_per_sample")
    )


def has_sync_anchor(item: dict) -> bool:
    triggers = [trigger for trigger in as_list(item.get("spoken_triggers")) if isinstance(trigger, dict)]
    if triggers:
        return True
    sync_contract = item.get("sync_contract")
    if isinstance(sync_contract, dict):
        return any(
            has_contract_value(sync_contract.get(key))
            for key in ("spoken_triggers", "trigger_timecodes", "frame_ranges", "voice_timing_manifest", "sample_frames")
        )
    return False


def validate_animation_gate(
    segments: list[dict],
    visual_qa_report: dict,
    phase: str,
    hard_failures: list[str],
    warnings: list[str],
) -> None:
    required_segments = [item for item in segments if segment_requires_semantic_motion(item)]
    if phase not in {"post-render", "publish", "full"}:
        if required_segments:
            warnings.append("Semantic animation events are required before post-render/publish; pan/zoom over imagegen plates will not pass.")
        return

    missing_motion: list[str] = []
    missing_sample_evidence: list[str] = []
    missing_track_target: list[str] = []
    missing_triggers: list[str] = []
    missing_sync_contracts: list[str] = []
    unlinked_triggers: list[str] = []
    missing_strategy: list[str] = []
    bad_risks: list[str] = []
    for item in required_segments:
        sid = item_id(item)
        strategy = str(item.get("motion_strategy") or "").strip()
        if is_blank_or_placeholder(strategy) and is_blank_or_placeholder(item.get("cognitive_mode")):
            missing_strategy.append(sid)
        if not has_sample_evidence(item):
            missing_sample_evidence.append(sid)
        if not has_tracking_target(item):
            missing_track_target.append(sid)
        required_contract_keys = ("visual_technology_choice", "sync_contract", "semantic_motion_assertion", "engine_provenance")
        for key in required_contract_keys:
            if not has_contract_value(item.get(key)):
                missing_sync_contracts.append(f"{sid}.{key}")
        if uses_ai_video(item):
            policy = item.get("ai_video_policy")
            if not isinstance(policy, dict):
                missing_sync_contracts.append(f"{sid}.ai_video_policy")
            else:
                if policy.get("not_evidence") is not True:
                    missing_sync_contracts.append(f"{sid}.ai_video_policy.not_evidence")
                if policy.get("not_primary_variable") is not True:
                    missing_sync_contracts.append(f"{sid}.ai_video_policy.not_primary_variable")

        events = [event for event in semantic_motion_events(item) if event_is_semantic(event)]
        if not events:
            missing_motion.append(sid)

        triggers = [trigger for trigger in as_list(item.get("spoken_triggers")) if isinstance(trigger, dict)]
        if not has_sync_anchor(item):
            missing_triggers.append(sid)
        else:
            event_ids = {event_id(event) for event in events if event_id(event)}
            for trigger in triggers:
                phrase = str(trigger.get("phrase") or trigger.get("spoken_phrase") or "").strip()
                ref = trigger_ref(trigger)
                if is_blank_or_placeholder(phrase) or not ref:
                    unlinked_triggers.append(f"{sid} -> {phrase or 'missing phrase'}")
                elif event_ids and ref not in event_ids:
                    unlinked_triggers.append(f"{sid} -> {phrase} -> {ref}")

        risks = {str(risk).strip().lower() for risk in as_list(item.get("bad_animation_risks"))}
        blocked = sorted(risks & BAD_ANIMATION_TOKENS)
        if blocked:
            bad_risks.append(f"{sid} -> {', '.join(blocked)}")

    if missing_motion:
        hard_failures.append(
            "Semantic explainer scenes need motion_events/arrow_events/whiteboard_events/mechanism_layer_events; camera pan/zoom does not count: "
            + "; ".join(missing_motion)
        )
    if missing_sample_evidence:
        hard_failures.append("Animated/sync-critical scenes must provide semantic sample evidence such as before/mid/after, setup/reveal/result, proof frames, camera-path samples, or a sidecar frame manifest: " + "; ".join(missing_sample_evidence))
    if missing_track_target:
        hard_failures.append("Animated/sync-critical scenes must name the variable, proof target, boundary, or visual focus the viewer should track: " + "; ".join(missing_track_target))
    if missing_triggers:
        hard_failures.append("Narration-driven animation requires spoken_triggers on every nontrivial scene: " + "; ".join(missing_triggers))
    if missing_sync_contracts:
        hard_failures.append("Animated scenes must declare technology, sync, semantic assertion, and engine provenance fields; AI-video policy is required only when AI video is used: " + "; ".join(missing_sync_contracts))
    if unlinked_triggers:
        hard_failures.append("spoken_triggers must name a phrase and link to motion events: " + "; ".join(unlinked_triggers))
    if missing_strategy:
        hard_failures.append("Animated scenes must declare a content-derived motion_strategy or cognitive_mode: " + "; ".join(missing_strategy))
    if bad_risks:
        hard_failures.append("Bad animation blockers present: " + "; ".join(bad_risks))

    if is_publish_like_phase(phase):
        if visual_qa_report.get("semantic_motion_present") is not True:
            hard_failures.append("visual_qa_report must explicitly set semantic_motion_present=true before publish.")
        if visual_qa_report.get("push_only_animation_present") is not False:
            hard_failures.append("visual_qa_report must explicitly set push_only_animation_present=false before publish.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--phase", choices=["pre-render", "post-render", "publish", "full"], default="full")
    parser.add_argument("--strict", action="store_true")
    return parser.parse_args()


def narration_text(item: dict) -> str:
    for key in ("tts_text", "spoken_text", "voice_spoken", "narration_text", "voice"):
        value = str(item.get(key) or "").strip()
        if value:
            return value
    return ""


def cjk_count(text: str) -> int:
    return len(re.findall(r"[\u3400-\u9fff]", text))


def passed_status(value: object) -> bool:
    return str(value or "").strip().lower() in {"passed", "pass", "go", "approved", "ok"}


def is_publish_like_phase(phase: str) -> bool:
    return phase in {"publish", "full"}


def boolish_true(value: object) -> bool:
    return value is True or str(value).strip().lower() in {"true", "yes", "1", "passed", "pass", "ok"}


def boolish_false(value: object) -> bool:
    return value is False or str(value).strip().lower() in {"false", "no", "0", "absent", "none"}


def ai_voice_detectability_value(voice_profile: dict) -> str:
    value = voice_profile.get("ai_voice_detectability")
    if value not in {None, ""}:
        return str(value).strip().lower()
    legacy = voice_profile.get("ai_voice_detectable")
    if legacy is False:
        return "not_detectable"
    if legacy is True:
        return "detectable"
    return str(legacy or "").strip().lower()


def numeric_at_least(value: object, threshold: float) -> bool:
    try:
        return float(str(value).strip()) >= threshold
    except (TypeError, ValueError):
        return False


def load_object(path: Path, hard_failures: list[str]) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        hard_failures.append(f"cannot read JSON object {path}: {exc}")
        return {}
    if not isinstance(data, dict):
        hard_failures.append(f"JSON artifact must be an object: {path}")
        return {}
    return data


SEMANTIC_STORY_TURNS = {
    "false_easy_answer",
    "contradiction",
    "mechanism_model",
    "proof_anchor",
    "boundary",
    "transfer_rule",
}

SEMANTIC_VISUAL_TOKENS = (
    "flowchart",
    "process map",
    "system map",
    "mechanism",
    "diagram",
    "schematic",
    "cutaway",
    "exploded",
    "comparison",
    "whiteboard",
    "checklist",
    "formula",
    "流程",
    "系统图",
    "机制",
    "示意",
    "剖面",
    "爆炸",
    "对照",
    "白板",
    "公式",
)


def normalize_asset_path(value: object) -> str:
    return str(value or "").strip().replace("\\", "/").lstrip("./")


def field_text(item: dict, keys: tuple[str, ...]) -> str:
    return " ".join(str(item.get(key) or "") for key in keys)


def segment_asset_path(item: dict) -> str:
    for key in ("asset", "asset_path", "imagegen_asset", "sidecar_asset", "evidence_asset", "visual_asset", "remotion_asset"):
        value = normalize_asset_path(item.get(key))
        if value:
            return value
    return ""


def is_imagegen_asset_path(value: str) -> bool:
    normalized = normalize_asset_path(value).lower()
    return "/assets/imagegen/" in f"/{normalized}" and Path(normalized).suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}


def is_body_visual_source_path(value: str) -> bool:
    normalized = normalize_asset_path(value).lower()
    suffix = Path(normalized).suffix.lower()
    if suffix not in {".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".webm", ".json"}:
        return False
    return any(
        token in f"/{normalized}"
        for token in (
            "/assets/imagegen/",
            "/assets/sidecars/",
            "/assets/real/",
            "/assets/screenshots/",
            "/sidecar/",
            "/remotion_frames/",
        )
    )


def asset_file_exists(root: Path, asset: str) -> bool:
    normalized = normalize_asset_path(asset)
    if not normalized:
        return False
    asset_path = Path(normalized)
    if asset_path.is_absolute():
        return asset_path.exists()
    candidates = [
        root / normalized,
        root / "remotion" / "public" / normalized,
    ]
    return any(candidate.exists() for candidate in candidates)


def has_reviewable_sidecar_or_motion_source(item: dict) -> bool:
    ownership = str(item.get("visual_ownership_mode") or "").strip().lower()
    tech = field_text(item, ("visual_technology_choice", "engine_provenance", "visual_source_contract", "sidecar_render_contract")).lower()
    if ownership in {"code_or_sidecar_owned_scene", "code_owned_scene"} and any(
        token in tech for token in ("manim", "motion canvas", "motion-canvas", "threejs", "three.js", "blender", "lottie", "rive")
    ):
        return True
    representation = str(item.get("primary_representation") or "").strip().lower().replace("-", "_")
    return representation in {"animation"} and bool(semantic_motion_events(item)) and "remotion" not in tech


def uses_imagegen_base_with_remotion_variables(item: dict) -> bool:
    asset = segment_asset_path(item)
    if not is_imagegen_asset_path(asset):
        return False
    text = field_text(
        item,
        (
            "primary_representation",
            "visual_ownership_mode",
            "visual_technology_choice",
            "engine_provenance",
            "visual_source_contract",
            "sidecar_render_contract",
            "what_motion_engine_owns",
            "semantic_motion_assertion",
        ),
    ).lower().replace("-", "_")
    if "remotion" not in text:
        return False
    variable_tokens = ("variable", "变量", "force", "力线", "arrow", "曲线", "path", "trajectory", "com", "滑车", "geometry")
    return any(token in text for token in variable_tokens)


def requires_body_visual_source(item: dict) -> bool:
    if item.get("body_visual_source_required") is False and str(item.get("body_visual_source_not_required_reason") or "").strip():
        return False

    representation = str(item.get("primary_representation") or "").strip().lower().replace("-", "_")
    if representation in {"latex_source"}:
        return False
    if representation in {"imagegen", "hybrid", "imagegen_direct_render", "real_screenshot", "source_document_proof"}:
        return True

    story_turn = str(item.get("story_turn") or "").strip().lower()
    if story_turn in SEMANTIC_STORY_TURNS:
        cognitive_mode = str(item.get("cognitive_mode") or "").lower()
        return True

    text = field_text(
        item,
        (
            "visual_job",
            "visual_focus",
            "shot_role",
            "title",
            "subtitle",
            "motion_verb",
            "viewer_should_track_variable",
        ),
    ).lower()
    return any(token in text for token in SEMANTIC_VISUAL_TOKENS)

def collect_visual_asset_jobs(visual_asset_plan: dict) -> list[dict]:
    jobs: list[dict] = []
    collections: list[object] = [
        visual_asset_plan.get("asset_jobs"),
        visual_asset_plan.get("assets"),
    ]
    asset_rules = visual_asset_plan.get("asset_rules")
    if isinstance(asset_rules, dict):
        collections.append(asset_rules.get("asset_jobs"))

    for collection in collections:
        if not isinstance(collection, list):
            continue
        for entry in collection:
            if isinstance(entry, dict):
                jobs.append(entry)
    return jobs


def job_asset_path(job: dict) -> str:
    for key in ("asset", "asset_path", "output_path", "target_path", "remotion_asset", "final_path", "path"):
        value = normalize_asset_path(job.get(key))
        if value:
            return value
    return ""


def job_has_provenance(job: dict) -> bool:
    provider = str(job.get("provider") or job.get("engine") or "").strip()
    provider_l = provider.lower()
    if any(token in provider_l for token in ("placeholder", "fake", "mock")):
        return False
    detail_keys = (
        "source_generated_image",
        "prompt_path",
        "imagegen_prompt",
        "prompt",
        "source_asset",
        "sidecar_source",
        "source_frame_sequence",
        "visual_source_contract",
        "sidecar_render_contract",
        "generated_by",
        "source_url",
        "render_report",
    )
    detail_present = any(str(job.get(key) or "").strip() for key in detail_keys)
    if not detail_present:
        return False
    if provider_l.startswith("gpt-image") or "imagegen" in provider_l or provider_l in {
        "manim",
        "blender",
        "motion-canvas",
        "threejs",
        "three.js",
        "rive",
        "lottie",
        "gsap",
    }:
        return True
    return bool(job.get("render_report") or job.get("source_url") or job.get("source_asset"))


def validate_imagegen_body_gate(
    root: Path,
    segments: list[dict],
    visual_asset_plan: dict,
    visual_qa_report: dict,
    phase: str,
    hard_failures: list[str],
    warnings: list[str],
) -> None:
    required_segments = [item for item in segments if requires_body_visual_source(item)]
    if phase not in {"post-render", "publish", "full"}:
        if required_segments:
            warnings.append("Body semantic scenes require visual sources with provenance before post-render/publish.")
        return

    missing_assets: list[str] = []
    body_sources: list[tuple[str, str]] = []
    imagegen_remotion_variable_layers: list[str] = []
    for item in required_segments:
        segment_id = str(item.get("id") or item.get("beat_id") or "<unknown>")
        asset = segment_asset_path(item)
        if uses_imagegen_base_with_remotion_variables(item):
            imagegen_remotion_variable_layers.append(segment_id)
        if has_reviewable_sidecar_or_motion_source(item):
            body_sources.append((segment_id, "reviewable_sidecar_or_motion_source"))
            continue
        if not asset or not is_body_visual_source_path(asset) or not asset_file_exists(root, asset):
            missing_assets.append(f"{segment_id} -> {asset or 'missing asset'}")
            continue
        body_sources.append((segment_id, normalize_asset_path(asset)))

    if required_segments and missing_assets:
        hard_failures.append(
            "Body semantic scenes must render from existing imagegen asset sources, sidecar renders, real screenshots/video frames, or reviewable sidecar motion sources: "
            + "; ".join(missing_assets)
        )
    if imagegen_remotion_variable_layers:
        hard_failures.append(
            "Imagegen base + Remotion variable explanation is not an acceptable publish visual; route these scenes back to visual-architect for imagegen-owned frames or sidecar render: "
            + "; ".join(imagegen_remotion_variable_layers)
        )

    if not body_sources:
        hard_failures.append("No body visual sources detected; cover-only imagegen is not a valid video-maker output.")

    asset_jobs = collect_visual_asset_jobs(visual_asset_plan)
    if body_sources and not asset_jobs:
        hard_failures.append("visual_asset_plan.asset_jobs must list body visual sources with provenance; placeholder strings are not enough.")

    missing_job_provenance: list[str] = []
    for segment_id, asset in body_sources:
        matching_jobs = [
            job
            for job in asset_jobs
            if str(job.get("scene_id") or job.get("segment_id") or job.get("beat_id") or "") == segment_id
            or normalize_asset_path(job_asset_path(job)) == asset
        ]
        if not matching_jobs or not any(job_has_provenance(job) for job in matching_jobs):
            missing_job_provenance.append(f"{segment_id} -> {asset}")
    if missing_job_provenance:
        hard_failures.append(
            "Every body visual source needs an asset_jobs entry with provider/source/prompt/render provenance: "
            + "; ".join(missing_job_provenance)
        )

    direct_list = visual_asset_plan.get("must_render_directly_with_imagegen")
    if isinstance(direct_list, list):
        direct_paths = [normalize_asset_path(item).lower() for item in direct_list]
        if direct_paths and all("cover" in path or path.startswith("publish/") for path in direct_paths):
            hard_failures.append("visual_asset_plan only lists cover as imagegen direct render; body scenes must be listed too.")

    if is_publish_like_phase(phase):
        if visual_qa_report.get("body_visual_sources_present") is not True and visual_qa_report.get("imagegen_body_assets_present") is not True:
            hard_failures.append("visual_qa_report must explicitly set body_visual_sources_present=true before publish.")
        if visual_qa_report.get("imagegen_base_plus_remotion_variables_detected") is True or visual_qa_report.get("imagegen_base_plus_remotion_variables_absent") is False:
            hard_failures.append("visual_qa_report records imagegen base + Remotion variables; publish must fail until visual ownership is rebuilt.")


def validate_visual_qa_motion_evidence(
    segments: list[dict],
    visual_qa_report: dict,
    phase: str,
    hard_failures: list[str],
    warnings: list[str],
) -> None:
    if phase not in {"post-render", "publish", "full"}:
        return
    required_ids = {item_id(item) for item in segments if segment_requires_semantic_motion(item)}
    per_scene = visual_qa_report.get("per_scene_motion_checks") or visual_qa_report.get("motion_checks") or []
    checked_ids: set[str] = set()
    sample_failures: list[str] = []
    if isinstance(per_scene, list):
        for check in per_scene:
            if not isinstance(check, dict):
                continue
            sid = str(check.get("scene_id") or check.get("segment_id") or check.get("beat_id") or check.get("id") or "").strip()
            if sid:
                checked_ids.add(sid)
            samples = check.get("sample_frames") or check.get("samples") or []
            labels = {normalize_sample_label(sample.get("label")) for sample in as_list(samples) if isinstance(sample, dict)}
            enough_samples = len([sample for sample in as_list(samples) if has_contract_value(sample)]) >= 2
            has_state_samples = {"state_before", "state_mid", "state_after"} <= labels
            has_equivalent_evidence = boolish_true(check.get("semantic_sample_evidence_present")) or has_contract_value(
                check.get("sample_evidence") or check.get("proof_frames") or check.get("camera_path_samples") or check.get("sidecar_frame_manifest")
            )
            if sid and not (has_state_samples or enough_samples or has_equivalent_evidence):
                sample_failures.append(sid)
    missing = sorted(required_ids - checked_ids)
    message_target = hard_failures if is_publish_like_phase(phase) else warnings
    if missing:
        message_target.append("visual_qa_report.per_scene_motion_checks must cover every semantic-motion scene: " + "; ".join(missing))
    if sample_failures:
        message_target.append("per-scene visual QA must include semantic sample evidence: before/mid/after, setup/reveal/result, proof frames, camera-path samples, or sidecar frame manifests: " + "; ".join(sample_failures))
    if is_publish_like_phase(phase) and required_ids:
        if visual_qa_report.get("remotion_props_contract_checked") is not True:
            hard_failures.append("visual_qa_report must set remotion_props_contract_checked=true after inspecting remotion/input-props.json.")
        if visual_qa_report.get("audio_visual_sync_verified") is not True:
            hard_failures.append("visual_qa_report must set audio_visual_sync_verified=true after comparing voice timing, motion events, and frame samples.")
        if visual_qa_report.get("semantic_sample_evidence_present") is not True and required_ids:
            warnings.append("visual_qa_report should set semantic_sample_evidence_present=true after checking semantic sample frames or equivalent evidence.")
        sync_checks = visual_qa_report.get("spoken_trigger_sync_checks") or []
        if not isinstance(sync_checks, list) or not sync_checks:
            hard_failures.append("visual_qa_report.spoken_trigger_sync_checks must record trigger-to-motion/frame checks for semantic-motion scenes.")


def validate_remotion_props_contract(
    root: Path,
    segments: list[dict],
    phase: str,
    hard_failures: list[str],
    warnings: list[str],
) -> None:
    props_path = root / "remotion" / "input-props.json"
    if not props_path.exists():
        if phase in {"post-render", "publish", "full"}:
            hard_failures.append("Missing remotion/input-props.json; cannot verify that motion contracts reached Remotion.")
        return
    props = load_object(props_path, hard_failures)
    prop_segments = props.get("segments")
    if not isinstance(prop_segments, list):
        hard_failures.append("remotion/input-props.json must contain segments[].")
        return
    by_id = {str(item.get("id") or ""): item for item in prop_segments if isinstance(item, dict)}
    missing: list[str] = []
    dropped: list[str] = []
    for item in segments:
        if not segment_requires_semantic_motion(item):
            continue
        sid = item_id(item)
        prop_item = by_id.get(sid)
        if not prop_item:
            missing.append(sid)
            continue
        prop_sync = prop_item.get("syncContract") if isinstance(prop_item.get("syncContract"), dict) else {}
        has_prop_sync_anchor = bool(as_list(prop_item.get("spokenTriggers"))) or has_contract_value(prop_sync)
        has_prop_state_triplet = not (
            is_blank_or_placeholder(prop_item.get("stateBefore"))
            or is_blank_or_placeholder(prop_item.get("stateMid"))
            or is_blank_or_placeholder(prop_item.get("stateAfter"))
        )
        has_prop_samples = len([sample for sample in as_list(prop_item.get("sampleFrames")) if has_contract_value(sample)]) >= 2
        has_prop_track_target = not (
            is_blank_or_placeholder(prop_item.get("primaryVariable"))
            and is_blank_or_placeholder(prop_item.get("viewerShouldTrackVariable"))
            and is_blank_or_placeholder(prop_item.get("visualJob"))
        )
        if not has_prop_sync_anchor:
            dropped.append(f"{sid}.spokenTriggers|syncContract")
        if not (has_prop_state_triplet or has_prop_samples):
            dropped.append(f"{sid}.sampleFrames|stateBefore/stateMid/stateAfter")
        if not has_prop_track_target:
            dropped.append(f"{sid}.primaryVariable|viewerShouldTrackVariable|visualJob")
        event_fields = ("motionEvents", "arrowEvents", "whiteboardEvents", "mechanismLayerEvents")
        if not any(as_list(prop_item.get(key)) for key in event_fields):
            dropped.append(f"{sid}.motionEvents|arrowEvents|whiteboardEvents|mechanismLayerEvents")
        for key in ("visualTechnologyChoice", "syncContract", "semanticMotionAssertion", "engineProvenance"):
            if not has_contract_value(prop_item.get(key)):
                dropped.append(f"{sid}.{key}")
        if uses_ai_video(item) and not has_contract_value(prop_item.get("aiVideoPolicy")):
            dropped.append(f"{sid}.aiVideoPolicy")
        source_narration = narration_text(item)
        for index, trigger in enumerate(as_list(prop_item.get("spokenTriggers"))):
            if not isinstance(trigger, dict):
                dropped.append(f"{sid}.spokenTriggers[{index}]=not_object")
                continue
            phrase = str(trigger.get("phrase") or trigger.get("spoken_phrase") or "").strip()
            has_time = any(not is_blank_or_placeholder(trigger.get(key)) for key in ("time_sec", "t_sec", "frame"))
            if not has_time:
                dropped.append(f"{sid}.spokenTriggers[{index}].time_sec_or_frame")
            if phrase and source_narration and phrase not in source_narration:
                dropped.append(f"{sid}.spokenTriggers[{index}].phrase_not_in_narration")
        prop_asset = str(prop_item.get("asset") or prop_item.get("sidecarAsset") or prop_item.get("evidenceAsset") or "")
        prop_visual_source = prop_item.get("visualSourceContract") or prop_item.get("visualTechnologyChoice")
        if requires_body_visual_source(item) and not prop_asset and not has_contract_value(prop_visual_source):
            dropped.append(f"{sid}.asset|sidecarAsset|evidenceAsset|visualSourceContract=missing")
    if missing:
        hard_failures.append("Remotion props are missing semantic scenes: " + "; ".join(missing))
    if dropped:
        hard_failures.append("Remotion props dropped motion/visual-source contract fields: " + "; ".join(dropped))


def collect_narration_texts(narration_doc: dict, segments: list[dict]) -> list[tuple[str, str]]:
    texts: list[tuple[str, str]] = []
    for beat in as_list(narration_doc.get("beats")):
        if not isinstance(beat, dict):
            continue
        sid = item_id(beat)
        text = str(beat.get("polished_narration") or beat.get("tts_text") or beat.get("spoken_text") or "").strip()
        if text:
            texts.append((sid, text))
    for segment in segments:
        text = narration_text(segment)
        if text:
            texts.append((item_id(segment), text))
    return texts


def validate_narration_style_gate(
    narration_doc: dict,
    segments: list[dict],
    phase: str,
    hard_failures: list[str],
    warnings: list[str],
) -> None:
    hits: list[str] = []
    for sid, text in collect_narration_texts(narration_doc, segments):
        for name, pattern in GPT_TONE_PATTERNS:
            for match in re.finditer(pattern, text):
                hits.append(f"{sid}:{name}:{match.group(0)[:32]}")
        sentence_lengths = [cjk_count(sentence) for sentence in re.split(r"[。！？!?；;]", text) if sentence.strip()]
        for length in sentence_lengths:
            if length >= 55:
                hits.append(f"{sid}:long_sentence:{length}CJK")
    unresolved_audits: list[str] = []
    for beat in as_list(narration_doc.get("beats")):
        if not isinstance(beat, dict):
            continue
        audit = beat.get("gpt_tone_audit") or beat.get("style_check") or {}
        if isinstance(audit, dict):
            status = str(audit.get("status") or "").strip().lower()
            rewrite_required = audit.get("rewrite_required")
            rewrite_done = audit.get("rewrite_done")
            if status == "hard_fail" or (rewrite_required is True and rewrite_done is not True):
                unresolved_audits.append(item_id(beat))
    if hits or unresolved_audits:
        message = "GPT-like narration patterns detected; rewrite before TTS, do not publish polished-but-template text: "
        details = "; ".join([*hits[:10], *(f"{sid}:unresolved_audit" for sid in unresolved_audits)])
        if phase in {"publish", "full"}:
            hard_failures.append(message + details)
        else:
            warnings.append(message + details)


def validate_voice_naturalness_gate(
    root: Path,
    project: dict,
    phase: str,
    hard_failures: list[str],
    warnings: list[str],
) -> None:
    if not str(project.get("voice_language", "zh-CN")).lower().startswith("zh"):
        return
    voice_profile = project.get("voice_profile", {}) or {}
    ab_paths = [
        root / "voice_jobs" / "qwen_ab_audition.json",
        root / "voice_jobs" / "voice_ab_test_report.json",
    ]
    ab_report = next((path for path in ab_paths if path.exists()), None)
    sample_results = voice_profile.get("sample_ab_results")
    ab_data = load_object(ab_report, hard_failures) if ab_report else {}
    ai_detectability = ai_voice_detectability_value(voice_profile)
    hard_issues: list[str] = []
    if is_publish_like_phase(phase) and not ab_report and not sample_results:
        hard_issues.append("missing voice_jobs/qwen_ab_audition.json or voice_profile.sample_ab_results")
    if is_publish_like_phase(phase) and ab_report:
        status = str(ab_data.get("status") or "").strip().lower()
        selected = str(ab_data.get("selected_variant_id") or "").strip()
        if status not in {"passed", "pass", "approved"}:
            hard_issues.append(f"qwen_ab_audition.status={status or 'missing'}")
        if not selected:
            hard_issues.append("qwen_ab_audition.selected_variant_id is missing")
    if ai_detectability and ai_detectability not in {"not_detectable", "false", "no", "0"}:
        hard_issues.append(f"ai_voice_detectability={ai_detectability}")
    human_like_delivery = voice_profile.get("human_like_delivery")
    if is_publish_like_phase(phase) and not boolish_true(human_like_delivery):
        hard_issues.append("human_like_delivery is not true/passed")
    if voice_profile.get("mechanical_pause_absent") not in {None, ""} and not boolish_true(voice_profile.get("mechanical_pause_absent")):
        hard_issues.append(f"mechanical_pause_absent={voice_profile.get('mechanical_pause_absent')}")
    for key in ("mechanical_pause_detected", "broadcast_tone_detected", "emotion_too_flat"):
        value = voice_profile.get(key)
        if value is True or str(value).strip().lower() in {"true", "yes", "detected"}:
            hard_issues.append(f"{key}={value}")
    for key in ("broadcast_tone_score", "mechanical_pause_score", "emotion_flatness_score"):
        if numeric_at_least(voice_profile.get(key), 2):
            hard_issues.append(f"{key}={voice_profile.get(key)}")
    if voice_profile.get("recovery_action_required") is True and voice_profile.get("recovery_loop_completed") is not True:
        hard_issues.append("recovery_action_required=true but recovery_loop_completed is not true")
    if hard_issues:
        message = "AI voice is still detectable or not fully reviewed; redo narration segmentation/Qwen instruct before post-processing: " + "; ".join(hard_issues)
        if is_publish_like_phase(phase):
            hard_failures.append(message)
        else:
            warnings.append(message)


def audio_duration_sec(path: Path) -> float | None:
    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path), "rb") as audio:
                frames = audio.getnframes()
                rate = audio.getframerate()
            return frames / float(rate or 1)
        except wave.Error:
            return None

    try:
        from mutagen.mp3 import MP3  # type: ignore

        return float(MP3(str(path)).info.length)
    except Exception:
        pass

    ffmpeg = shutil.which("ffmpeg") or r"C:\Program Files\File Converter\ffmpeg.exe"
    if Path(ffmpeg).exists() or shutil.which("ffmpeg"):
        proc = subprocess.run(
            [ffmpeg, "-i", str(path)],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace",
        )
        match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stdout)
        if match:
            hours, minutes, seconds = match.groups()
            return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    return None


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    phase = args.phase
    hard_failures: list[str] = []
    warnings: list[str] = []

    project_path = root / "content" / "project.json"
    problem_path = root / "content" / "problem_contract.json"
    audience_path = root / "content" / "audience_contract.json"
    opening_path = root / "content" / "opening_contract.json"
    meaning_path = root / "content" / "meaning_contract.json"
    evidence_path = root / "content" / "evidence_map.json"
    script_draft_path = root / "content" / "script_draft.json"
    narration_path = root / "content" / "narration_polish.json"
    segments_path = root / "content" / "segments.json"
    notes_path = root / "publish_notes.md"
    outline_path = root / "content" / "outline_plan.json"
    depth_path = root / "content" / "depth_contract.json"
    detail_path = root / "content" / "detail_weave.json"
    style_contract_path = root / "content" / "style_contract.json"
    shot_intents_path = root / "content" / "shot_intents.json"
    visual_asset_plan_path = root / "content" / "visual_asset_plan.json"
    screenshot_plan_path = root / "content" / "screenshot_plan.json"
    visual_qa_report_path = root / "content" / "visual_qa_report.json"
    acceptance_report_path = root / "content" / "acceptance_report.json"
    remotion_dir = root / "remotion"
    remotion_entry_path = remotion_dir / "src" / "index.ts"
    remotion_video_path = remotion_dir / "src" / "Video.tsx"
    remotion_package_path = remotion_dir / "package.json"

    for required in [
        project_path,
        problem_path,
        audience_path,
        opening_path,
        meaning_path,
        evidence_path,
        script_draft_path,
        narration_path,
        segments_path,
        notes_path,
        outline_path,
        depth_path,
        detail_path,
        style_contract_path,
        shot_intents_path,
        visual_asset_plan_path,
        screenshot_plan_path,
        visual_qa_report_path,
        acceptance_report_path,
        remotion_entry_path,
        remotion_video_path,
        remotion_package_path,
    ]:
        if not required.exists():
            hard_failures.append(f"missing required file: {required}")
    if not remotion_video_path.exists():
        hard_failures.append(
            "remotion/src/Video.tsx is intentionally not scaffolded by video-maker. "
            "Have visual-architect generate episode-specific Remotion code from content contracts, shot intents, visual ownership, and visual_asset_plan before rendering."
        )

    if hard_failures:
        for item in hard_failures:
            print(f"[FAIL] {item}")
        sys.exit(1)

    project, segments = load_project(root)
    shot_intents = json.loads(shot_intents_path.read_text(encoding="utf-8-sig"))
    style_contract = json.loads(style_contract_path.read_text(encoding="utf-8-sig"))
    narration_doc = load_object(narration_path, hard_failures)
    visual_asset_plan = load_object(visual_asset_plan_path, hard_failures)
    visual_qa_report = load_object(visual_qa_report_path, hard_failures)
    acceptance_report = load_object(acceptance_report_path, hard_failures)

    if not segments:
        hard_failures.append("segments.json is empty; generate a beat-driven scene list before rendering")
    if str(style_contract.get("prompt_mode") or "") != "style-not-template":
        warnings.append("style_contract.json 没有明确声明 style-not-template；可能会重新滑回固定模板思路。")

    provider = str(project.get("voice_provider", "local-qwen"))
    voice_language = str(project.get("voice_language", "zh-CN")).lower()
    workflow = project.get("voice_workflow", {}) or {}
    voice_profile = project.get("voice_profile", {}) or {}
    local_qwen = ((project.get("voice_settings") or {}).get("local_qwen") or {})
    local_qwen_enabled = bool(local_qwen.get("enabled", False))
    local_qwen_python = Path(str(local_qwen.get("python_executable") or "")) if local_qwen else Path()
    local_qwen_model_dir = Path(str(local_qwen.get("model_dir") or "")) if local_qwen else Path()
    local_qwen_ready = local_qwen_enabled and local_qwen_python.exists() and local_qwen_model_dir.exists()

    if provider in {"preview-edge-tts", "edge-tts"}:
        warnings.append("voice_provider 仍是预览级 TTS，适合粗剪，不建议直接发布。")
    elif provider == "local-qwen" and local_qwen_enabled and not local_qwen_ready:
        warnings.append("voice_settings.local_qwen 已启用，但本地 Qwen 12Hz Python 或 model_dir 路径不存在。")

    if voice_language.startswith("zh") and workflow.get("accent_review_required", True):
        if provider != "local-qwen" and str(voice_profile.get("review_status", "unreviewed")).lower() != "passed":
            warnings.append("中文终版配音尚未通过听感验收；先确认没有外国人口音或明显翻译腔。")

    voice_locale = str(voice_profile.get("locale", "")).lower()
    if voice_language.startswith("zh") and voice_locale and not voice_locale.startswith("zh"):
        warnings.append(f"当前 voice_profile.locale={voice_locale}；中文旁白存在外国人口音风险。")

    render_pipeline = project.get("render_pipeline", {}) or {}
    if str(render_pipeline.get("engine") or "").lower() != "remotion":
        hard_failures.append("render_pipeline.engine must be remotion; legacy slide assembly is no longer the production path.")

    visual_video_source = remotion_video_path.read_text(encoding="utf-8-sig")
    if "contentPlane" in visual_video_source:
        hard_failures.append("Remotion Video.tsx still contains legacy contentPlane static-card scaffold; upgrade the motion shell before rendering.")
    polluted = [label for label, pattern in TEMPLATE_POLLUTION_PATTERNS if re.search(pattern, visual_video_source, flags=re.IGNORECASE)]
    if polluted:
        hard_failures.append("Remotion Video.tsx contains old topic-specific scaffold text: " + ", ".join(polluted))

    for item in segments:
        if item.get("type") == "slide":
            warnings.append(f"segment {item.get('id')} still uses legacy type=slide; treat it as a Remotion scene before final render.")
        if item.get("type") == "demo":
            video_path = root / item["video"]
            if not video_path.exists():
                placeholder_path = item.get("placeholder")
                if placeholder_path and (root / placeholder_path).exists():
                    warnings.append(f"segment {item.get('id')} demo 录像缺失；Remotion 可先用占位场景信息顶上，但不要把临时占位当终版渲染路径。")
                else:
                    hard_failures.append(f"missing demo video and placeholder: {video_path}")
        if "待由" in str(item.get("voice") or ""):
            warnings.append(f"segment {item.get('id')} 仍是占位旁白；先完成 content compile 再出片。")
        if not str(item.get("shot_role") or "").strip():
            hard_failures.append(f"segment {item.get('id')} 缺少 shot_role；scene compiler 必须按镜头职责而不是页面模板工作。")
        if not isinstance(item.get("scene_prompt_basis"), dict):
            hard_failures.append(f"segment {item.get('id')} 缺少 scene_prompt_basis；无法追溯 style contract -> shot intent -> scene prompt 链路。")
        elif str((item.get("scene_prompt_basis") or {}).get("style_contract") or "") != "content/style_contract.json":
            warnings.append(f"segment {item.get('id')} 的 style_contract 引用异常；检查 scene_prompt_basis。")

    validate_imagegen_body_gate(root, segments, visual_asset_plan, visual_qa_report, phase, hard_failures, warnings)
    validate_animation_gate(segments, visual_qa_report, phase, hard_failures, warnings)
    validate_visual_qa_motion_evidence(segments, visual_qa_report, phase, hard_failures, warnings)
    validate_remotion_props_contract(root, segments, phase, hard_failures, warnings)
    validate_narration_style_gate(narration_doc, segments, phase, hard_failures, warnings)
    validate_voice_naturalness_gate(root, project, phase, hard_failures, warnings)

    intent_beats = shot_intents.get("beats")
    if not isinstance(intent_beats, list) or not intent_beats:
        hard_failures.append("shot_intents.json 为空；coordinator 需要先把 beat 职责路由给 visual/content owner 编译成 shot intent。")
    elif len(intent_beats) != len(segments):
        warnings.append("shot_intents.json 与 segments.json 数量不一致；可能存在未对齐的镜头职责。")

    master_audio = find_existing_master_audio(root)
    if workflow.get("narration_mode") == "master-track-preferred" and not master_audio:
        message = "当前项目要求整段 master-track，但还没有生成 master audio。"
        if phase in {"post-render", "publish", "full"}:
            hard_failures.append(message)
        else:
            warnings.append(message)
    elif master_audio:
        duration = audio_duration_sec(master_audio)
        total_cjk = cjk_count("\n".join(narration_text(item) for item in segments))
        try:
            target_cpm = int(local_qwen.get("target_cjk_chars_per_minute") or 0)
            min_cpm = int(local_qwen.get("acceptable_cjk_chars_per_minute_min") or 0)
            max_cpm = int(local_qwen.get("acceptable_cjk_chars_per_minute_max") or 0)
        except (TypeError, ValueError):
            target_cpm = min_cpm = max_cpm = 0
        if duration and total_cjk and min_cpm > 0 and max_cpm > 0:
            actual_cpm = total_cjk / (duration / 60.0)
            if actual_cpm < min_cpm or actual_cpm > max_cpm:
                warnings.append(
                    f"master audio 语速偏离本期配置：约 {actual_cpm:.0f} 中文字/分钟，目标 {target_cpm or 'unset'}，可接受区间 {min_cpm}-{max_cpm}；若内容、中文听感、视觉 QA 和发布资产都通过，可直接发布。"
                )
        full_review_status = str(voice_profile.get("full_audio_review_status") or "unreviewed").lower()
        if voice_language.startswith("zh") and full_review_status != "passed":
            message = "中文终版必须完整听完 master 音频并确认全程不是乱码/火星语/外语/无意义音节、语速不过慢；voice_profile.full_audio_review_status 仍未 passed。"
            if is_publish_like_phase(phase):
                hard_failures.append(message)
            else:
                warnings.append(message)

    qwen_status_path = root / "voice_jobs" / "qwen_master_status.json"
    if phase in {"post-render", "publish", "full"} and provider == "local-qwen":
        feasibility_path = root / "voice_jobs" / "qwen_feasibility.json"
        if not feasibility_path.exists():
            hard_failures.append("Missing voice_jobs/qwen_feasibility.json after local-qwen feasibility precheck.")
        else:
            feasibility = load_object(feasibility_path, hard_failures)
            if str(feasibility.get("status") or "").lower() != "passed":
                hard_failures.append("qwen_feasibility.json must show status=passed before publish.")
        if not qwen_status_path.exists():
            hard_failures.append("Missing voice_jobs/qwen_master_status.json after local-qwen synthesis.")
        else:
            qwen_status = load_object(qwen_status_path, hard_failures)
            if qwen_status.get("status") != "passed" or qwen_status.get("mode") != "master-track":
                hard_failures.append("qwen_master_status.json must show status=passed and mode=master-track.")

    frame_samples = list((root / "remotion_frames").glob("*.png"))
    if phase in {"post-render", "publish", "full"} and not frame_samples:
        hard_failures.append("Missing Remotion frame samples in remotion_frames for visual QA.")

    unresolved_visual = visual_qa_report.get("unresolved_blockers") or visual_qa_report.get("blocking_findings") or []
    if unresolved_visual:
        if is_publish_like_phase(phase):
            hard_failures.append(f"visual_qa_report has unresolved blockers: {unresolved_visual}")
        else:
            warnings.append(f"visual_qa_report has unresolved blockers: {unresolved_visual}")
    visual_status = visual_qa_report.get("go_no_go") or visual_qa_report.get("status")
    acceptance_status = acceptance_report.get("go_no_go") or acceptance_report.get("status")
    if is_publish_like_phase(phase):
        if not passed_status(visual_status):
            hard_failures.append("visual_qa_report must be passed/go before publish.")
        if not passed_status(acceptance_status):
            hard_failures.append("acceptance_report must be passed/go before publish.")
    else:
        if not passed_status(visual_status):
            warnings.append("visual_qa_report 尚未 passed/go；渲染可继续，但不能发布。")
        if not passed_status(acceptance_status):
            warnings.append("acceptance_report 尚未 passed/go；渲染可继续，但不能发布。")

    if hard_failures:
        for item in hard_failures:
            print(f"[FAIL] {item}")
        sys.exit(1)

    for item in warnings:
        print(f"[WARN] {item}")

    print("[OK] project structure looks usable")
    if warnings and args.strict:
        sys.exit(2)


if __name__ == "__main__":
    main()
