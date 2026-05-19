from __future__ import annotations

import argparse
import json
from pathlib import Path

TEMPLATE_ROOT = Path(__file__).resolve().parents[1] / "templates"


def read_template(relative_path: str) -> str:
    return (TEMPLATE_ROOT / relative_path).read_text(encoding="utf-8")


from project_defaults import (
    apply_project_defaults,
    build_audience_contract_data,
    build_cover_prompt,
    build_acceptance_report_data,
    build_depth_contract_data,
    build_detail_weave_data,
    build_evidence_map_data,
    build_meaning_contract_data,
    build_narration_polish_data,
    build_opening_contract_data,
    build_outline_plan_data,
    build_problem_contract_data,
    build_script_draft_data,
    build_shot_intents_data,
    build_screenshot_plan_data,
    build_style_contract_data,
    build_visual_qa_report_data,
    build_visual_asset_plan_data,
    default_shot_role_for_index,
    normalize_cli_text,
)


LOCAL_QWEN_BASE_INSTRUCT = (
    "请用同一个年轻中文女声自然讲解科普内容，像一次性真人录完。整体气质沉稳、大方、清晰、友好，带一点自然可爱的亲和感。"
    "全程保持同一个人设、同一种情绪基线和同一套说话习惯。"
    "语速保持中速偏快且稳定，不忽快忽慢，不忽然兴奋，也不要突然压低情绪。"
    "开头必须直接用标准自然中文进入正文，不要出现乱码、拟声、外语、无意义音节或非中文热场。"
    "句间停顿自然，呼吸轻、短、克制，重点词只做轻微强调，英文产品名和缩写按中文语境自然带过，不要逐字母乱读。"
    "如果听起来像播音员、客服、广告配音或 AI 读稿，本次样音不合格；应先重写文本分句、停顿和 instruct，再重新生成。"
    "不要夸张，不要急躁，不要播音腔，不要客服腔。"
    "不要幼态，不要撒娇，不要夹子音。像二十五岁左右、表达很稳的女生，在冷静而友好地讲解工具、工作流和 AI 概念。"
)

LEGACY_MUST_ANSWER = [
    "这是什么",
    "为什么现在值得讲",
    "最容易混淆的点是什么",
    "最后应该怎么判断或行动",
]

PREPARE_PUBLISH_JOB = read_template("scripts/prepare_publish_job.py")


RECORD_VOICE_PROFILE = read_template("scripts/record_voice_profile.py")


GENERATE_TTS_LOCAL_QWEN = read_template("scripts/generate_tts_local_qwen.py")


RENDER_ALL = read_template("scripts/render_all.ps1")


PREPARE_REMOTION_PROPS = read_template("scripts/prepare_remotion_props.py")


RENDER_REMOTION = read_template("scripts/render_remotion.ps1")


REMOTION_PACKAGE_JSON = """{
  "scripts": {
    "studio": "remotion studio src/index.ts",
    "render": "remotion render src/index.ts VideoMaker ../video-maker-output.mp4"
  },
  "dependencies": {
    "@remotion/cli": "4.0.457",
    "@remotion/media": "4.0.457",
    "react": "19.2.5",
    "react-dom": "19.2.5",
    "remotion": "4.0.457"
  },
  "devDependencies": {
    "@types/react": "19.2.14",
    "typescript": "6.0.3"
  }
}
"""


REMOTION_TSCONFIG = """{
  "compilerOptions": {
    "jsx": "react-jsx",
    "strict": true,
    "noEmit": true,
    "module": "ESNext",
    "target": "ES2021",
    "moduleResolution": "Bundler",
    "esModuleInterop": true,
    "skipLibCheck": true
  }
}
"""


REMOTION_INDEX_TS = """import {registerRoot} from 'remotion';
import {Root} from './Root';

registerRoot(Root);
"""


REMOTION_ROOT_TSX = """import React from 'react';
import {Composition} from 'remotion';
import {VideoMaker} from './Video';
import type {VideoMakerProps} from './types';

const defaultProps: VideoMakerProps = {
  topic: 'Video Maker',
  fps: 30,
  width: 1920,
  height: 1080,
  compositionId: 'VideoMaker',
  outputName: 'video-maker-output.mp4',
  durationInFrames: 1,
  audio: undefined,
  segments: [],
};

export const Root: React.FC = () => {
  return (
    <Composition
      id="VideoMaker"
      component={VideoMaker}
      durationInFrames={defaultProps.durationInFrames}
      fps={defaultProps.fps}
      width={defaultProps.width}
      height={defaultProps.height}
      defaultProps={defaultProps}
      calculateMetadata={({props}) => ({
        durationInFrames: Math.max(1, props.durationInFrames),
        fps: props.fps,
        width: props.width,
        height: props.height,
      })}
    />
  );
};
"""


REMOTION_TYPES_TS = """export type Segment = {
  id: string;
  type: string;
  title: string;
  subtitle?: string;
  narration?: string;
  visualJob?: string;
  storyTurn?: string;
  primaryRepresentation?: string;
  visualOwnershipMode?: string;
  visualTechnologyChoice?: Record<string, unknown>;
  whyThisTool?: string;
  whatImagegenOwns?: unknown;
  whatMotionEngineOwns?: unknown;
  layerManifest?: unknown[];
  visualSourceContract?: Record<string, unknown>;
  asset?: string;
  sidecarAsset?: string;
  evidenceAsset?: string;
  benchmarkFamily?: string;
  cognitiveMode?: string;
  cognitiveOperation?: string;
  motionVerb?: string;
  spokenTriggers?: Record<string, unknown>[];
  motionEvents?: Record<string, unknown>[];
  arrowEvents?: Record<string, unknown>[];
  whiteboardEvents?: Record<string, unknown>[];
  mechanismLayerEvents?: Record<string, unknown>[];
  stateBefore?: string;
  stateMid?: string;
  stateAfter?: string;
  primaryVariable?: string;
  viewerShouldTrackVariable?: string;
  semanticMotionRequired?: boolean;
  sampleFrames?: Record<string, unknown>[];
  durationSec: number;
  startFrame: number;
  durationFrames: number;
};

export type VideoMakerProps = {
  topic: string;
  fps: number;
  width: number;
  height: number;
  compositionId: string;
  outputName: string;
  durationInFrames: number;
  audio?: {
    src: string;
    durationSec: number;
  };
  segments: Segment[];
  syncContract?: Record<string, unknown>[];
};
"""


CHECK_VOICE_ENV = read_template("scripts/check_voice_env.ps1")


PROJECT_RUNTIME_COMMON = read_template("scripts/video_pipeline_common.py")


GENERATE_TTS_PUBLISH = read_template("scripts/generate_tts_publish.py")


GENERATE_TTS_EDGE = read_template("scripts/generate_tts_edge.py")


QUICK_CHECK = read_template("scripts/quick_check.py")


GENERATE_QWEN_AB_AUDITION = read_template("scripts/generate_qwen_ab_audition.py")


