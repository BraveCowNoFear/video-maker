from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import wave
from pathlib import Path

from video_pipeline_common import find_existing_master_audio, load_project, segment_narration_text


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    return parser.parse_args()


def audio_duration_sec(path: Path) -> float | None:
    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path), "rb") as audio:
                frames = audio.getnframes()
                rate = audio.getframerate()
            return frames / float(rate or 1)
        except wave.Error:
            return None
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


def text_weight(text: str) -> float:
    cleaned = text.strip()
    if not cleaned:
        return 1.0
    punctuation_bonus = sum(cleaned.count(ch) for ch in "，。！？；：,.!?;:")
    return max(len(cleaned) + punctuation_bonus * 2, 1)


def public_asset_ref(root: Path, value: str) -> str:
    raw = str(value or "").strip()
    if not raw or re.match(r"^(https?:|data:)", raw):
        return raw
    normalized = raw.replace("\\", "/")
    if normalized.startswith(("assets/", "audio/")):
        return normalized
    source = Path(raw)
    if not source.is_absolute():
        source = root / source
    if not source.exists() or not source.is_file():
        return normalized
    public_assets = root / "remotion" / "public" / "assets"
    imagegen_marker = "assets/imagegen/"
    sidecar_marker = "assets/sidecars/"
    real_marker = "assets/real/"
    normalized_source = str(source).replace("\\", "/")
    if imagegen_marker in normalized or imagegen_marker in normalized_source:
        target_dir = public_assets / "imagegen"
        target_ref = f"assets/imagegen/{source.name}"
    elif sidecar_marker in normalized or sidecar_marker in normalized_source or "sidecar" in normalized_source.lower():
        target_dir = public_assets / "sidecars"
        target_ref = f"assets/sidecars/{source.name}"
    elif real_marker in normalized or real_marker in normalized_source or "screenshot" in normalized_source.lower():
        target_dir = public_assets / "real"
        target_ref = f"assets/real/{source.name}"
    else:
        target_dir = public_assets
        target_ref = f"assets/{source.name}"
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / source.name
    if source.resolve() != target.resolve():
        shutil.copy2(source, target)
    return target_ref


def as_list(value: object) -> list:
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return [value]
    return []


def clone_jsonable(value: object) -> object:
    return json.loads(json.dumps(value, ensure_ascii=False))


def event_id(event: object) -> str:
    if not isinstance(event, dict):
        return ""
    for key in ("id", "event_id", "ref", "name"):
        value = str(event.get(key) or "").strip()
        if value:
            return value
    return ""


def time_spoken_triggers(narration: str, triggers: list, duration_sec: float, fps: int) -> list:
    text = narration or ""
    total = max(len(text), 1)
    timed: list = []
    for trigger in triggers:
        if not isinstance(trigger, dict):
            continue
        item = dict(trigger)
        phrase = str(item.get("phrase") or item.get("spoken_phrase") or "").strip()
        if "time_sec" not in item and "t_sec" in item:
            item["time_sec"] = item["t_sec"]
        if "time_sec" not in item and "time_ratio" in item:
            try:
                item["time_sec"] = float(item["time_ratio"]) * duration_sec
            except (TypeError, ValueError):
                pass
        if "time_sec" not in item and phrase:
            pos = text.find(phrase)
            if pos >= 0:
                item["time_sec"] = (pos / total) * duration_sec
        if "time_sec" in item:
            try:
                item["frame"] = int(round(float(item["time_sec"]) * fps))
            except (TypeError, ValueError):
                pass
        timed.append(item)
    return timed


def sample_frames_from_contract(item: dict, duration_sec: float, fps: int) -> list[dict]:
    samples = item.get("sample_frames")
    if isinstance(samples, list) and samples:
        return clone_jsonable(samples)  # type: ignore[return-value]
    sync_contract = item.get("sync_contract")
    if isinstance(sync_contract, dict):
        for key in ("sample_frames", "proof_frames", "camera_path_samples", "sidecar_sample_frames"):
            contract_samples = sync_contract.get(key)
            if isinstance(contract_samples, list) and contract_samples:
                return clone_jsonable(contract_samples)  # type: ignore[return-value]
    ratios = [("state_before", 0.15), ("state_mid", 0.52), ("state_after", 0.88)]
    return [
        {
            "label": label,
            "time_sec": round(duration_sec * ratio, 3),
            "frame": int(round(duration_sec * ratio * fps)),
        }
        for label, ratio in ratios
    ]


