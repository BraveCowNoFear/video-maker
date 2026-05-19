from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


DEFAULT_UI_WORKER_ACTIVATION_POLICY = {
    "max_active_subagents": 6,
    "required_action": "close_or_wait_one_completed_core_subagent_before_starting_publish_ui_worker",
    "preferred_release_order": [
        "acceptance-reviewer_after_go_no_go",
        "production-engineer_after_publish_handoff_ready",
    ],
    "backend_order": ["browser-harness", "desktop-control-for-windows"],
    "note": "Use browser-harness first. If a visible UI fallback is needed, release one completed core subagent before starting publish-ui-worker.",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    return parser.parse_args()


def resolve_project_path(root: Path, raw_value: str, default_rel: str) -> Path:
    value = str(raw_value or default_rel).strip()
    path = Path(value)
    if not path.is_absolute():
        path = root / path
    return path.resolve()


def load_json(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing required publish gate artifact: {path}")
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise RuntimeError(f"Publish gate artifact must be a JSON object: {path}")
    return data


def status_passed(value: object) -> bool:
    return str(value or "").strip().lower() in {"passed", "pass", "go", "approved", "ok"}


def boolish_true(value: object) -> bool:
    return value is True or str(value).strip().lower() in {"true", "yes", "1", "passed", "pass", "ok"}


def numeric_at_least(value: object, threshold: float) -> bool:
    try:
        return float(str(value).strip()) >= threshold
    except (TypeError, ValueError):
        return False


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


def require_publish_gates(root: Path, project: dict) -> None:
    quick_check = root / "scripts" / "quick_check.py"
    if quick_check.exists():
        subprocess.run([sys.executable, str(quick_check), "--root", str(root), "--phase", "publish"], check=True)

    visual_qa = load_json(root / "content" / "visual_qa_report.json")
    acceptance = load_json(root / "content" / "acceptance_report.json")
    qwen_feasibility = load_json(root / "voice_jobs" / "qwen_feasibility.json")
    qwen_status = load_json(root / "voice_jobs" / "qwen_master_status.json")
    frame_samples = list((root / "remotion_frames").glob("*.png"))

    unresolved = visual_qa.get("unresolved_blockers") or visual_qa.get("blocking_findings") or []
    if unresolved:
        raise RuntimeError(f"visual_qa_report still has unresolved blockers: {unresolved}")
    if not status_passed(visual_qa.get("go_no_go") or visual_qa.get("status")):
        raise RuntimeError("visual_qa_report must be passed/go before publish handoff")
    if not status_passed(acceptance.get("go_no_go") or acceptance.get("status")):
        raise RuntimeError("acceptance_report must be passed/go before publish handoff")
    if qwen_status.get("status") != "passed" or qwen_status.get("mode") != "master-track":
        raise RuntimeError("qwen_master_status.json must show passed master-track synthesis")
    if qwen_feasibility.get("status") != "passed":
        raise RuntimeError("qwen_feasibility.json must show passed master-track feasibility")
    if not frame_samples:
        raise RuntimeError("Missing Remotion frame samples in remotion_frames; visual QA cannot be trusted")
    if visual_qa.get("semantic_motion_present") is not True:
        raise RuntimeError("visual_qa_report must set semantic_motion_present=true before publish")
    if visual_qa.get("push_only_animation_present") is not False:
        raise RuntimeError("visual_qa_report must set push_only_animation_present=false before publish")
    if visual_qa.get("body_visual_sources_present") is not True and visual_qa.get("imagegen_body_assets_present") is not True:
        raise RuntimeError("visual_qa_report must set body_visual_sources_present=true before publish")
    if visual_qa.get("remotion_props_contract_checked") is not True:
        raise RuntimeError("visual_qa_report must set remotion_props_contract_checked=true before publish")
    if visual_qa.get("audio_visual_sync_verified") is not True:
        raise RuntimeError("visual_qa_report must set audio_visual_sync_verified=true before publish")

    voice_language = str(project.get("voice_language", "zh-CN")).lower()
    voice_profile = project.get("voice_profile", {}) or {}
    if voice_language.startswith("zh") and voice_profile.get("full_audio_review_status") != "passed":
        raise RuntimeError("Chinese publish handoff requires voice_profile.full_audio_review_status=passed")
    ai_voice_detectability = ai_voice_detectability_value(voice_profile)
    if voice_language.startswith("zh") and ai_voice_detectability not in {"not_detectable", "false", "no", "0"}:
        raise RuntimeError("Chinese publish handoff requires voice_profile.ai_voice_detectability=not_detectable")
    if voice_language.startswith("zh") and not boolish_true(voice_profile.get("human_like_delivery")):
        raise RuntimeError("Chinese publish handoff requires voice_profile.human_like_delivery=true")
    if voice_profile.get("mechanical_pause_absent") not in {None, ""} and not boolish_true(voice_profile.get("mechanical_pause_absent")):
        raise RuntimeError("Chinese publish handoff requires mechanical_pause_absent=true when reviewed")
    for key in ("broadcast_tone_score", "mechanical_pause_score", "emotion_flatness_score"):
        if numeric_at_least(voice_profile.get(key), 2):
            raise RuntimeError(f"Chinese publish handoff failed voice naturalness score: {key}={voice_profile.get(key)}")
    gate_results = acceptance.get("gate_results")
    if isinstance(gate_results, list):
        failed = [item for item in gate_results if isinstance(item, dict) and not status_passed(item.get("status"))]
        if failed:
            raise RuntimeError(f"acceptance_report.gate_results contains non-passed gates: {failed}")


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project = json.loads((root / "content" / "project.json").read_text(encoding="utf-8-sig"))
    notes = (root / "publish_notes.md").read_text(encoding="utf-8-sig") if (root / "publish_notes.md").exists() else ""
    publish = project.get("publish", {}) or {}
    video_name = project.get("output_name") or f"{root.name}.mp4"
    video_path = (root / video_name).resolve()
    cover_required = bool(publish.get("cover_required", True))
    cover_path = resolve_project_path(root, str(publish.get("cover_path") or ""), "publish/cover.png")
    cover_prompt_path = resolve_project_path(root, str(publish.get("cover_prompt_path") or ""), "publish/cover_prompt.md")
    cover_prompt = cover_prompt_path.read_text(encoding="utf-8-sig") if cover_prompt_path.exists() else ""

    if not video_path.exists():
        raise FileNotFoundError(f"Missing rendered video for Bilibili publish handoff: {video_path}")

    if cover_required and not cover_path.exists():
        hint = f"Missing required Bilibili cover: {cover_path}"
        if cover_prompt_path.exists():
            hint += f". Have visual-architect generate it with imagegen using {cover_prompt_path}, then have visual-qa-fixer visually verify or repair it before prepare_publish_job.py."
        raise FileNotFoundError(hint)

    require_publish_gates(root, project)

    job = {
        "platform": publish.get("platform", "bilibili"),
        "topic": project.get("topic", root.name),
        "video_path": str(video_path),
        "notes_path": str((root / "publish_notes.md").resolve()),
        "publish_notes_markdown": notes,
        "style": project.get("visual_style", "content-derived"),
        "voice_provider": project.get("voice_provider", "local-qwen"),
        "browser_preference": publish.get("browser_preference", "microsoft-edge-stable"),
        "automation_backend_order": publish.get("automation_backend_order", ["browser-harness", "desktop-control-for-windows"]),
        "ui_worker_activation_policy": publish.get("ui_worker_activation_policy") or DEFAULT_UI_WORKER_ACTIVATION_POLICY,
        "browser_channel": publish.get("browser_channel", "stable"),
        "browser_channel_avoid": publish.get("browser_channel_avoid", ["edge-dev"]),
        "browser_login_requirement": publish.get(
            "browser_login_requirement",
            "open bilibili in the already signed-in Microsoft Edge stable window, not Edge Dev",
        ),
        "cover_required": cover_required,
        "cover_path": str(cover_path),
        "cover_prompt_path": str(cover_prompt_path),
        "cover_prompt_markdown": cover_prompt,
        "cover_upload_verification_required": bool(publish.get("cover_upload_verification_required", True)),
        "cover_upload_verification_rule": publish.get(
            "cover_upload_verification_rule",
            "after uploading cover_path, verify the Bilibili form visibly shows the custom cover before final publish",
        ),
    }
    out_path = root / "publish" / "bilibili_publish_job.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(job, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(out_path)


if __name__ == "__main__":
    main()