PUBLISH_NOTES_MARKER = (
    "- 内容研究默认走 outline -> depth -> detail -> narration polish 四段串行\n"
    "- 主 agent 是 coordinator，只负责统筹、简单命令、合并和最终决策；内容、视觉、音频、装配和验收都交给 subagent\n"
    "- 内容默认走 content-strategist -> script-writer -> narration-polisher；成稿后再润色，去掉 AI 人机味和翻译腔，不改主线判断\n"
    "- scene 编译默认走 style contract -> shot intent -> visual ownership -> Remotion final assembly；不复用固定 Remotion 场景模板\n"
    "- visual-architect 在 visual_asset_plan 内记录本期视觉策略、可选灵感来源和 key_visual：不得复制固定画风、配色、构图或转场\n"
    "- 风格由本期内容、证据和受众生成，不锁固定品牌、固定配色、固定材质或固定布局；视频 composition、字幕、音频、时间轴和渲染默认交给 Remotion\n"
    "- visual-architect 必须先为每个 scene 声明 visual_ownership_mode，再决定 imagegen、Manim/Blender/Three.js/Motion Canvas/scientific Python 或真实证据各自负责什么\n"
    "- imagegen 可以负责高质量终图，也可以只作为 asset source 提供 cutout、纹理、背景、局部部件和风格 keyframe\n"
    "- 正文解释场景必须有可追溯主体视觉来源：imagegen asset source/终图、sidecar render、真实截图/视频帧或其他可复现视觉资产；封面-only imagegen 不算通过\n"
    "- 机制/冲突/证明场景必须根据本期概念选择能体现变量、因果、证据或边界变化的 motion strategy；只对 imagegen 图做 pan/zoom/push/fade 不算动画\n"
    "- 动画或同步解释 shot 必须留下语义采样证据，可用 state triplet、setup/reveal/result、wide/detail/proof、camera path samples、sidecar frame manifest 或 data-frame manifest；frame samples 必须能关字幕看懂认知变化\n"
    "- visual-qa-fixer 必须读取实际 Remotion frame samples 和封面图，发现错字、缺字、乱码、重叠、白边、坏裁切或过期封面就直接修 Remotion 代码/图片并重渲染\n"
    "- production-engineer 合并配音和装配职责：默认走本地 Qwen 12Hz 整段单次合成，负责 Remotion props、渲染和导出\n"
    "- 中文语速由本期内容、声线和 A/B 听感决定；时长不匹配但内容和 QA 通过时不阻塞发布\n"
    "- acceptance-reviewer 必须看多张实际截图、读 Remotion 代码和内容合同，并完整听完 master 音频；不自然、不真实、不像人会这么讲/这么展示都要打回\n"
    "- 封面默认在本地 QA 通过且标题锁定后由 visual-architect 用 imagegen 生成，再由 visual-qa-fixer 看图修正；输出到 publish/cover.png，并在上传 B 站时一并上传且截图确认已回填\n"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument(
        "--voice-provider",
        default="local-qwen",
        choices=["local-qwen", "preview-edge-tts", "edge-preview", "edge-tts"],
    )
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def remove_if_exists(path: Path) -> None:
    if path.exists():
        path.unlink()


def patch_publish_notes(path: Path) -> None:
    if not path.exists():
        return
    content = path.read_text(encoding="utf-8-sig")
    if PUBLISH_NOTES_MARKER.strip() in content:
        return
    content = content.rstrip() + "\n" + PUBLISH_NOTES_MARKER
    path.write_text(content, encoding="utf-8")


def sync_publish_assets(root: Path, topic: str) -> None:
    publish_dir = root / "publish"
    publish_dir.mkdir(parents=True, exist_ok=True)
    cover_prompt = publish_dir / "cover_prompt.md"
    if not cover_prompt.exists():
        write_text(cover_prompt, build_cover_prompt(topic))


def patch_remotion_tsconfig(path: Path) -> None:
    if not path.exists():
        return
    try:
        config = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        return
    compiler_options = config.get("compilerOptions")
    if not isinstance(compiler_options, dict):
        return
    if str(compiler_options.get("moduleResolution", "")).lower() != "node":
        return
    compiler_options["moduleResolution"] = "Bundler"
    path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sync_remotion_foundation(root: Path) -> None:
    remotion_dir = root / "remotion"
    src_dir = remotion_dir / "src"
    public_assets = remotion_dir / "public" / "assets"
    public_audio = remotion_dir / "public" / "audio"
    frame_dir = root / "remotion_frames"
    for path in [src_dir, public_assets, public_audio, frame_dir]:
        path.mkdir(parents=True, exist_ok=True)

    files = {
        remotion_dir / "package.json": REMOTION_PACKAGE_JSON,
        remotion_dir / "tsconfig.json": REMOTION_TSCONFIG,
        src_dir / "index.ts": REMOTION_INDEX_TS,
        src_dir / "Root.tsx": REMOTION_ROOT_TSX,
        src_dir / "types.ts": REMOTION_TYPES_TS,
    }
    for path, content in files.items():
        if not path.exists():
            write_text(path, content)
    patch_remotion_tsconfig(remotion_dir / "tsconfig.json")
    remove_known_remotion_scaffold(src_dir)


def remove_known_remotion_scaffold(src_dir: Path) -> None:
    video_path = src_dir / "Video.tsx"
    styles_path = src_dir / "styles.css"
    if video_path.exists():
        source = video_path.read_text(encoding="utf-8-sig")
        old_markers = [
            "const clampText =",
            "SemanticMotionScene",
            "assetPlaceholder",
            "variableTrack",
            "semanticStage",
        ]
        if all(marker in source for marker in old_markers[:2]) and any(marker in source for marker in old_markers[2:]):
            video_path.unlink()
    if styles_path.exists():
        source = styles_path.read_text(encoding="utf-8-sig")
        old_markers = [".semanticPlate", ".variableTrack", ".assetPlaceholder", ".stateTriplet"]
        if any(marker in source for marker in old_markers):
            styles_path.unlink()


def default_scene_prompt_basis(beat_id: str) -> dict:
    return {
        "style_contract": "content/style_contract.json",
        "shot_intent": f"content/shot_intents.json#{beat_id}",
        "content_contracts": [
            "content/problem_contract.json",
            "content/audience_contract.json",
            "content/opening_contract.json",
            f"content/meaning_contract.json#{beat_id}",
            f"content/outline_plan.json#{beat_id}",
            f"content/depth_contract.json#{beat_id}",
            f"content/detail_weave.json#{beat_id}",
            f"content/evidence_map.json#{beat_id}",
            f"content/narration_polish.json#{beat_id}",
        ],
    }


def patch_segments_json(root: Path) -> None:
    path = root / "content" / "segments.json"
    if not path.exists():
        return
    segments = json.loads(path.read_text(encoding="utf-8-sig"))
    changed = False
    total = len(segments)
    for index, item in enumerate(segments, start=1):
        beat_id = str(item.get("id") or f"scene-{index:03d}")
        if item.get("id") != beat_id:
            item["id"] = beat_id
            changed = True
        shot_role = str(item.get("shot_role") or "").strip()
        if not shot_role:
            item["shot_role"] = default_shot_role_for_index(index, total)
            changed = True
        shot_intent_ref = f"content/shot_intents.json#{beat_id}"
        if item.get("shot_intent_ref") != shot_intent_ref:
            item["shot_intent_ref"] = shot_intent_ref
            changed = True
        basis = item.get("scene_prompt_basis")
        if not isinstance(basis, dict):
            item["scene_prompt_basis"] = default_scene_prompt_basis(beat_id)
            changed = True
        else:
            if basis.get("style_contract") != "content/style_contract.json":
                basis["style_contract"] = "content/style_contract.json"
                changed = True
            if basis.get("shot_intent") != shot_intent_ref:
                basis["shot_intent"] = shot_intent_ref
                changed = True
            content_contracts = basis.get("content_contracts")
            if not isinstance(content_contracts, list) or len(content_contracts) < 4:
                basis["content_contracts"] = default_scene_prompt_basis(beat_id)["content_contracts"]
                changed = True
    if changed:
        path.write_text(json.dumps(segments, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def make_depth_beat(outline_beat: dict) -> dict:
    beat_id = str(outline_beat.get("beat_id") or "scene-001")
    provisional_claim = str(outline_beat.get("provisional_claim") or "待由 content-strategist 提供")
    return {
        "beat_id": beat_id,
        "provisional_claim": provisional_claim,
        "resolved_claim": "待由 content-strategist 锁定",
        "claim_job": "define",
        "beat_progression": "待定义：这一拍相对前后内容推进了什么。",
        "meaning_gain": "待定义：这一拍让观众多会什么。",
        "scale_jump": "待定义：这一拍是否完成尺度跃迁。",
        "context_role": str(outline_beat.get("context_role") or "待定义：这一拍与前后内容的关系。"),
        "support_type": "to-be-selected",
        "confidence_level": "to-be-rated",
        "proof_anchor": "待定义：这一拍的证据载体。",
        "counterexample_or_boundary": "待定义：反例、边界或限制。",
        "misconception_to_break": str(outline_beat.get("confusion_target") or "待定义"),
        "overclaim_boundary": "待定义：这一拍不能说过头的地方。",
        "required_support": [],
        "detail_budget": "standard",
        "status": "ready_for_detail",
    }


def make_detail_beat(depth_beat: dict) -> dict:
    beat_id = str(depth_beat.get("beat_id") or "scene-001")
    return {
        "beat_id": beat_id,
        "resolved_claim_ref": f"{beat_id}.claim",
        "required_support_refs": [],
        "detail_budget": {
            "default_max": 2,
            "expanded_max": 3,
            "expansion_reason": "depth-red-flag|none",
        },
        "details": [],
        "deferred_details": [],
        "risk_flags": [],
    }


def make_script_draft_beat(depth_beat: dict) -> dict:
    beat_id = str(depth_beat.get("beat_id") or "scene-001")
    return {
        "beat_id": beat_id,
        "source_claim_refs": [f"content/evidence_map.json#{beat_id}"],
        "draft_narration": "待由 script-writer 基于内容合同写出第一版完整口播稿。",
        "visual_cues_for_this_text": [],
        "terms_to_define_before_use": [],
        "risk_notes": [],
    }


def make_narration_polish_beat(script_beat: dict) -> dict:
    beat_id = str(script_beat.get("beat_id") or "scene-001")
    return {
        "beat_id": beat_id,
        "source_draft_ref": f"content/script_draft.json#{beat_id}",
        "spoken_goal": "待由 narration-polisher 在成稿后润色成自然、可口播、普通 B 站用户易懂的中文。",
        "polished_narration": "待由 narration-polisher 基于 script_draft 改写；不新增事实，不改主张。",
        "tts_text": "",
        "spoken_units": [],
        "plain_language_changes": [],
        "humanity_adjustments": ["减少翻译腔", "避免空泛口号", "避免过度书面语", "去掉明显 AI 人机味"],
        "gpt_tone_audit": {
            "status": "pending",
            "hits": [],
            "metrics": {
                "template_hits_per_1000_chars": 0,
                "written_register_hits_per_1000_chars": 0,
                "max_sentence_cjk": 0,
                "long_sentence_count": 0,
                "empty_transition_count": 0,
            },
            "rewrite_required": False,
            "rewrite_done": False,
        },
        "voice_contract_fit": {"status": "pending", "violations": []},
        "spoken_timing_notes": {"pause_points": [], "emphasis_words": [], "tts_risk_words": []},
        "dialogue_mode": {"enabled": False, "questioner_line": "", "explainer_line": "", "turn_job": ""},
        "locked_terms": [],
        "needs_content_revisit": False,
    }


def sync_content_artifacts(root: Path) -> None:
    project = json.loads((root / "content" / "project.json").read_text(encoding="utf-8-sig"))
    topic = str(project.get("topic") or root.name)

    problem_path = root / "content" / "problem_contract.json"
    if not problem_path.exists():
        problem_path.write_text(
            json.dumps(build_problem_contract_data(topic), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    audience_path = root / "content" / "audience_contract.json"
    if not audience_path.exists():
        audience_path.write_text(
            json.dumps(build_audience_contract_data(topic), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    opening_path = root / "content" / "opening_contract.json"
    if not opening_path.exists():
        opening_path.write_text(
            json.dumps(build_opening_contract_data(topic), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    outline_path = root / "content" / "outline_plan.json"
    outline_changed = not outline_path.exists()
    outline = build_outline_plan_data(topic) if outline_changed else json.loads(outline_path.read_text(encoding="utf-8-sig"))
    outline.setdefault("version", "v3")
    outline.setdefault("topic", topic)
    outline.setdefault("outline_status", "needs_outline")
    if str(outline.get("next_owner") or "") in {"", "outline-researcher", "depth-builder", "detail-filler"}:
        outline["next_owner"] = "content-strategist"
        outline_changed = True
    for key, value in {
        "based_on_problem_contract": "content/problem_contract.json",
        "based_on_audience_contract": "content/audience_contract.json",
        "based_on_opening_contract": "content/opening_contract.json",
        "audience_baseline": "待定义：普通 B 站用户理解这期需要的起点。",
        "term_budget": {"max_new_terms_per_minute": 2, "must_define_before_use": True},
        "opening_contract": "content/opening_contract.json",
    }.items():
        if key not in outline:
            outline[key] = value
            outline_changed = True
    if "episode_scope" not in outline:
        outline["episode_scope"] = outline.pop("higher_order_takeaway", "待定义：这期需要覆盖到什么范围、边界或重点。")
        outline_changed = True
    else:
        outline.pop("higher_order_takeaway", None)
    outline.setdefault("story_shape", "to-be-decided")
    outline.setdefault("pacing_strategy", "to-be-decided")
    coverage_contract = outline.setdefault("coverage_contract", {})
    if not isinstance(coverage_contract, dict):
        coverage_contract = {"summary": str(coverage_contract)}
        outline["coverage_contract"] = coverage_contract
        outline_changed = True
    if "must_answer" not in coverage_contract or coverage_contract.get("must_answer") == LEGACY_MUST_ANSWER:
        coverage_contract["must_answer"] = []
        outline_changed = True
    if coverage_contract.get("question_policy") != "content-decides":
        coverage_contract["question_policy"] = "content-decides"
        outline_changed = True
    coverage_contract.setdefault("what_not_to_overclaim", [])
    outline.setdefault("open_questions", [])
    beats = outline.setdefault("beats", [])
    if not beats:
        outline["beats"] = build_outline_plan_data(topic)["beats"]
        beats = outline["beats"]
        outline_changed = True
    for index, beat in enumerate(beats, start=1):
        beat.setdefault("beat_id", f"scene-{index:03d}")
        beat.setdefault("order", index)
        if "provisional_claim" not in beat:
            beat["provisional_claim"] = beat.pop("key_claim", "待由 content-strategist 提供")
            outline_changed = True
        beat.setdefault("purpose", "placeholder")
        beat.setdefault("viewer_question", "待补充")
        if "context_role" not in beat:
            beat["context_role"] = beat.pop("why_now_role", "to-be-defined")
            outline_changed = True
        else:
            beat.pop("why_now_role", None)
        beat.setdefault("confusion_target", "to-be-defined")
        beat.setdefault("visual_focus", "待生成")
        beat.setdefault("bridge_out", "待生成")
        beat.setdefault("depth_need", "standard")
    if outline_changed:
        outline_path.write_text(json.dumps(outline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    meaning_path = root / "content" / "meaning_contract.json"
    meaning_changed = not meaning_path.exists()
    meaning = (
        build_meaning_contract_data(topic)
        if meaning_changed
        else json.loads(meaning_path.read_text(encoding="utf-8-sig"))
    )
    meaning.setdefault("version", "v1")
    meaning.setdefault("topic", topic)
    meaning.setdefault("status", "needs_meaning_contract")
    if str(meaning.get("next_owner") or "") in {"", "outline-researcher", "depth-builder", "detail-filler"}:
        meaning["next_owner"] = "content-strategist"
        meaning_changed = True
    meaning.setdefault("viewer_before", "待定义：观众看这期之前通常卡在哪里。")
    meaning.setdefault("viewer_after", "待定义：观众看完后会多一种什么判断方式或行动能力。")
    meaning.setdefault("core_judgment", "待定义：这期最终要交给观众的核心判断。")
    meaning.setdefault("why_watch_now", "待定义：为什么这个主题现在值得看。")
    meaning.setdefault("must_not_be", ["知识点堆叠", "只解释名词", "为了显得完整而扩写无关内容"])
    meaning_beats = meaning.setdefault("beats", [])
    if not isinstance(meaning_beats, list) or len(meaning_beats) != len(outline["beats"]):
        meaning["beats"] = []
        meaning_beats = meaning["beats"]
        for index, outline_beat in enumerate(outline["beats"], start=1):
            beat_id = str(outline_beat.get("beat_id") or f"scene-{index:03d}")
            meaning_beats.append(
                {
                    "beat_id": beat_id,
                    "viewer_gain": "待定义：这一拍让观众多会什么。",
                    "existence_reason": "待定义：为什么这一拍必须存在。",
                    "not_just_information": "待定义：它不是单纯知识点的原因。",
                }
            )
        meaning_changed = True
    for index, (outline_beat, meaning_beat) in enumerate(zip(outline["beats"], meaning_beats, strict=False), start=1):
        beat_id = str(outline_beat.get("beat_id") or f"scene-{index:03d}")
        meaning_beat.setdefault("beat_id", beat_id)
        meaning_beat.setdefault("viewer_gain", "待定义：这一拍让观众多会什么。")
        meaning_beat.setdefault("existence_reason", "待定义：为什么这一拍必须存在。")
        meaning_beat.setdefault("not_just_information", "待定义：它不是单纯知识点的原因。")
    if meaning_changed:
        meaning_path.write_text(json.dumps(meaning, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    depth_path = root / "content" / "depth_contract.json"
    depth_changed = not depth_path.exists()
    depth = build_depth_contract_data(topic) if depth_changed else json.loads(depth_path.read_text(encoding="utf-8-sig"))
    depth.setdefault("version", "v1")
    depth.setdefault("topic", topic)
    depth.setdefault("status", "needs_depth")
    if str(depth.get("next_owner") or "") in {"", "outline-researcher", "depth-builder", "detail-filler"}:
        depth["next_owner"] = "content-strategist"
        depth_changed = True
    depth.setdefault("based_on_outline", "content/outline_plan.json")
    if "based_on_problem_contract" not in depth:
        depth["based_on_problem_contract"] = "content/problem_contract.json"
        depth_changed = True
    episode_depth_goal = depth.setdefault("episode_depth_goal", {})
    if not isinstance(episode_depth_goal, dict):
        episode_depth_goal = {"summary": str(episode_depth_goal)}
        depth["episode_depth_goal"] = episode_depth_goal
        depth_changed = True
    if "context_note" not in episode_depth_goal:
        episode_depth_goal["context_note"] = episode_depth_goal.pop("why_now", "待定义：这期与上下文、背景或使用场景的关系。")
        depth_changed = True
    else:
        episode_depth_goal.pop("why_now", None)
    episode_depth_goal.setdefault("confusion_knot", "待定义：这期最容易长期讲混的核心结在哪里。")
    if "resolution_note" not in episode_depth_goal:
        episode_depth_goal["resolution_note"] = episode_depth_goal.pop("judgment_rule", "待定义：这期最终要收束到什么理解或结论。")
        depth_changed = True
    else:
        episode_depth_goal.pop("judgment_rule", None)
    routing = depth.setdefault("routing", {})
    routing.setdefault("needs_outline_rework", [])
    routing.setdefault("ready_for_detail", [])
    depth_beats = depth.setdefault("beats", [])
    if not depth_beats or len(depth_beats) != len(outline["beats"]):
        depth["beats"] = [make_depth_beat(beat) for beat in outline["beats"]]
        depth_beats = depth["beats"]
        routing["ready_for_detail"] = [beat["beat_id"] for beat in depth_beats]
        depth_changed = True
    for outline_beat, depth_beat in zip(outline["beats"], depth_beats, strict=False):
        depth_beat.setdefault("beat_id", str(outline_beat.get("beat_id") or "scene-001"))
        depth_beat.setdefault("provisional_claim", str(outline_beat.get("provisional_claim") or "待由 content-strategist 提供"))
        if str(depth_beat.get("resolved_claim") or "") in {"", "待由 depth-builder 锁定"}:
            depth_beat["resolved_claim"] = "待由 content-strategist 锁定"
            depth_changed = True
        depth_beat.setdefault("claim_job", "define")
        if "beat_progression" not in depth_beat:
            depth_beat["beat_progression"] = depth_beat.pop("judgment_shift", "待定义：这一拍相对前后内容推进了什么。")
            depth_changed = True
        else:
            depth_beat.pop("judgment_shift", None)
        if "context_role" not in depth_beat:
            depth_beat["context_role"] = depth_beat.pop(
                "why_now_role",
                str(outline_beat.get("context_role") or "待定义：这一拍与前后内容的关系。"),
            )
            depth_changed = True
        else:
            depth_beat.pop("why_now_role", None)
        depth_beat.setdefault("misconception_to_break", str(outline_beat.get("confusion_target") or "待定义"))
        for key, value in {
            "meaning_gain": "待定义：这一拍让观众多会什么。",
            "scale_jump": "待定义：这一拍是否完成尺度跃迁。",
            "support_type": "to-be-selected",
            "confidence_level": "to-be-rated",
            "proof_anchor": "待定义：这一拍的证据载体。",
            "counterexample_or_boundary": "待定义：反例、边界或限制。",
        }.items():
            if key not in depth_beat:
                depth_beat[key] = value
                depth_changed = True
        depth_beat.setdefault("overclaim_boundary", "待定义：这一拍不能说过头的地方。")
        depth_beat.setdefault("required_support", [])
        depth_beat.setdefault("detail_budget", "standard")
        depth_beat.setdefault("status", "ready_for_detail")
    if depth_changed:
        depth_path.write_text(json.dumps(depth, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    detail_path = root / "content" / "detail_weave.json"
    detail_changed = not detail_path.exists()
    detail = build_detail_weave_data() if detail_changed else json.loads(detail_path.read_text(encoding="utf-8-sig"))
    detail.setdefault("version", "v1")
    detail.setdefault("detail_status", "needs_detail")
    if str(detail.get("next_owner") or "") in {"", "detail-filler", "narration-polisher"}:
        detail["next_owner"] = "script-writer"
        detail_changed = True
    source_contracts = detail.setdefault("source_contracts", {})
    if "problem_contract" not in source_contracts:
        source_contracts["problem_contract"] = "content/problem_contract.json"
        detail_changed = True
    source_contracts.setdefault("outline_plan", "content/outline_plan.json")
    source_contracts.setdefault("depth_contract", "content/depth_contract.json")
    if "evidence_map" not in source_contracts:
        source_contracts["evidence_map"] = "content/evidence_map.json"
        detail_changed = True
    locks = detail.setdefault("locks", {})
    locks.setdefault("coverage_shape_locked", True)
    locks.setdefault("beat_order_locked", True)
    locks.setdefault("claims_locked", True)
    detail_beats = detail.setdefault("beats", [])
    if not detail_beats or len(detail_beats) != len(depth["beats"]):
        detail["beats"] = [make_detail_beat(beat) for beat in depth["beats"]]
        detail_beats = detail["beats"]
        detail_changed = True
    for depth_beat, detail_beat in zip(depth["beats"], detail_beats, strict=False):
        beat_id = str(depth_beat.get("beat_id") or "scene-001")
        detail_beat.setdefault("beat_id", beat_id)
        detail_beat.setdefault("resolved_claim_ref", f"{beat_id}.claim")
        detail_beat.setdefault("required_support_refs", [])
        detail_budget = detail_beat.setdefault("detail_budget", {})
        detail_budget.setdefault("default_max", 2)
        detail_budget.setdefault("expanded_max", 3)
        detail_budget.setdefault("expansion_reason", "depth-red-flag|none")
        detail_beat.setdefault("details", [])
        detail_beat.setdefault("deferred_details", [])
        detail_beat.setdefault("risk_flags", [])
    detail.setdefault("sources", [])
    detail.setdefault("deferred_details", [])
    if detail_changed:
        detail_path.write_text(json.dumps(detail, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    evidence_path = root / "content" / "evidence_map.json"
    evidence_changed = not evidence_path.exists()
    evidence_map = (
        build_evidence_map_data(topic)
        if evidence_changed
        else json.loads(evidence_path.read_text(encoding="utf-8-sig"))
    )
    evidence_map.setdefault("version", "v1")
    evidence_map.setdefault("topic", topic)
    evidence_map.setdefault("status", "needs_evidence_map")
    if str(evidence_map.get("next_owner") or "") in {"", "depth-builder", "detail-filler"}:
        evidence_map["next_owner"] = "script-writer"
        evidence_changed = True
    for key, value in {
        "claims": [],
        "source_refs": [],
        "known_unknowns": [],
        "disagreement_notes": [],
        "deferred_but_important_questions": [],
    }.items():
        if key not in evidence_map:
            evidence_map[key] = value
            evidence_changed = True
    if evidence_changed:
        evidence_path.write_text(json.dumps(evidence_map, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    script_draft_path = root / "content" / "script_draft.json"
    script_changed = not script_draft_path.exists()
    script_draft = (
        build_script_draft_data()
        if script_changed
        else json.loads(script_draft_path.read_text(encoding="utf-8-sig"))
    )
    script_draft.setdefault("version", "v1")
    script_draft.setdefault("status", "needs_script_draft")
    if str(script_draft.get("next_owner") or "") in {"", "detail-filler", "narration-polisher"}:
        script_draft["next_owner"] = "script-writer"
        script_changed = True
    script_sources = script_draft.setdefault("source_contracts", {})
    for key, value in {
        "problem_contract": "content/problem_contract.json",
        "audience_contract": "content/audience_contract.json",
        "opening_contract": "content/opening_contract.json",
        "meaning_contract": "content/meaning_contract.json",
        "outline_plan": "content/outline_plan.json",
        "depth_contract": "content/depth_contract.json",
        "detail_weave": "content/detail_weave.json",
        "evidence_map": "content/evidence_map.json",
    }.items():
        if key not in script_sources:
            script_sources[key] = value
            script_changed = True
    script_beats = script_draft.setdefault("beats", [])
    if not script_beats or len(script_beats) != len(depth["beats"]):
        script_draft["beats"] = [make_script_draft_beat(beat) for beat in depth["beats"]]
        script_beats = script_draft["beats"]
        script_changed = True
    for depth_beat, script_beat in zip(depth["beats"], script_beats, strict=False):
        beat_id = str(depth_beat.get("beat_id") or "scene-001")
        script_beat.setdefault("beat_id", beat_id)
        script_beat.setdefault("source_claim_refs", [f"content/evidence_map.json#{beat_id}"])
        script_beat.setdefault("draft_narration", "待由 script-writer 基于内容合同写出第一版完整口播稿。")
        script_beat.setdefault("visual_cues_for_this_text", [])
        script_beat.setdefault("terms_to_define_before_use", [])
        script_beat.setdefault("risk_notes", [])
    if script_changed:
        script_draft_path.write_text(json.dumps(script_draft, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    narration_path = root / "content" / "narration_polish.json"
    narration_changed = not narration_path.exists()
    narration_polish = (
        build_narration_polish_data()
        if narration_changed
        else json.loads(narration_path.read_text(encoding="utf-8-sig"))
    )
    if str(narration_polish.get("version") or "") != "v2":
        narration_polish["version"] = "v2"
        narration_changed = True
    narration_polish.setdefault("status", "needs_narration_polish")
    narration_polish.setdefault("next_owner", "narration-polisher")
    narration_sources = narration_polish.setdefault("source_contracts", {})
    for key, value in {
        "script_draft": "content/script_draft.json",
        "evidence_map": "content/evidence_map.json",
    }.items():
        if key not in narration_sources:
            narration_sources[key] = value
            narration_changed = True
    narration_constraints = narration_polish.setdefault("constraints", {})
    narration_constraints.setdefault("beat_order_locked", True)
    narration_constraints.setdefault("resolved_claim_locked", True)
    narration_constraints.setdefault("no_new_facts_without_source", True)
    narration_constraints.setdefault("spoken_chinese_required", True)
    narration_constraints.setdefault("plain_bilibili_audience_required", True)
    narration_constraints.setdefault("must_rewrite_detected_gpt_cliches", True)
    if "voice_contract_template" not in narration_polish:
        narration_polish["voice_contract_template"] = {
            "id": "content_derived_voice_contract",
            "style_reference": "to_be_derived_from_this_episode",
            "tone": "由本期主题、受众、证据和标题承诺决定；不得套固定人设或固定参考风格。",
            "sentence_policy": "自然可口播，主语清楚；先讲观众要跟踪的关系，再给术语。",
        }
        narration_changed = True
    if "persona_template" in narration_polish:
        narration_polish.pop("persona_template", None)
        narration_changed = True
    if "optional_dialogue_mode" not in narration_polish:
        narration_polish["optional_dialogue_mode"] = {
            "mode": "optional-two-person-question-driven-explainer",
            "questioner_role": "提出疑惑、误解、追问和观众可能卡住的地方；不负责卖关子。",
            "explainer_role": "建立模型、纠偏、给证据和推进结论；不压住提问者。",
            "turn_policy": "每轮对话必须推进一个认知动作：暴露误解、补变量、看证据、收边界或迁移规则。",
        }
        narration_changed = True
    narration_polish.setdefault(
        "gpt_cliche_patterns",
        ["不是...而是...", "你可能以为...其实...", "这背后的关键是...", "让我们先来看看", "综上所述"],
    )
    narration_beats = narration_polish.setdefault("beats", [])
    if not narration_beats or len(narration_beats) != len(script_draft["beats"]):
        narration_polish["beats"] = [make_narration_polish_beat(beat) for beat in script_draft["beats"]]
        narration_beats = narration_polish["beats"]
        narration_changed = True
    for script_beat, narration_beat in zip(script_draft["beats"], narration_beats, strict=False):
        beat_id = str(script_beat.get("beat_id") or "scene-001")
        narration_beat.setdefault("beat_id", beat_id)
        narration_beat.setdefault("source_draft_ref", f"content/script_draft.json#{beat_id}")
        if "draft_narration" in narration_beat and "polished_narration" not in narration_beat:
            narration_beat["polished_narration"] = narration_beat.pop("draft_narration")
            narration_changed = True
        narration_beat.setdefault("spoken_goal", "待由 narration-polisher 在成稿后润色成自然、可口播、普通 B 站用户易懂的中文。")
        narration_beat.setdefault("polished_narration", "待由 narration-polisher 基于 script_draft 改写；不新增事实，不改主张。")
        narration_beat.setdefault("tts_text", "")
        narration_beat.setdefault("spoken_units", [])
        narration_beat.setdefault("plain_language_changes", [])
        narration_beat.setdefault("humanity_adjustments", ["减少翻译腔", "避免空泛口号", "避免过度书面语", "去掉明显 AI 人机味"])
        narration_beat.setdefault(
            "gpt_tone_audit",
            {
                "status": "pending",
                "hits": [],
                "metrics": {
                    "template_hits_per_1000_chars": 0,
                    "written_register_hits_per_1000_chars": 0,
                    "max_sentence_cjk": 0,
                    "long_sentence_count": 0,
                    "empty_transition_count": 0,
                },
                "rewrite_required": False,
                "rewrite_done": False,
            },
        )
        narration_beat.setdefault("voice_contract_fit", {"status": "pending", "violations": []})
        if "persona_fit" in narration_beat:
            narration_beat.pop("persona_fit", None)
            narration_changed = True
        narration_beat.setdefault("spoken_timing_notes", {"pause_points": [], "emphasis_words": [], "tts_risk_words": []})
        narration_beat.setdefault("dialogue_mode", {"enabled": False, "questioner_line": "", "explainer_line": "", "turn_job": ""})
        narration_beat.setdefault("locked_terms", [])
        narration_beat.setdefault("needs_content_revisit", False)
    narration_polish.setdefault(
        "global_avoid",
        ["营销腔", "为了显得聪明而堆术语", "一句里塞太多转折", "像模型解释模型一样的自我指涉", "AI 人机味"],
    )
    if narration_changed:
        narration_path.write_text(json.dumps(narration_polish, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    style_contract_path = root / "content" / "style_contract.json"
    style_contract_changed = not style_contract_path.exists()
    style_contract = (
        build_style_contract_data()
        if style_contract_changed
        else json.loads(style_contract_path.read_text(encoding="utf-8-sig"))
    )
    default_style_contract = build_style_contract_data()
    for key, value in default_style_contract.items():
        if key not in style_contract:
            style_contract[key] = value
            style_contract_changed = True
    if style_contract_changed:
        style_contract_path.write_text(json.dumps(style_contract, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    shot_intents_path = root / "content" / "shot_intents.json"
    shot_intents_changed = not shot_intents_path.exists()
    shot_intents = (
        build_shot_intents_data(topic)
        if shot_intents_changed
        else json.loads(shot_intents_path.read_text(encoding="utf-8-sig"))
    )
    for key, value in {
        "version": "v1",
        "topic": topic,
        "status": "needs_shot_intents",
        "next_owner": "visual-architect",
        "style_contract_ref": "content/style_contract.json",
    }.items():
        if key not in shot_intents:
            shot_intents[key] = value
            shot_intents_changed = True
    intent_beats = shot_intents.get("beats")
    if not isinstance(intent_beats, list):
        shot_intents["beats"] = []
        intent_beats = shot_intents["beats"]
        shot_intents_changed = True
    if not intent_beats or len(intent_beats) != len(outline["beats"]):
        intent_beats = []
        total = len(outline["beats"])
        for index, outline_beat in enumerate(outline["beats"], start=1):
            beat_id = str(outline_beat.get("beat_id") or f"scene-{index:03d}")
            intent_beats.append(
                {
                    "beat_id": beat_id,
                    "shot_role": str(outline_beat.get("shot_role_hint") or default_shot_role_for_index(index, total)),
                    "narrative_job": str(outline_beat.get("purpose") or "待由 coordinator 路由对应内容 owner 补齐这一拍的叙事职责。"),
                    "visual_goal": str(outline_beat.get("visual_focus") or "待定义这一拍的主视觉焦点。"),
                    "must_show": ["本页唯一关键结论"],
                    "must_avoid": ["固定模板复用", "无关装饰"],
                    "chrome_level": "minimal",
                    "motion_source": "from-current-cognitive-change",
                    "motion_verb": "",
                    "story_turn": "to-be-selected",
                    "viewer_question": str(outline_beat.get("viewer_question") or ""),
                    "motion_strategy": "to-be-derived-from-content",
                    "motion_strategy_rationale": "",
                    "cognitive_mode": "to-be-derived-from-content",
                    "cognitive_operation": "to-be-selected",
                    "visual_ownership_mode": "to-be-selected",
                    "visual_technology_choice": {"route": "to-be-selected", "reason": "match primary_variable and spoken triggers"},
                    "why_this_tool": "",
                    "what_imagegen_owns": "",
                    "what_motion_engine_owns": "",
                    "layer_manifest": [],
                    "sync_contract": {"source": "choose when shot is sync-critical", "sample_evidence_options": ["state_triplet", "setup_reveal_result", "wide_detail_proof", "camera_path_samples", "sidecar_frame_manifest"]},
                    "semantic_motion_assertion": {"semantic_motion_present": None, "push_only_animation_present": None, "viewer_track": "", "sample_evidence_required_when_sync_critical": True},
                    "engine_provenance": {"scene_engine": "remotion_or_declared_sidecar", "asset_engine": "imagegen_asset_source_or_declared_owner", "generated_by": "visual-architect"},
                    "ai_video_policy": {"ai_video_used": False, "allowed_only_for": "limited background/transition/key-shot with provenance and QA"},
                    "animation_unit_sec": "content-derived",
                    "semantic_motion_required": "to-be-decided-by-visual-architect",
                    "spoken_triggers": [],
                    "primary_variable": "",
                    "viewer_should_track_variable": "",
                    "motion_events": [],
                    "arrow_events": [],
                    "whiteboard_events": [],
                    "mechanism_layer_events": [],
                    "character_or_module_roles": [],
                    "state_before": "",
                    "state_mid": "",
                    "state_after": "",
                    "bad_animation_risks": [],
                    "primary_representation": "to-be-selected",
                    "base_visual_kind": "to-be-selected",
                    "imagegen_text_required": "when imagegen owns exact text/symbols",
                    "imagegen_text_exactness_check": "visual-qa-required",
                    "evidence_mode": "to-be-selected",
                    "visual_truth_label": "to-be-labeled",
                    "formula_latex": "",
                    "latex_required": False,
                    "proof_anchor_ref": "",
                    "boundary_label": "",
                    "imagegen_direct_text_required": "when imagegen owns exact text/symbols",
                    "scene_prompt_stub": "先锁这一拍的主结论，再决定需要哪种构图和少量功能层。",
                }
            )
        shot_intents["beats"] = intent_beats
        shot_intents_changed = True
    total = len(intent_beats)
    for index, (outline_beat, intent_beat) in enumerate(zip(outline["beats"], intent_beats, strict=False), start=1):
        beat_id = str(outline_beat.get("beat_id") or f"scene-{index:03d}")
        defaults = {
            "beat_id": beat_id,
            "shot_role": str(outline_beat.get("shot_role_hint") or default_shot_role_for_index(index, total)),
            "narrative_job": str(outline_beat.get("purpose") or "待由 coordinator 路由对应内容 owner 补齐这一拍的叙事职责。"),
            "visual_goal": str(outline_beat.get("visual_focus") or "待定义这一拍的主视觉焦点。"),
            "must_show": ["本页唯一关键结论"],
            "must_avoid": ["固定模板复用", "无关装饰"],
            "chrome_level": "minimal",
            "motion_source": "from-current-cognitive-change",
            "motion_verb": "",
            "story_turn": "to-be-selected",
            "viewer_question": str(outline_beat.get("viewer_question") or ""),
            "motion_strategy": "to-be-derived-from-content",
            "motion_strategy_rationale": "",
            "cognitive_mode": "to-be-derived-from-content",
            "cognitive_operation": "to-be-selected",
            "visual_ownership_mode": "to-be-selected",
            "visual_technology_choice": {"route": "to-be-selected", "reason": "match primary_variable and spoken triggers"},
            "why_this_tool": "",
            "what_imagegen_owns": "",
            "what_motion_engine_owns": "",
            "layer_manifest": [],
            "sync_contract": {"source": "choose when shot is sync-critical", "sample_evidence_options": ["state_triplet", "setup_reveal_result", "wide_detail_proof", "camera_path_samples", "sidecar_frame_manifest"]},
            "semantic_motion_assertion": {"semantic_motion_present": None, "push_only_animation_present": None, "viewer_track": "", "sample_evidence_required_when_sync_critical": True},
            "engine_provenance": {"scene_engine": "remotion_or_declared_sidecar", "asset_engine": "imagegen_asset_source_or_declared_owner", "generated_by": "visual-architect"},
            "ai_video_policy": {"ai_video_used": False, "allowed_only_for": "limited background/transition/key-shot with provenance and QA"},
            "animation_unit_sec": "content-derived",
            "semantic_motion_required": "to-be-decided-by-visual-architect",
            "spoken_triggers": [],
            "primary_variable": "",
            "viewer_should_track_variable": "",
            "motion_events": [],
            "arrow_events": [],
            "whiteboard_events": [],
            "mechanism_layer_events": [],
            "character_or_module_roles": [],
            "state_before": "",
            "state_mid": "",
            "state_after": "",
            "bad_animation_risks": [],
            "primary_representation": "to-be-selected",
            "base_visual_kind": "to-be-selected",
            "imagegen_text_required": "when imagegen owns exact text/symbols",
            "imagegen_text_exactness_check": "visual-qa-required",
            "evidence_mode": "to-be-selected",
            "visual_truth_label": "to-be-labeled",
            "formula_latex": "",
            "latex_required": False,
            "proof_anchor_ref": "",
            "boundary_label": "",
            "imagegen_direct_text_required": "when imagegen owns exact text/symbols",
            "scene_prompt_stub": "先锁这一拍的主结论，再决定需要哪种构图和少量功能层。",
        }
        for key, value in defaults.items():
            if key not in intent_beat:
                intent_beat[key] = value
                shot_intents_changed = True
    if shot_intents_changed:
        shot_intents_path.write_text(json.dumps(shot_intents, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    visual_asset_plan_path = root / "content" / "visual_asset_plan.json"
    if not visual_asset_plan_path.exists():
        visual_asset_plan_path.write_text(
            json.dumps(build_visual_asset_plan_data(topic), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    else:
        visual_asset_plan = json.loads(visual_asset_plan_path.read_text(encoding="utf-8-sig"))
        default_visual_asset_plan = build_visual_asset_plan_data(topic)
        visual_asset_plan_changed = False
        for key in ("visual_benchmark", "technology_spike", "key_visual", "asset_jobs", "scene_visual_ownership_policy", "technology_escalation_policy"):
            if key not in visual_asset_plan:
                visual_asset_plan[key] = default_visual_asset_plan[key]
                visual_asset_plan_changed = True
        animation_plan = visual_asset_plan.setdefault("animation_plan", {})
        default_animation_plan = default_visual_asset_plan.get("animation_plan", {})
        if not isinstance(animation_plan, dict):
            visual_asset_plan["animation_plan"] = default_animation_plan
            visual_asset_plan_changed = True
        elif isinstance(default_animation_plan, dict):
            for key, value in default_animation_plan.items():
                if key not in animation_plan:
                    animation_plan[key] = value
                    visual_asset_plan_changed = True
        source_contracts = visual_asset_plan.setdefault("source_contracts", {})
        for stale_key in ("visual_" + "benchmark_contract", "key_" + "visual_contract"):
            if stale_key in source_contracts:
                del source_contracts[stale_key]
                visual_asset_plan_changed = True
        for key, value in default_visual_asset_plan["source_contracts"].items():
            if key not in source_contracts:
                source_contracts[key] = value
                visual_asset_plan_changed = True
        asset_rules = visual_asset_plan.setdefault("asset_rules", {})
        if isinstance(asset_rules, dict) and "asset_jobs" in asset_rules:
            legacy_jobs = asset_rules.pop("asset_jobs")
            visual_asset_plan_changed = True
            if isinstance(legacy_jobs, list) and all(isinstance(item, dict) for item in legacy_jobs):
                top_level_jobs = visual_asset_plan.setdefault("asset_jobs", [])
                if isinstance(top_level_jobs, list):
                    top_level_jobs.extend(legacy_jobs)
            else:
                asset_rules.setdefault("asset_job_types", legacy_jobs)
        for stale_key in (
            "must_" + "over" + "lay_structurally",
            "truth_" + "over" + "lay_plan",
            "annotation_" + "over" + "lay_required",
            "body_imagegen_publish_gate",
            "must_render_directly_with_imagegen",
        ):
            if stale_key in asset_rules:
                del asset_rules[stale_key]
                visual_asset_plan_changed = True
        for key, value in default_visual_asset_plan["asset_rules"].items():
            if key not in asset_rules:
                asset_rules[key] = value
                visual_asset_plan_changed = True
        if asset_rules.get("default_stack") == ["imagegen_direct_render", "visual_qa", "regenerate_if_text_or_symbols_fail"]:
            asset_rules["default_stack"] = default_visual_asset_plan["asset_rules"]["default_stack"]
            visual_asset_plan_changed = True
        if visual_asset_plan_changed:
            visual_asset_plan_path.write_text(json.dumps(visual_asset_plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    screenshot_plan_path = root / "content" / "screenshot_plan.json"
    if not screenshot_plan_path.exists():
        screenshot_plan_path.write_text(
            json.dumps(build_screenshot_plan_data(topic), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    visual_qa_report_path = root / "content" / "visual_qa_report.json"
    if not visual_qa_report_path.exists():
        visual_qa_report_path.write_text(
            json.dumps(build_visual_qa_report_data(topic), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    else:
        visual_qa = json.loads(visual_qa_report_path.read_text(encoding="utf-8-sig"))
        default_visual_qa = build_visual_qa_report_data(topic)
        visual_qa_changed = False
        for key, value in default_visual_qa.items():
            if key not in visual_qa:
                visual_qa[key] = value
                visual_qa_changed = True
        for key, value in default_visual_qa.get("constraints", {}).items():
            constraints = visual_qa.setdefault("constraints", {})
            if isinstance(constraints, dict) and key not in constraints:
                constraints[key] = value
                visual_qa_changed = True
            if isinstance(constraints, dict) and constraints.get("imagegen_body_assets_required_for_semantic_scenes") is True:
                constraints["imagegen_body_assets_required_for_semantic_scenes"] = False
                constraints["body_visual_sources_required_for_semantic_scenes"] = True
                visual_qa_changed = True
        if visual_qa.get("imagegen_body_assets_required") is True:
            visual_qa["imagegen_body_assets_required"] = False
            visual_qa["body_visual_sources_required"] = True
            visual_qa_changed = True
        must_check = visual_qa.setdefault("must_check", [])
        if isinstance(must_check, list):
            for item in default_visual_qa.get("must_check", []):
                if item not in must_check:
                    must_check.append(item)
                    visual_qa_changed = True
        if visual_qa_changed:
            visual_qa_report_path.write_text(json.dumps(visual_qa, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    acceptance_report_path = root / "content" / "acceptance_report.json"
    if not acceptance_report_path.exists():
        acceptance_report_path.write_text(
            json.dumps(build_acceptance_report_data(topic), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    else:
        acceptance = json.loads(acceptance_report_path.read_text(encoding="utf-8-sig"))
        default_acceptance = build_acceptance_report_data(topic)
        acceptance_changed = False
        for key, value in default_acceptance.items():
            if key not in acceptance:
                acceptance[key] = value
                acceptance_changed = True
        must_pass = acceptance.setdefault("must_pass", [])
        if isinstance(must_pass, list):
            for gate in default_acceptance.get("must_pass", []):
                if gate not in must_pass:
                    must_pass.append(gate)
                    acceptance_changed = True
        if acceptance_changed:
            acceptance_report_path.write_text(json.dumps(acceptance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def merge_project_json(path: Path, provider: str) -> None:
    project = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(project.get("topic"), str):
        project["topic"] = normalize_cli_text(project["topic"])
    project = apply_project_defaults(project, voice_provider=provider)
    path.write_text(json.dumps(project, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    project_path = root / "content" / "project.json"
    scripts_dir = root / "scripts"

    if not project_path.exists():
        raise FileNotFoundError(f"Missing project.json at {project_path}")

    merge_project_json(project_path, args.voice_provider)
    project = json.loads(project_path.read_text(encoding="utf-8-sig"))
    sync_remotion_foundation(root)
    sync_content_artifacts(root)
    patch_segments_json(root)
    patch_publish_notes(root / "publish_notes.md")
    sync_publish_assets(root, str(project.get("topic") or root.name))

    write_text(scripts_dir / "video_pipeline_common.py", PROJECT_RUNTIME_COMMON)
    write_text(scripts_dir / "generate_tts_publish.py", GENERATE_TTS_PUBLISH)
    write_text(scripts_dir / "prepare_publish_job.py", PREPARE_PUBLISH_JOB)
    write_text(scripts_dir / "record_voice_profile.py", RECORD_VOICE_PROFILE)
    write_text(scripts_dir / "generate_tts_edge.py", GENERATE_TTS_EDGE)
    write_text(scripts_dir / "generate_qwen_ab_audition.py", GENERATE_QWEN_AB_AUDITION)
    write_text(scripts_dir / "generate_tts_local_qwen.py", GENERATE_TTS_LOCAL_QWEN)
    write_text(scripts_dir / "prepare_remotion_props.py", PREPARE_REMOTION_PROPS)
    write_text(scripts_dir / "render_remotion.ps1", RENDER_REMOTION)
    write_text(scripts_dir / "render_all.ps1", RENDER_ALL)
    write_text(scripts_dir / "check_voice_env.ps1", CHECK_VOICE_ENV)
    write_text(scripts_dir / "quick_check.py", QUICK_CHECK)
    remove_if_exists(scripts_dir / "prepare_web_tts_manifest.py")
    remove_if_exists(scripts_dir / "assemble_video.py")
    remove_if_exists(scripts_dir / "render_slides.ps1")

    print(f"[ok] upgraded project at {root}")


if __name__ == "__main__":
    main()