def copy_motion_contract(item: dict, narration: str, duration_sec: float, fps: int) -> dict:
    motion_events = clone_jsonable(as_list(item.get("motion_events")))
    arrow_events = clone_jsonable(as_list(item.get("arrow_events")))
    whiteboard_events = clone_jsonable(as_list(item.get("whiteboard_events")))
    mechanism_events = clone_jsonable(as_list(item.get("mechanism_layer_events")))
    raw_triggers = as_list(item.get("spoken_triggers"))
    spoken_triggers = time_spoken_triggers(narration, raw_triggers, duration_sec, fps)
    return {
        "motionStrategy": str(item.get("motion_strategy") or ""),
        "cognitiveMode": str(item.get("cognitive_mode") or ""),
        "cognitiveOperation": str(item.get("cognitive_operation") or ""),
        "visualOwnershipMode": str(item.get("visual_ownership_mode") or ""),
        "visualTechnologyChoice": clone_jsonable(item.get("visual_technology_choice") or {}),
        "whyThisTool": str(item.get("why_this_tool") or ""),
        "whatImagegenOwns": clone_jsonable(item.get("what_imagegen_owns") or ""),
        "whatMotionEngineOwns": clone_jsonable(item.get("what_motion_engine_owns") or ""),
        "layerManifest": clone_jsonable(item.get("layer_manifest") or []),
        "visualSourceContract": clone_jsonable(item.get("visual_source_contract") or item.get("sidecar_render_contract") or {}),
        "syncContract": clone_jsonable(item.get("sync_contract") or {}),
        "semanticMotionAssertion": clone_jsonable(item.get("semantic_motion_assertion") or {}),
        "engineProvenance": clone_jsonable(item.get("engine_provenance") or {}),
        "aiVideoPolicy": clone_jsonable(item.get("ai_video_policy") or {}),
        "motionVerb": str(item.get("motion_verb") or ""),
        "spokenTriggers": spoken_triggers,
        "motionEvents": motion_events,
        "arrowEvents": arrow_events,
        "whiteboardEvents": whiteboard_events,
        "mechanismLayerEvents": mechanism_events,
        "motionEventIds": [event_id(event) for event in [*motion_events, *arrow_events, *whiteboard_events, *mechanism_events] if event_id(event)],
        "stateBefore": str(item.get("state_before") or ""),
        "stateMid": str(item.get("state_mid") or ""),
        "stateAfter": str(item.get("state_after") or ""),
        "primaryVariable": str(item.get("primary_variable") or ""),
        "viewerShouldTrackVariable": str(item.get("viewer_should_track_variable") or ""),
        "semanticMotionRequired": item.get("semantic_motion_required", True),
        "sampleFrames": sample_frames_from_contract(item, duration_sec, fps),
    }


def plan_segments(root: Path, project: dict, segments: list[dict], total_duration: float, fps: int) -> list[dict]:
    explicit_total = 0.0
    weighted: list[tuple[int, float]] = []
    planned: list[dict] = []
    for index, item in enumerate(segments):
        seg_id = str(item.get("id") or f"scene-{index + 1:03d}")
        narration = segment_narration_text(item, project)
        duration = item.get("duration_sec")
        if duration:
            explicit_total += float(duration)
        else:
            weighted.append((index, float(item.get("duration_weight") or text_weight(narration))))
        duration_sec = float(duration) if duration else 0.0
        planned.append(
            {
                "id": seg_id,
                "type": str(item.get("type") or "scene"),
                "title": str(item.get("title") or item.get("heading") or seg_id),
                "subtitle": str(item.get("subtitle") or item.get("caption") or ""),
                "narration": narration,
                "visualJob": str(item.get("visual_job") or item.get("shot_role") or "explain"),
                "storyTurn": str(item.get("story_turn") or ""),
                "primaryRepresentation": str(item.get("primary_representation") or ""),
                "asset": public_asset_ref(root, str(item.get("asset") or item.get("image") or item.get("visual_asset") or "")),
                "sidecarAsset": public_asset_ref(root, str(item.get("sidecar_asset") or "")),
                "evidenceAsset": public_asset_ref(root, str(item.get("evidence_asset") or item.get("screenshot_asset") or "")),
                "durationSec": duration_sec,
                "startFrame": 0,
                "durationFrames": 1,
                **copy_motion_contract(item, narration, duration_sec or max(float(item.get("duration_weight") or 1), 1.0), fps),
            }
        )

    remaining = max(total_duration - explicit_total, 0.0)
    total_weight = sum(weight for _, weight in weighted) or 1.0
    for index, weight in weighted:
        planned[index]["durationSec"] = max(remaining * (weight / total_weight), 0.8)
        planned[index].update(copy_motion_contract(segments[index], planned[index]["narration"], planned[index]["durationSec"], fps))

    cursor = 0
    for item in planned:
        frames = max(int(round(item["durationSec"] * fps)), 1)
        item["startFrame"] = cursor
        item["durationFrames"] = frames
        for sample in item.get("sampleFrames") or []:
            if isinstance(sample, dict):
                local_frame = int(sample.get("frame") or round(float(sample.get("time_sec") or 0.0) * fps))
                sample["frame"] = cursor + local_frame
                sample["localFrame"] = local_frame
        cursor += frames
    return planned


def copy_master_audio(root: Path, audio: Path) -> str:
    public_audio = root / "remotion" / "public" / "audio"
    public_audio.mkdir(parents=True, exist_ok=True)
    target = public_audio / audio.name
    if audio.resolve() != target.resolve():
        shutil.copy2(audio, target)
    return f"audio/{target.name}"


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project, segments = load_project(root)
    if not segments:
        raise SystemExit("segments.json is empty; compile content into Remotion segments first")
    master_audio = find_existing_master_audio(root)
    if not master_audio:
        raise FileNotFoundError("Missing master audio: audio/master.wav or audio/master.mp3")
    duration = audio_duration_sec(master_audio)
    if not duration:
        raise RuntimeError(f"Could not read master audio duration: {master_audio}")

    render_pipeline = project.get("render_pipeline", {}) or {}
    fps = int(render_pipeline.get("fps") or args.fps)
    composition_id = str(render_pipeline.get("composition_id") or "VideoMaker")
    output_name = str(project.get("output_name") or (root.name + ".mp4"))
    props = {
        "topic": str(project.get("topic") or root.name),
        "fps": fps,
        "width": int(render_pipeline.get("width") or args.width),
        "height": int(render_pipeline.get("height") or args.height),
        "compositionId": composition_id,
        "outputName": output_name,
        "audio": {"src": copy_master_audio(root, master_audio), "durationSec": duration},
        "segments": plan_segments(root, project, segments, duration, fps),
    }
    total_frames = sum(item["durationFrames"] for item in props["segments"])
    props["durationInFrames"] = max(total_frames, int(math.ceil(duration * fps)), 1)
    props["syncContract"] = [
        {
            "id": item["id"],
            "visualOwnershipMode": item.get("visualOwnershipMode", ""),
            "visualTechnologyChoice": item.get("visualTechnologyChoice", {}),
            "engineProvenance": item.get("engineProvenance", {}),
            "asset": item.get("asset", ""),
            "sidecarAsset": item.get("sidecarAsset", ""),
            "evidenceAsset": item.get("evidenceAsset", ""),
            "visualSourceContract": item.get("visualSourceContract", {}),
            "spokenTriggers": item.get("spokenTriggers", []),
            "motionEvents": item.get("motionEvents", []),
            "stateBefore": item.get("stateBefore", ""),
            "stateMid": item.get("stateMid", ""),
            "stateAfter": item.get("stateAfter", ""),
            "primaryVariable": item.get("primaryVariable", ""),
            "viewerShouldTrackVariable": item.get("viewerShouldTrackVariable", ""),
            "sampleFrames": item.get("sampleFrames", []),
        }
        for item in props["segments"]
    ]

    remotion_dir = root / "remotion"
    remotion_dir.mkdir(parents=True, exist_ok=True)
    (remotion_dir / "input-props.json").write_text(
        json.dumps(props, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[remotion] props -> {remotion_dir / 'input-props.json'}")


if __name__ == "__main__":
    main()
