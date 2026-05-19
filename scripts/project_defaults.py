from __future__ import annotations

from copy import deepcopy
from pathlib import Path

MOJIBAKE_MARKERS = (
    "涓",
    "涔",
    "鍥",
    "绔",
    "瑙",
    "棰",
    "鐨",
    "鏄",
    "锛",
    "銆",
    "丷",
    "乣",
)


def normalize_cli_text(value: str) -> str:
    """Repair common Windows UTF-8-as-GBK mojibake in CLI arguments."""
    if not value:
        return value
    marker_count = sum(value.count(marker) for marker in MOJIBAKE_MARKERS)
    if marker_count < 2:
        return value
    try:
        repaired = value.encode("gbk").decode("utf-8")
    except UnicodeError:
        return value
    original_score = marker_count + value.count("�") * 10
    repaired_score = sum(repaired.count(marker) for marker in MOJIBAKE_MARKERS) + repaired.count("�") * 10
    if repaired_score < original_score:
        return repaired
    return value


def normalize_voice_provider(value: str | None) -> str:
    provider = str(value or "").strip().lower()
    if provider in {"edge-preview", "edge-tts", "preview-edge"}:
        return "preview-edge-tts"
    if provider in {"", "auto"}:
        return "local-qwen"
    return provider


DEFAULT_LOCAL_QWEN_PYTHON = Path(
    r"C:\Users\Clr\Desktop\Video Maker\TTS\qwen3-tts-1.7b\.venv\Scripts\python.exe"
)
DEFAULT_LOCAL_QWEN_HELPER = Path(
    r"C:\Users\Clr\Desktop\Video Maker\TTS\qwen3-tts-1.7b\scripts\generate_segments_qwen3.py"
)
DEFAULT_LOCAL_QWEN_MODEL = Path(
    r"C:\Users\Clr\Desktop\Video Maker\TTS\qwen3-tts-1.7b\models\Qwen3-TTS-12Hz-1.7B-CustomVoice"
)

DEFAULT_CONTENT_SUBAGENT_FLOW = [
    {
        "role": "content-strategist",
        "phase": "content-contracts",
        "must_run": True,
        "writes": [
            "content/problem_contract.json",
            "content/audience_contract.json",
            "content/opening_contract.json",
            "content/meaning_contract.json",
            "content/outline_plan.json",
            "content/depth_contract.json",
            "content/detail_weave.json",
            "content/evidence_map.json",
        ],
        "handoff_to": "script-writer",
    },
    {
        "role": "script-writer",
        "phase": "script-draft",
        "must_run": True,
        "reads": [
            "content/problem_contract.json",
            "content/audience_contract.json",
            "content/opening_contract.json",
            "content/meaning_contract.json",
            "content/outline_plan.json",
            "content/depth_contract.json",
            "content/detail_weave.json",
            "content/evidence_map.json",
        ],
        "writes": ["content/script_draft.json"],
        "handoff_to": "narration-polisher",
    },
    {
        "role": "narration-polisher",
        "phase": "narration-polish",
        "must_run": True,
        "reads": [
            "content/script_draft.json",
            "content/evidence_map.json",
        ],
        "writes": ["content/narration_polish.json"],
        "handoff_to": "coordinator",
    },
]
DEFAULT_SUPPORT_ROLES = [
    "visual-architect",
    "visual-qa-fixer",
    "production-engineer",
    "acceptance-reviewer",
]
DEFAULT_DELEGATION_BACKENDS = [
    "native_spawn_agent",
    "openspace_execute_task_if_available",
    "codex_exec_child_process_if_available",
]
DEFAULT_CONCEPTUAL_AGENT_MAPPING = {
    "content-strategist": "worker",
    "script-writer": "worker",
    "narration-polisher": "worker",
    "visual-architect": "worker",
    "visual-qa-fixer": "worker",
    "production-engineer": "worker",
    "acceptance-reviewer": "explorer",
    "publish-ui-worker": "worker",
}
DEFAULT_COORDINATOR_RULES = [
    "coordinator-only-orchestrates",
    "simple-commands-allowed",
    "delegate-content-visual-voice-assembly-and-review",
    "do-not-author-long-narration-remotion-cover-audio-strategy-or-review-report",
]
DEFAULT_CONTENT_ARTIFACTS = [
    "content/problem_contract.json",
    "content/audience_contract.json",
    "content/opening_contract.json",
    "content/meaning_contract.json",
    "content/outline_plan.json",
    "content/depth_contract.json",
    "content/detail_weave.json",
    "content/evidence_map.json",
    "content/script_draft.json",
    "content/narration_polish.json",
    "content/style_contract.json",
    "content/shot_intents.json",
    "content/visual_asset_plan.json",
    "content/segments.json",
    "content/screenshot_plan.json",
    "content/visual_qa_report.json",
    "content/acceptance_report.json",
]
DEFAULT_SCENE_COMPILER_CHAIN = [
    "content/style_contract.json",
    "content/shot_intents.json",
    "content/visual_asset_plan.json",
    "content/segments.json",
    "remotion/input-props.json",
]
DEFAULT_SHOT_ROLE_TAXONOMY: list[str] = []
DEFAULT_EXPLAINER_MODES: list[str] = []
DEFAULT_IMAGEGEN_ASSET_JOBS = [
    "tactile_anchor",
    "hero_silhouette",
    "mechanism_base",
    "process_map",
    "system_map",
    "state_machine",
    "annotated_schematic",
    "scale_scene",
    "contrast_key_visual",
    "storyboard_keyframe",
    "motion_plate",
    "asset_source_cutout",
    "asset_source_texture",
    "asset_source_background",
    "asset_source_part",
    "chapter_bumper",
    "cover_base",
    "texture_or_depth_plate",
]
DEFAULT_VISUAL_OWNERSHIP_MODES = {
    "imagegen_owned_scene": "Imagegen owns the semantic image. Remotion handles framing, reveal, masks, highlights, subtitles, audio, and timeline.",
    "code_or_sidecar_owned_scene": "Manim, Motion Canvas, Three.js, Blender, or another sidecar owns formulas, variables, geometry, 3D mechanisms, or physical motion. Imagegen may only provide asset-source cutouts, textures, backgrounds, parts, materials, or style keyframes.",
    "layered_hybrid_scene": "Multiple layers are allowed only with a layer_manifest assigning each formula, arrow, label, variable, object, and background to one owner.",
}
DEFAULT_TECH_ESCALATION_POLICY = {
    "math_formula_geometry_state_space": ["manim_python_math_animation", "motion_canvas_timeline_animation"],
    "spatial_physical_mechanism": ["blender_3d_modeling_or_physics", "threejs_webgl_3d_scene"],
    "data_trajectory_vector_field_or_mesh": ["scientific_python_data_or_simulation_frames", "matplotlib_or_pyvista_frame_sequence"],
    "selection_rule": "Choose the engine from the current explanation need and record why it fits, what imagegen owns, what the motion engine owns, and which artifacts can be visually reviewed.",
}
DEFAULT_VISUALIZATION_TECH_PATHS = [
    {
        "id": "manim",
        "best_for": "2D math, vectors, force diagrams, geometry, state spaces, and continuous-variable derivations",
        "deliverable": "frame sequence or rendered video sidecar with source code and sample frames",
    },
    {
        "id": "motion_canvas",
        "best_for": "timeline-controlled 2D diagrams, whiteboard derivations, process maps, and state transitions",
        "deliverable": "deterministic image sequence or video sidecar",
    },
    {
        "id": "blender",
        "best_for": "3D biomechanics, joints, skeletons, rigid bodies, camera paths, material/fluid/mechanical schematics",
        "deliverable": "PNG sequence, EXR sequence, or video sidecar with scene/source provenance",
    },
    {
        "id": "threejs_webgl",
        "best_for": "lightweight programmable 3D spatial relations, depth, occlusion, object states, and camera motion",
        "deliverable": "rendered frame sequence or video asset, not a browser page as the explanation",
    },
    {
        "id": "scientific_python",
        "best_for": "real data curves, trajectories, vector fields, meshes, point clouds, simulation snapshots, and measurement plots",
        "deliverable": "Matplotlib/PyVista/etc. frame sequence with data/source provenance",
    },
    {
        "id": "rive_lottie",
        "best_for": "small state machines, icon-level mechanism loops, and compact reusable motion assets",
        "deliverable": "deterministic vector asset or exported frames",
    },
    {
        "id": "ai_video_or_imagegen_keyframes",
        "best_for": "concept shots, texture, transitions, key visuals, and non-evidence dynamic material",
        "deliverable": "provenance-labeled clip/keyframes that do not carry exact proof or primary variables",
    },
]
DEFAULT_VISUAL_NARRATIVE_PATTERNS: list[str] = []
DEFAULT_MOTION_STRATEGY_GUIDE = {
    "rule": "Choose the motion language from this episode's concept, evidence, audience confusion, and render constraints. Do not default to a named creator, house style, or reusable storyboard.",
    "acceptable_sources": [
        "the primary variable that changes",
        "the hidden mechanism the audience cannot see",
        "the evidence carrier that proves the claim",
        "the misconception that must be corrected",
        "the comparison or boundary that changes the viewer's judgment",
    ],
}
DEFAULT_SEMANTIC_MOTION_VERBS = [
    "draw",
    "erase",
    "cross_out",
    "add_path",
    "flow",
    "pulse",
    "propagate",
    "zoom_into_layer",
    "transform_state",
    "accumulate",
    "rollout",
    "compare",
    "collapse",
    "converge",
    "reveal_boundary",
]
DEFAULT_BAD_ANIMATION_BLOCKERS = [
    "static_card_over_12s",
    "push_only_or_pan_zoom_only",
    "subtitle_explains_everything",
    "decorative_arrows_without_semantic_type",
    "decorative_character_without_variable_role",
    "formula_appears_without_visual_derivation",
    "imagegen_plate_without_semantic_motion",
]
DEFAULT_VOICE_CONTRACT_ID = "content_derived_voice_contract"
DEFAULT_GPT_CLICHE_PATTERNS = [
    "不是...而是...",
    "你可能以为...其实...",
    "这背后的关键是...",
    "这就引出了一个问题",
    "让我们先来看看",
    "值得注意的是",
    "从本质上说",
    "换句话说",
    "简单来说",
    "这意味着什么呢",
    "答案可能超乎你的想象",
]
DEFAULT_NARRATION_STYLE_GATES = [
    "gpt_cliche_scan",
    "written_chinese_scan",
    "translationese_scan",
    "fake_suspense_scan",
    "empty_transition_scan",
    "over_parallelism_scan",
    "project_voice_consistency",
    "spoken_rewrite_done_when_needed",
]
DEFAULT_DIALOGUE_SCIENCE_SCHEMA = {
    "mode": "optional-two-person-question-driven-explainer",
    "questioner_role": "提出疑惑、误解、追问和观众可能卡住的地方；不负责卖关子。",
    "explainer_role": "建立模型、纠偏、给证据和推进结论；不压住提问者。",
    "turn_policy": "每轮对话必须推进一个认知动作：暴露误解、补变量、看证据、收边界或迁移规则。",
    "constraints": [
        "不要写相声式捧哏",
        "不要把问题写成明知故问",
        "不要用模板反转句冒充追问",
        "同一事实边界仍由 evidence_map 锁定",
    ],
}
DEFAULT_VOICE_AUDITION_MATRIX = {
    "required": True,
    "samples": [
        {"id": "opening_context", "purpose": "检查开头是否像真人自然进入正文"},
        {"id": "densest_explanation", "purpose": "检查术语、型号、数字和高密度句的停顿"},
        {"id": "closing_or_transfer", "purpose": "检查收束、句尾和情绪基线"},
    ],
    "variants_to_compare": [
        "project_instruct",
        "sentence_split_variant",
        "delivery_variant",
        "pause_or_emphasis_variant_if_needed",
    ],
    "failure_action": "revise_narration_sentence_split_or_tts_instruct_then_regenerate_sample",
}
DEFAULT_VOICE_HUMAN_REVIEW_GATES = [
    "full_audio_listened",
    "opening_middle_dense_ending_spot_checked",
    "not_obviously_ai_voice",
    "not_broadcast_or_customer_service_tone",
    "pauses_not_mechanical",
    "emotion_not_flat",
    "no_foreign_accent_or_gibberish",
    "sentence_split_supports_tts",
    "failed_audio_routes_back_to_narration_and_tts_instruct",
]
DEFAULT_AUDIO_VISUAL_SYNC_GATES = [
    "spoken_triggers_have_timecodes",
    "motion_events_reference_spoken_triggers",
    "state_before_mid_after_sampled",
    "primary_variable_visible_in_samples",
    "frame_samples_match_audio_cues",
    "semantic_motion_present_true",
    "push_only_animation_present_false",
]
DEFAULT_FRONTEND_DESIGN_SKILL = "web-design-engineer"
DEFAULT_RENDER_ENGINE = "remotion"
DEFAULT_REMOTION_COMPOSITION_ID = "VideoMaker"
DEFAULT_REMOTION_DIR = "remotion"
DEFAULT_VISUAL_THEME = "content-derived-remotion-imagegen"
DEFAULT_VISUAL_THEME_ALIASES = {
    "",
    "web-design-engineer",
    "content-derived-remotion-imagegen",
}
DEFAULT_STYLE_PROMPT_PACK = (
    "视觉实现默认先声明 visual ownership："
    "imagegen 可负责高质量语义终图，也可只作为 asset source 提供 cutout、纹理、背景、部件和风格 keyframe；"
    "Manim/Blender/Three.js/Motion Canvas 或其他 sidecar 在公式、变量、几何、3D 机制或物理运动更合适时拥有主体语义；"
    "Remotion 负责构图外壳、裁切、节奏、转场、字幕、音频挂载、时间轴和最终装配，不重复覆盖已有语义。"
    "本期的配色、材质、构图、镜头语言和封面风格必须由内容主题、证据载体、受众误解和视觉目标生成；"
    "不得继承固定品牌、固定配色、固定页面骨架、固定模块清单或固定参考对象。"
)
DEFAULT_MATERIAL_USAGE_RULES = [
    "材质、光效、纹理、插画风格和 UI chrome 只能服务本期解释目标，不能成为默认装饰。",
    "阅读层、证据层和运动层必须清晰分开；文字必须有足够对比和留白。",
    "同一视觉手法如果不再推动理解，就应删掉或换成更适合当前 beat 的表达。",
]
DEFAULT_STYLE_INVARIANTS = [
    "prompt-driven-not-template",
    "composition-and-render-by-remotion",
    "layout-varies-by-content",
    "one-visual-center-per-scene",
    "phone-readable-chinese-typography",
    "imagegen-direct-render-plus-visual-qa",
    "style-derived-from-current-content",
]
DEFAULT_STYLE_AVOID = [
    "fixed-page-taxonomy",
    "copied-creator-look",
    "copied-house-style",
    "reused-cover-prompt",
    "decorative-asset-without-explanatory-job",
    "fabricated-data",
    "fake-cinematic-b-roll-without-evidence",
]
DEFAULT_CONTEXTUAL_UI_RISKS = [
    "fake_status_bar_when_not_evidence",
    "fake_device_shell_when_not_evidence",
    "copied_product_ui_when_not_a_real_screenshot",
    "visual_effect_that_hides_the_claim",
]
DEFAULT_ACCEPTANCE_GATES = [
    "coverage_complete",
    "content_depth",
    "meaning_gain",
    "narration_naturalness",
    "narration_gpt_cliche_gate",
    "voice_full_listening_passed",
    "voice_ab_audition_gate",
    "qwen_feasibility_gate",
    "voice_humanlikeness_gate",
    "ui_supports_content",
    "visual_screenshot_bug_review",
    "visual_qa_fix_pass",
    "remotion_content_authenticity",
    "content_authenticity",
    "formula_legibility",
    "diagram_annotation_truthfulness",
    "screenshot_traceability",
    "voice_consistency",
    "animation_continuity",
    "semantic_motion_fit",
    "semantic_motion_gate",
    "audio_visual_sync_gate",
]
DEFAULT_BILIBILI_COVER_PATH = "publish/cover.png"
DEFAULT_BILIBILI_COVER_PROMPT_PATH = "publish/cover_prompt.md"
DEFAULT_BILIBILI_COVER_PROMPT_TEMPLATE = ""
DEFAULT_PUBLISH_UI_WORKER_POLICY = {
    "max_active_subagents": 6,
    "required_action": "close_or_wait_one_completed_core_subagent_before_starting_publish_ui_worker",
    "preferred_release_order": [
        "acceptance-reviewer_after_go_no_go",
        "production-engineer_after_publish_handoff_ready",
    ],
    "backend_order": ["browser-harness", "desktop-control-for-windows"],
    "note": "Use browser-harness first. If a visible UI fallback is needed, release one completed core subagent before starting publish-ui-worker.",
}

LOCAL_QWEN_BASE_INSTRUCT = (
    "请根据当前项目的 voice_contract、受众和正文内容生成自然中文讲解，像同一个真实说话者一次性录完。"
    "本期声线、气质、语速和停顿由项目配置与 A/B 试听决定，不继承固定人设或固定参考风格。"
    "开头必须直接用标准自然中文进入正文，不要出现乱码、拟声、外语、无意义音节或非中文热场。"
    "英文产品名和缩写按中文语境自然带过，不要逐字母乱读。"
    "如果听起来像播音员、客服、广告配音或 AI 读稿，本次样音不合格；应先重写文本分句、停顿和 instruct，再重新生成。"
)


def _copy(value):
    return deepcopy(value)


def default_shot_role_for_index(index: int, total: int) -> str:
    return "content-derived"


def should_refresh_default_visual_contract(project: dict, ui_system: dict) -> bool:
    theme = str(ui_system.get("theme") or project.get("visual_style") or "").strip().lower()
    return theme in DEFAULT_VISUAL_THEME_ALIASES


def apply_default_visual_contract(project: dict, ui_system: dict) -> None:
    project["visual_style"] = DEFAULT_VISUAL_THEME
    ui_system["theme"] = DEFAULT_VISUAL_THEME
    ui_system["prompt_mode"] = "style-not-template"
    ui_system["render_engine"] = DEFAULT_RENDER_ENGINE
    ui_system["frontend_design_skill"] = DEFAULT_FRONTEND_DESIGN_SKILL
    ui_system["design_authority"] = "Choose a visual owner per scene. Remotion handles final composition, reveal timing, subtitles, audio mounting, frame sampling, and rendering; imagegen, sidecar engines, or real evidence carry subject semantics. The creative visual language must be chosen per episode from the content contract."
    ui_system["style_prompt_pack"] = DEFAULT_STYLE_PROMPT_PACK
    ui_system["visual_language"] = "content-derived"
    ui_system["palette"] = {}
    ui_system["style_invariants"] = _copy(DEFAULT_STYLE_INVARIANTS)
    ui_system["style_avoid"] = _copy(DEFAULT_STYLE_AVOID)
    ui_system["material_usage_rules"] = _copy(DEFAULT_MATERIAL_USAGE_RULES)
    ui_system["mobile_readability"] = "required"
    ui_system["contextual_ui_risks"] = _copy(DEFAULT_CONTEXTUAL_UI_RISKS)
    ui_system.pop("forbidden_ui_elements", None)


def apply_project_defaults(project: dict, voice_provider: str | None = None) -> dict:
    voice_language = str(project.get("voice_language") or "zh-CN")

    if voice_provider:
        project["voice_provider"] = normalize_voice_provider(voice_provider)
    else:
        project["voice_provider"] = normalize_voice_provider(project.get("voice_provider") or "local-qwen")

    project["voice_language"] = voice_language
    project["preview_voice_provider"] = normalize_voice_provider(project.get("preview_voice_provider") or "preview-edge-tts")
    project.setdefault("voice_quality_bar", "publish_requires_reviewed_natural_voice_for_chinese")
    project.setdefault("canvas_ratio", "16:9")

    content_strategy = project.setdefault("content_strategy", {})
    content_strategy.pop("series_goal", None)
    content_strategy.pop("episode_goal", None)
    content_strategy.pop("segment_count_policy", None)
    content_strategy.pop("duration_policy", None)
    if str(content_strategy.get("main_agent_role") or "").strip().lower() in {"", "chief-editor", "chief_editor"}:
        content_strategy["main_agent_role"] = "coordinator"
    content_strategy.setdefault("coordinator_rules", _copy(DEFAULT_COORDINATOR_RULES))
    subagent_flow = content_strategy.setdefault("content_subagent_flow", _copy(DEFAULT_CONTENT_SUBAGENT_FLOW))
    if isinstance(subagent_flow, list):
        flow_roles = {str(item.get("role") or "") for item in subagent_flow if isinstance(item, dict)}
        legacy_roles = {"outline-researcher", "depth-builder", "detail-filler"}
        if legacy_roles & flow_roles or "script-writer" not in flow_roles:
            content_strategy["content_subagent_flow"] = _copy(DEFAULT_CONTENT_SUBAGENT_FLOW)
        else:
            for item in subagent_flow:
                if (
                    isinstance(item, dict)
                    and item.get("role") == "narration-polisher"
                    and item.get("handoff_to") in {"chief-editor", "chief_editor"}
                ):
                    item["handoff_to"] = "coordinator"
    support_roles = content_strategy.setdefault("support_roles", _copy(DEFAULT_SUPPORT_ROLES))
    if isinstance(support_roles, list):
        content_strategy["support_roles"] = [
            "production-engineer" if role == "voice-director" else role
            for role in support_roles
            if role != "cover-designer"
        ]
        for role in DEFAULT_SUPPORT_ROLES:
            if role not in content_strategy["support_roles"]:
                content_strategy["support_roles"].append(role)
    artifacts = content_strategy.setdefault("artifacts", _copy(DEFAULT_CONTENT_ARTIFACTS))
    if isinstance(artifacts, list):
        for artifact in DEFAULT_CONTENT_ARTIFACTS:
            if artifact not in artifacts:
                artifacts.append(artifact)
    content_strategy.setdefault("scene_compiler_chain", _copy(DEFAULT_SCENE_COMPILER_CHAIN))
    content_strategy.setdefault("shot_role_taxonomy", _copy(DEFAULT_SHOT_ROLE_TAXONOMY))
    content_strategy.setdefault("explainer_modes", _copy(DEFAULT_EXPLAINER_MODES))
    content_strategy.setdefault("subagent_policy", "use_available_delegation_backend_for_required_specialists")
    content_strategy.setdefault("max_active_subagents", 6)
    if not isinstance(content_strategy.get("publish_ui_worker_policy"), dict):
        content_strategy["publish_ui_worker_policy"] = _copy(DEFAULT_PUBLISH_UI_WORKER_POLICY)
    content_strategy.setdefault("delegation_backends", _copy(DEFAULT_DELEGATION_BACKENDS))
    content_strategy.setdefault("conceptual_agent_mapping", _copy(DEFAULT_CONCEPTUAL_AGENT_MAPPING))
    content_strategy.setdefault("visual_narrative_patterns", _copy(DEFAULT_VISUAL_NARRATIVE_PATTERNS))
    content_strategy.setdefault("answer_shape_policy", "derive_answer_shape_before_outline_then_route_visual_representation_per_beat")
    content_strategy.pop("explainer_mode_policy", None)
    content_strategy.setdefault(
        "representation_policy",
        {
            "visual_ownership": "Every scene declares imagegen_owned_scene, code_or_sidecar_owned_scene, or layered_hybrid_scene before prompts or code are written.",
            "imagegen": "final semantic rendering when imagegen owns the scene; asset-source cutouts, textures, backgrounds, parts, materials, style keyframes, or motion plates when code/sidecar owns the scene",
            "remotion": "single path for video composition, subtitles, audio mounting, timeline, frame sampling, and final render",
            "latex": "formula source-of-truth for review; formula derivation and continuous variables prefer Manim/Motion Canvas or an equivalent sidecar",
            "animation": "state changes, feedback loops, phase transitions, propagation, iteration, accumulated error, or proof reveal; animated/sync-critical beats need reviewable sync and sample evidence, with state triplets used only when they fit the scene",
            "hybrid": "allowed only with visual ownership and layer_manifest; each formula, arrow, label, variable, object, and background has one owner",
        },
    )
    content_strategy.setdefault("visual_ownership_modes", _copy(DEFAULT_VISUAL_OWNERSHIP_MODES))
    content_strategy.setdefault("technology_escalation_policy", _copy(DEFAULT_TECH_ESCALATION_POLICY))
    content_strategy.setdefault("motion_strategy_guide", _copy(DEFAULT_MOTION_STRATEGY_GUIDE))
    content_strategy.setdefault(
        "semantic_animation_policy",
        "Every nontrivial explainer scene needs semantic motion, not only camera pan/zoom over an imagegen plate. Bind spoken triggers to visible motion events.",
    )
    content_strategy.setdefault("semantic_motion_verbs", _copy(DEFAULT_SEMANTIC_MOTION_VERBS))
    content_strategy.setdefault("bad_animation_blockers", _copy(DEFAULT_BAD_ANIMATION_BLOCKERS))
    content_strategy.setdefault("structure_policy", "content-decides")
    content_strategy.setdefault(
        "scene_compiler_rule",
        "compile_style_contract_then_shot_intents_then_segments_without_using_fixed_page_templates",
    )
    content_strategy.setdefault(
        "delegation_fallback",
        "prepare_task_packets_and_report_blocker_only_when_all_delegation_backends_are_unavailable",
    )
    if content_strategy.get("delegation_fallback") in {
        "run_outline_then_depth_then_detail_then_narration_polish_locally_when_subagents_are_unavailable",
        "prepare_task_packets_and_pause_or_request_authorization_when_subagents_are_unavailable",
    }:
        content_strategy["delegation_fallback"] = "prepare_task_packets_and_report_blocker_only_when_all_delegation_backends_are_unavailable"

    ui_system = project.setdefault("ui_system", {})
    if should_refresh_default_visual_contract(project, ui_system):
        apply_default_visual_contract(project, ui_system)
    else:
        project.setdefault("visual_style", DEFAULT_VISUAL_THEME)
        ui_system.setdefault("theme", DEFAULT_VISUAL_THEME)
        ui_system.setdefault("prompt_mode", "style-not-template")
        ui_system.setdefault("render_engine", DEFAULT_RENDER_ENGINE)
        ui_system.setdefault("frontend_design_skill", DEFAULT_FRONTEND_DESIGN_SKILL)
        ui_system.setdefault("design_authority", "Choose a visual owner per scene. Remotion handles final composition, reveal timing, subtitles, audio mounting, frame sampling, and rendering; imagegen, sidecar engines, or real evidence carry subject semantics. The creative visual language must be chosen per episode from the content contract.")
        ui_system.setdefault("style_prompt_pack", DEFAULT_STYLE_PROMPT_PACK)
        ui_system.setdefault("visual_language", "content-derived")
        ui_system.setdefault("palette", {})
        ui_system.setdefault("style_invariants", _copy(DEFAULT_STYLE_INVARIANTS))
        ui_system.setdefault("style_avoid", _copy(DEFAULT_STYLE_AVOID))
        ui_system.setdefault("material_usage_rules", _copy(DEFAULT_MATERIAL_USAGE_RULES))
        ui_system.setdefault("mobile_readability", "required")
        ui_system.setdefault("contextual_ui_risks", _copy(DEFAULT_CONTEXTUAL_UI_RISKS))
        ui_system.pop("forbidden_ui_elements", None)
    ui_system.setdefault("remotion_dir", DEFAULT_REMOTION_DIR)
    ui_system.setdefault("remotion_composition_id", DEFAULT_REMOTION_COMPOSITION_ID)
    ui_system.setdefault("legacy_style_mode", "retired-reference-only")
    ui_system.setdefault("scaffold_mode", "debug-only")
    ui_system.setdefault("visual_owner", "visual-architect")
    ui_system.setdefault("imagegen_owner", "visual-architect")
    ui_system.setdefault("visual_qa_owner", "visual-qa-fixer")
    ui_system.setdefault("imagegen_model_preference", "gpt-image-2 via imagegen skill for production bitmap bases and asset-source material")
    ui_system.setdefault("imagegen_playbook", "references/imagegen-2-visual-playbook.md")
    ui_system.setdefault("imagegen_asset_jobs", _copy(DEFAULT_IMAGEGEN_ASSET_JOBS))
    ui_system.setdefault("visual_ownership_modes", _copy(DEFAULT_VISUAL_OWNERSHIP_MODES))
    ui_system.setdefault("technology_escalation_policy", _copy(DEFAULT_TECH_ESCALATION_POLICY))
    ui_system.setdefault(
        "visual_qa_rule",
        "visual-qa-fixer must inspect Remotion-rendered frame samples and cover pixels, then fix light composition/asset/cover bugs before production handoff. Visual-owner conflicts route back to visual-architect. Push-only/pan-zoom-only animation over imagegen plates is a blocker, and imagegen base plus Remotion variable explanation must fail.",
    )
    ui_system.setdefault(
        "imagegen_scope",
        [
            "visual_design_assets",
            "asset_source_cutouts",
            "asset_source_textures",
            "asset_source_backgrounds",
            "flowcharts",
            "process_maps",
            "system_maps",
            "exploded_diagrams",
            "mechanism_diagrams",
            "storyboard_keyframes",
            "animation_assets",
            "cover",
        ],
    )

    workflow = project.setdefault("voice_workflow", {})
    workflow["narration_mode"] = "master-track-preferred"
    workflow["timing_strategy"] = "master-audio-then-text-ratio"
    workflow.setdefault("spoken_text_strategy", "prefer_tts_text_then_voice")
    workflow.setdefault("text_normalization", "script-aware")
    workflow["publish_mode"] = "local-qwen-first"
    workflow.setdefault("accent_review_required", True)
    workflow.setdefault("voice_audition_before_master", True)
    workflow.setdefault("voice_audition_samples", ["opening_context", "densest_explanation", "closing_or_transfer"])
    workflow.setdefault("voice_audition_final_policy", "discard_samples_then_generate_single_full_length_master")
    workflow.setdefault("voice_audition_matrix", _copy(DEFAULT_VOICE_AUDITION_MATRIX))
    workflow.setdefault("sentence_split_policy", "short_spoken_sentences_with_natural_pause_points_before_tts")
    workflow.setdefault("human_voice_failure_action", "rewrite_narration_and_tts_instruct_before_audio_postprocessing")
    workflow.setdefault("asr_backcheck_required", True)
    workflow.pop("web_manifest", None)

    render_pipeline = project.setdefault("render_pipeline", {})
    render_pipeline["engine"] = DEFAULT_RENDER_ENGINE
    render_pipeline.setdefault("remotion_dir", DEFAULT_REMOTION_DIR)
    render_pipeline.setdefault("composition_id", DEFAULT_REMOTION_COMPOSITION_ID)
    render_pipeline.setdefault("props_path", "remotion/input-props.json")
    render_pipeline.setdefault("public_audio_dir", "remotion/public/audio")
    render_pipeline.setdefault("public_asset_dir", "remotion/public/assets")
    render_pipeline.setdefault("frame_sample_dir", "remotion_frames")
    render_pipeline.setdefault(
        "ownership",
        "Imagegen, sidecar engines, or real evidence own subject semantics. Remotion handles final assembly: timing, masks, subtitles, audio mounting, frame sampling, and render. Any arrows, highlights, or variable motion in the composition layer must be non-conflicting reveal aids, not the primary explanation over a passive bitmap.",
    )
    render_pipeline.setdefault("semantic_motion_gate", "publish_requires_motion_events_not_camera_motion_only")
    render_pipeline.setdefault("audio_visual_sync_gates", _copy(DEFAULT_AUDIO_VISUAL_SYNC_GATES))

    publish = project.setdefault("publish", {})
    publish.setdefault("platform", "bilibili")
    publish.setdefault("cover_required", True)
    publish.setdefault("cover_path", DEFAULT_BILIBILI_COVER_PATH)
    publish.setdefault("cover_prompt_path", DEFAULT_BILIBILI_COVER_PROMPT_PATH)
    publish.setdefault("browser_preference", "microsoft-edge-stable")
    publish.setdefault("automation_backend_order", ["browser-harness", "desktop-control-for-windows"])
    if not isinstance(publish.get("ui_worker_activation_policy"), dict):
        publish["ui_worker_activation_policy"] = _copy(DEFAULT_PUBLISH_UI_WORKER_POLICY)
    publish.setdefault("browser_channel", "stable")
    publish.setdefault("browser_channel_avoid", ["edge-dev"])
    publish.setdefault(
        "browser_login_requirement",
        "open bilibili in the already signed-in Microsoft Edge stable window, not Edge Dev",
    )
    if str(publish.get("cover_generation_owner") or "").strip().lower() in {"", "chief-editor", "chief_editor", "cover-designer"}:
        publish["cover_generation_owner"] = "visual-architect"
    if str(publish.get("cover_generation_mode") or "").strip().lower() in {"", "main-agent-imagegen-first"}:
        publish["cover_generation_mode"] = "visual-architect-imagegen"
    publish.setdefault("cover_visual_qa_owner", "visual-qa-fixer")
    publish.setdefault(
        "cover_text_accuracy_rule",
        "exact Chinese cover text should be generated directly by imagegen; visual-qa-fixer must inspect it and regenerate until it is correct.",
    )
    publish.setdefault(
        "cover_generation_stage",
        "after-local-qa-and-title-lock-before-prepare-publish-job",
    )
    publish.setdefault("cover_upload_verification_required", True)
    publish.setdefault(
        "cover_upload_verification_rule",
        "after uploading cover_path, verify the Bilibili form visibly shows the custom cover before final publish",
    )
    publish.setdefault(
        "duration_mismatch_policy",
        "duration mismatch is not a publish blocker when content, voice, visual QA, cover, and metadata pass",
    )
    if str(publish.get("cover_delegation_policy") or "").strip().lower() in {
        "",
        "allow-at-most-one-sidecar-subagent-for-variant-exploration-only",
    }:
        publish["cover_delegation_policy"] = "no-separate-cover-designer-role"

    voice_profile = project.setdefault("voice_profile", {})
    voice_profile.setdefault("provider", "")
    voice_profile.setdefault("voice_name", "")
    voice_profile.setdefault("locale", "")
    voice_profile.setdefault("source_type", "")
    voice_profile.setdefault("review_status", "unreviewed")
    voice_profile.setdefault("full_audio_review_status", "unreviewed")
    voice_profile.setdefault("ai_voice_detectability", "")
    voice_profile.setdefault("ai_voice_detectable", None)
    voice_profile.setdefault("human_like_delivery", None)
    voice_profile.setdefault("mechanical_pause_absent", None)
    voice_profile.setdefault("broadcast_tone_detected", None)
    voice_profile.setdefault("mechanical_pause_detected", None)
    voice_profile.setdefault("emotion_too_flat", None)
    voice_profile.setdefault("sample_ab_results", [])
    voice_profile.setdefault("required_review_gates", _copy(DEFAULT_VOICE_HUMAN_REVIEW_GATES))
    voice_profile.setdefault("review_notes", [])
    voice_profile.pop("mode", None)
    voice_profile.pop("voice_id", None)

    legacy_voice_contract = project.pop("voice_persona", None)
    if not isinstance(project.get("voice_contract"), dict) and isinstance(legacy_voice_contract, dict):
        project["voice_contract"] = legacy_voice_contract
    voice_contract = project.setdefault("voice_contract", {})
    voice_contract.setdefault("id", DEFAULT_VOICE_CONTRACT_ID)
    voice_contract.setdefault("display_name", "")
    voice_contract.setdefault("reference_style", "to_be_chosen_for_this_episode")
    voice_contract.setdefault("identity", "")
    voice_contract.setdefault("core_traits", [])
    voice_contract.setdefault("forbidden_traits", ["AI 读稿感", "播音腔", "客服腔", "广告腔", "乱码", "外语混入"])
    voice_contract.setdefault("baseline_emotion", "")
    voice_contract.setdefault("pace", "")
    voice_contract.setdefault("breath", "")
    voice_contract.setdefault("emphasis", "")
    voice_contract.setdefault("sentence_style", "由本期口播内容、受众和 A/B 试听决定；优先自然可听，不套固定句式。")
    voice_contract.setdefault("dialogue_science_schema", _copy(DEFAULT_DIALOGUE_SCIENCE_SCHEMA))
    voice_contract.setdefault("forbidden_sentence_patterns", _copy(DEFAULT_GPT_CLICHE_PATTERNS))
    voice_contract.setdefault("qwen_base_instruct", LOCAL_QWEN_BASE_INSTRUCT)

    voice_consistency = project.setdefault("voice_consistency", {})
    voice_consistency["strategy"] = "master-track-preferred"
    voice_consistency["lock_fields"] = ["profile", "speaker", "language", "model_dir", "base_instruct"]
    voice_consistency["fallback_mode"] = "fix-master-pass-or-preview-edge"
    voice_consistency.setdefault("emotion_variance", "low")
    voice_consistency.setdefault("pace_variance", "low")
    voice_consistency.setdefault("breath_variance", "low")
    voice_consistency.setdefault("ai_voice_failure_routes_to", ["narration-polisher", "production-engineer"])
    voice_consistency.setdefault("do_not_fix_ai_voice_by_volume_only", True)

    acceptance = project.setdefault("acceptance", {})
    acceptance.setdefault("reviewer", "acceptance-reviewer")
    must_pass = acceptance.setdefault("must_pass", _copy(DEFAULT_ACCEPTANCE_GATES))
    if isinstance(must_pass, list):
        for gate in DEFAULT_ACCEPTANCE_GATES:
            if gate not in must_pass:
                must_pass.append(gate)
    acceptance.setdefault("fail_action", "route_back_to_owner_and_regen")
    acceptance.setdefault("screenshot_review_required", True)
    acceptance.setdefault("screenshot_review_minimum", "many_actual_video_screenshots_or_remotion_frame_samples")
    acceptance.setdefault("remotion_review_required", True)
    acceptance.pop("legacy_markup_review_required", None)
    acceptance.setdefault("content_authenticity_review_required", True)

    settings = project.setdefault("voice_settings", {})
    settings.pop("elevenlabs", None)
    edge = settings.setdefault("edge_preview", {})
    edge.setdefault("voice", "zh-CN-XiaoxiaoNeural")
    edge.setdefault("rate", "+2%")
    edge.setdefault("pitch", "+0Hz")

    local_qwen = settings.setdefault("local_qwen", {})
    local_qwen.setdefault("enabled", True)
    local_qwen.setdefault("profile", "")
    local_qwen.setdefault("speaker", "")
    local_qwen.setdefault("language", "Chinese")
    local_qwen.setdefault("instruct", LOCAL_QWEN_BASE_INSTRUCT)
    local_qwen.setdefault("model_dir", str(DEFAULT_LOCAL_QWEN_MODEL))
    local_qwen.setdefault("helper_script", str(DEFAULT_LOCAL_QWEN_HELPER))
    local_qwen.setdefault("python_executable", str(DEFAULT_LOCAL_QWEN_PYTHON))
    local_qwen.setdefault("format", "wav")
    local_qwen.setdefault("attn_implementation", "sdpa")
    local_qwen.setdefault("dtype", "bfloat16")
    local_qwen.setdefault("long_form_supported", True)
    local_qwen.setdefault("target_cjk_chars_per_minute", None)
    local_qwen.setdefault("acceptable_cjk_chars_per_minute_min", None)
    local_qwen.setdefault("acceptable_cjk_chars_per_minute_max", None)
    local_qwen.setdefault("pace_reference", "content-derived; set per episode after narration and A/B listening")
    local_qwen.setdefault("full_audio_review_required", True)
    local_qwen.setdefault("synthesis_timeout_sec", 900)
    local_qwen.setdefault("status_manifest", "voice_jobs/qwen_master_status.json")
    local_qwen.pop("must_pass_opening_chinese_review_sec", None)
    local_qwen.setdefault("trim_silence_ms", 18)
    local_qwen.setdefault("fade_ms", 12)

    return project


def build_project_data(topic: str, slug: str, voice_provider: str = "local-qwen") -> dict:
    project = {
        "topic": topic,
        "slug": slug,
        "output_name": f"{slug}.mp4",
        "audience": "聪明但可能带着错误直觉的 B 站科普观众。",
    }
    return apply_project_defaults(project, voice_provider=voice_provider)


def build_problem_contract_data(topic: str) -> dict:
    return {
        "version": "v1",
        "topic": topic,
        "status": "needs_problem_contract",
        "next_owner": "content-strategist",
        "root_question": f"待定义：这期关于 {topic} 真正要解决的唯一主问题。",
        "why_this_question_matters": "待定义：为什么观众现在值得看这个问题。",
        "false_easy_answer": "待定义：观众或普通内容最容易给出的浅答案。",
        "why_it_is_hard": "待定义：这个问题真正难在什么隐藏变量、尺度、证据或权衡。",
        "difficulty_source": "to-be-selected",
        "what_would_change_the_viewer_judgment": "待定义：看完后观众哪一个判断会被改变。",
        "answer_shape": "to-be-selected",
        "primary_evidence_carrier": "to-be-selected",
        "supporting_evidence_carrier": "to-be-selected",
        "sub_questions": [],
        "non_questions": [],
        "minimum_satisfying_answer": "待定义：少于什么就不算真正回答了问题。",
    }


def build_audience_contract_data(topic: str) -> dict:
    return {
        "version": "v1",
        "topic": topic,
        "status": "needs_audience_contract",
        "next_owner": "content-strategist",
        "viewer_baseline": "待定义：普通 B 站用户已经知道什么。",
        "likely_misreadings": [],
        "term_budget": {
            "max_new_terms_per_minute": 2,
            "must_define_before_use": True,
        },
        "must_define_terms": [],
        "dangerous_intuitions": [],
        "allowed_context_level": "plain-language-first",
        "plain_language_targets": [
            "先用生活直觉或可见关系解释，再给术语。",
            "每个抽象判断都要落到可观察对象、关系或代价上。",
        ],
    }


def build_opening_contract_data(topic: str) -> dict:
    return {
        "version": "v1",
        "topic": topic,
        "status": "needs_opening_contract",
        "next_owner": "content-strategist",
        "false_intuition": "待定义：观众最自然但不够准确的直觉。",
        "why_it_feels_plausible": "待定义：这个直觉为什么看起来合理。",
        "where_it_breaks": "待定义：它在哪个条件、尺度、证据或边界上失效。",
        "opening_question": "待定义：开头承诺要解决的具体问题。",
        "thesis": "待定义：这期会交付的更强看法。",
        "route_map": [],
        "promised_answer": "待定义：开头承诺不会回避的答案。",
    }


def build_outline_plan_data(topic: str) -> dict:
    return {
        "version": "v3",
        "topic": topic,
        "outline_status": "needs_outline",
        "next_owner": "content-strategist",
        "based_on_problem_contract": "content/problem_contract.json",
        "based_on_audience_contract": "content/audience_contract.json",
        "based_on_opening_contract": "content/opening_contract.json",
        "audience_problem": f"待定义：这期关于 {topic}，观众最容易卡住的误解是什么。",
        "audience_baseline": "待定义：普通 B 站用户理解这期需要的起点。",
        "term_budget": {"max_new_terms_per_minute": 2, "must_define_before_use": True},
        "opening_contract": "content/opening_contract.json",
        "episode_thesis": f"待定义：这期关于 {topic} 的核心命题是什么。",
        "episode_scope": "待定义：这期需要覆盖到什么范围、边界或重点。",
        "story_shape": "to-be-decided",
        "pacing_strategy": "to-be-decided",
        "coverage_contract": {
            "must_answer": [],
            "what_not_to_overclaim": [],
            "question_policy": "content-decides",
        },
        "open_questions": [],
        "beats": [],
    }


def build_meaning_contract_data(topic: str) -> dict:
    return {
        "version": "v1",
        "topic": topic,
        "status": "needs_meaning_contract",
        "next_owner": "content-strategist",
        "viewer_before": "待定义：观众看这期之前通常卡在哪里。",
        "viewer_after": "待定义：观众看完后会多一种什么判断方式或行动能力。",
        "core_judgment": "待定义：这期最终要交给观众的核心判断。",
        "why_watch_now": "待定义：为什么这个主题现在值得看。",
        "explainer_mode": "to-be-selected",
        "domain_type": "to-be-selected",
        "target_misunderstandings": [],
        "scale_jumps": [],
        "representation_decisions": [],
        "must_not_be": [
            "知识点堆叠",
            "只解释名词",
            "为了显得完整而扩写无关内容",
            "用好看的图冒充事实",
        ],
        "beats": [],
    }


def build_depth_contract_data(topic: str) -> dict:
    return {
        "version": "v1",
        "topic": topic,
        "status": "needs_depth",
        "next_owner": "content-strategist",
        "based_on_outline": "content/outline_plan.json",
        "based_on_problem_contract": "content/problem_contract.json",
        "episode_depth_goal": {
            "context_note": "待定义：这期与上下文、背景或使用场景的关系。",
            "confusion_knot": "待定义：这期最容易长期讲混的核心结在哪里。",
            "resolution_note": "待定义：这期最终要收束到什么理解或结论。",
        },
        "beats": [],
        "routing": {
            "needs_outline_rework": [],
            "ready_for_detail": [],
        },
    }


def build_detail_weave_data() -> dict:
    return {
        "version": "v1",
        "detail_status": "needs_detail",
        "next_owner": "script-writer",
        "source_contracts": {
            "problem_contract": "content/problem_contract.json",
            "outline_plan": "content/outline_plan.json",
            "depth_contract": "content/depth_contract.json",
            "evidence_map": "content/evidence_map.json",
        },
        "locks": {
            "coverage_shape_locked": True,
            "beat_order_locked": True,
            "claims_locked": True,
        },
        "beats": [],
        "sources": [],
        "deferred_details": [],
    }


def build_evidence_map_data(topic: str) -> dict:
    return {
        "version": "v1",
        "topic": topic,
        "status": "needs_evidence_map",
        "next_owner": "script-writer",
        "claims": [],
        "source_refs": [],
        "known_unknowns": [],
        "disagreement_notes": [],
        "deferred_but_important_questions": [],
    }


def build_script_draft_data() -> dict:
    return {
        "version": "v1",
        "status": "needs_script_draft",
        "next_owner": "script-writer",
        "source_contracts": {
            "problem_contract": "content/problem_contract.json",
            "audience_contract": "content/audience_contract.json",
            "opening_contract": "content/opening_contract.json",
            "meaning_contract": "content/meaning_contract.json",
            "outline_plan": "content/outline_plan.json",
            "depth_contract": "content/depth_contract.json",
            "detail_weave": "content/detail_weave.json",
            "evidence_map": "content/evidence_map.json",
        },
        "constraints": {
            "beat_order_locked": True,
            "no_new_facts_without_evidence_map": True,
            "plain_bilibili_audience_required": True,
        },
        "beats": [],
    }


def build_narration_polish_data() -> dict:
    return {
        "version": "v2",
        "status": "needs_narration_polish",
        "next_owner": "narration-polisher",
        "source_contracts": {
            "script_draft": "content/script_draft.json",
            "evidence_map": "content/evidence_map.json",
        },
        "constraints": {
            "beat_order_locked": True,
            "resolved_claim_locked": True,
            "no_new_facts_without_source": True,
            "spoken_chinese_required": True,
            "plain_bilibili_audience_required": True,
            "must_rewrite_detected_gpt_cliches": True,
        },
        "voice_contract_template": {
            "id": DEFAULT_VOICE_CONTRACT_ID,
            "style_reference": "to_be_derived_from_this_episode",
            "tone": "由本期主题、受众、证据和标题承诺决定；不得套固定人设或固定参考风格。",
            "sentence_policy": "自然可口播，主语清楚；先讲观众要跟踪的关系，再给术语。",
        },
        "optional_dialogue_mode": _copy(DEFAULT_DIALOGUE_SCIENCE_SCHEMA),
        "style_checks_required": _copy(DEFAULT_NARRATION_STYLE_GATES),
        "gpt_cliche_patterns": _copy(DEFAULT_GPT_CLICHE_PATTERNS),
        "beats": [],
        "global_avoid": [
            "营销腔",
            "为了显得聪明而堆术语",
            "一句里塞太多转折",
            "像模型解释模型一样的自我指涉",
            "不是...而是... 模板反转",
            "你可能以为...其实... 模板反转",
            "这背后的关键是... 空泛承接",
            "假悬念",
            "翻译腔",
            "过度排比",
        ],
    }


def build_style_contract_data() -> dict:
    return {
        "version": "v1",
        "status": "active",
        "prompt_mode": "style-not-template",
        "theme": DEFAULT_VISUAL_THEME,
        "render_engine": DEFAULT_RENDER_ENGINE,
        "remotion_dir": DEFAULT_REMOTION_DIR,
        "remotion_composition_id": DEFAULT_REMOTION_COMPOSITION_ID,
        "frontend_design_skill": DEFAULT_FRONTEND_DESIGN_SKILL,
        "imagegen_owner": "visual-architect",
        "imagegen_model_preference": "gpt-image-2 via imagegen skill for production bitmap bases and asset-source material",
        "imagegen_playbook": "references/imagegen-2-visual-playbook.md",
        "imagegen_scope": ["visual_design_assets", "asset_source_cutouts", "asset_source_textures", "asset_source_backgrounds", "exploded_diagrams", "mechanism_diagrams", "animation_assets", "cover"],
        "imagegen_asset_jobs": _copy(DEFAULT_IMAGEGEN_ASSET_JOBS),
        "visual_ownership_modes": _copy(DEFAULT_VISUAL_OWNERSHIP_MODES),
        "technology_escalation_policy": _copy(DEFAULT_TECH_ESCALATION_POLICY),
        "design_authority": "Choose one visual owner per scene. Use imagegen for final semantic visuals only when it owns the scene, or as asset source for sidecar/code-owned scenes. Use Remotion for composition, subtitles, audio mounting, timeline, and final rendering. Visual language is generated per episode.",
        "visual_language": "content-derived",
        "style_prompt_pack": DEFAULT_STYLE_PROMPT_PACK,
        "style_invariants": _copy(DEFAULT_STYLE_INVARIANTS),
        "style_avoid": _copy(DEFAULT_STYLE_AVOID),
        "material_usage_rules": _copy(DEFAULT_MATERIAL_USAGE_RULES),
        "contextual_ui_risks": _copy(DEFAULT_CONTEXTUAL_UI_RISKS),
        "shot_compilation_rule": "derive_visual_language_and_layout_from_current_content",
        "shot_prompt_layers": {
            "content_plane": "the main visual claim or evidence the viewer must understand",
            "support_plane": "labels, measures, context, or source anchors that clarify the main claim",
            "visual_event_plane": "reviewable reveals, source frames, sidecar frames, keyframes, camera samples, or state changes synced to narration when the scene needs motion",
        },
        "design_workflow_rule": "When style_contract and shot_intents are already clear, continue without pausing for user confirmation; record design decisions in Remotion code comments or project notes.",
        "remotion_foundation_rule": "Remotion is the final assembly/render path for scenes, subtitles, audio, timeline, and final video. Sidecar renders are imported as assets. Legacy slides and scaffold diagrams are not production paths.",
    }


def build_shot_intents_data(topic: str) -> dict:
    return {
        "version": "v1",
        "topic": topic,
        "status": "needs_shot_intents",
        "next_owner": "visual-architect",
        "style_contract_ref": "content/style_contract.json",
        "representation_options": ["imagegen", "hybrid", "animation", "real-screenshot", "latex-source", "composition"],
        "visual_ownership_mode_options": list(DEFAULT_VISUAL_OWNERSHIP_MODES.keys()),
        "visual_ownership_mode_definitions": _copy(DEFAULT_VISUAL_OWNERSHIP_MODES),
        "technology_escalation_policy": _copy(DEFAULT_TECH_ESCALATION_POLICY),
        "default_representation_rule": "Choose one visual owner per scene before using imagegen or sidecar code. Imagegen-owned scenes can direct-render semantic plates, diagrams, mechanisms, labels, and formulas; sidecar-owned scenes use imagegen only as asset source. Remotion assembles timing, reveals, masks, highlights, subtitles, and transitions. Camera pan/zoom alone is not semantic animation.",
        "motion_strategy_guide": _copy(DEFAULT_MOTION_STRATEGY_GUIDE),
        "planning_prompts_to_consider": [
            "what should the viewer notice or change their mind about in this beat?",
            "which visual owner carries the subject semantics: imagegen, sidecar/code, real evidence, or a declared hybrid?",
            "which 2D/3D/data/image/video path best makes the hidden relation visible?",
            "what visual source or render artifact can be inspected next week?",
            "what sample evidence proves the visual changed with the narration or evidence reveal?",
            "what labels, formulas, numbers, or truth labels must be checked by visual QA?",
        ],
        "sync_evidence_examples": [
            "state_before/state_mid/state_after for continuous variable animation",
            "setup/reveal/result frames for mechanism or proof reveal",
            "wide/detail/proof frames for real evidence or screenshot scenes",
            "camera path samples for 3D scenes",
            "data frame sequence manifest for scientific Python plots",
            "sidecar render report plus sample frames for Manim/Motion Canvas/Blender/Three.js",
        ],
        "beats": [],
    }


def build_visual_asset_plan_data(topic: str) -> dict:
    return {
        "version": "v1",
        "topic": topic,
        "status": "needs_visual_asset_plan",
        "next_owner": "visual-architect",
        "source_contracts": {
            "meaning_contract": "content/meaning_contract.json",
            "style_contract": "content/style_contract.json",
            "shot_intents": "content/shot_intents.json",
        },
        "visual_benchmark": {
            "reference_family": "",
            "borrowed_pattern": "",
            "not_to_copy": [],
            "evidence_carrier": "",
            "qa_risk": [],
            "notes": "Optional inspiration only; do not copy a creator, brand, palette, composition, or fixed transition.",
        },
        "technology_spike": {
            "required_before_new_visual_system": True,
            "matrix_ref": "references/animation-technology-spike-2026-05-05.md",
            "visualization_technology_paths": _copy(DEFAULT_VISUALIZATION_TECH_PATHS),
            "routes_to_compare": [
                "remotion_final_composition",
                "manim_python_math_animation",
                "motion_canvas_timeline_animation",
                "threejs_webgl_3d_scene",
                "blender_3d_modeling_or_physics",
                "scientific_python_data_or_simulation_frames",
                "imagegen_keyframes_remotion_motion_shell",
                "ai_video_generation_for_limited_dynamic_shots",
                "rive_lottie_or_gsap_vector_motion",
            ],
            "decision_axes": [
                "sentence_sync",
                "controllability",
                "reuse_automation",
                "bilibili_science_fit",
                "variable_mechanism_causal_chain_fit",
                "visual_qa_observability",
                "local_cost_render_time_failure_rate_maintenance",
            ],
            "default_choice": "visual_owner_per_scene + remotion_final_assembly",
            "technology_escalation_policy": _copy(DEFAULT_TECH_ESCALATION_POLICY),
        },
        "key_visual": {
            "main_object": "",
            "visual_question": "",
            "thumbnail_promise": "",
            "cover_text_candidates": [],
            "base_visual_prompt": "",
            "reuse_plan": {"opening": "", "chapter_bumpers": "", "ending": ""},
            "mobile_readability_check": "pending",
        },
        "asset_jobs": [],
        "scene_visual_ownership_policy": _copy(DEFAULT_VISUAL_OWNERSHIP_MODES),
        "technology_escalation_policy": _copy(DEFAULT_TECH_ESCALATION_POLICY),
        "asset_rules": {
            "imagegen_model_preference": "gpt-image-2 via imagegen skill for production bitmap bases and asset-source material",
            "body_visual_source_publish_gate": "Cover-only imagegen is a fail. Publish requires body semantic scenes to have an imagegen asset source/final image, sidecar render, real screenshot/video frame, or other reviewable visual source, with asset_jobs provenance and visual QA confirmation.",
            "imagegen_allowed_for": [
                "base illustration",
                "asset source cutout",
                "asset source texture",
                "asset source background",
                "asset source part",
                "style keyframe",
                "flowchart final image",
                "process map final image",
                "system map final image",
                "annotated schematic",
                "exploded view",
                "mechanism diagram background",
                "concept visual",
                "storyboard keyframe",
                "animation texture or key visual",
                "bilibili cover",
                "exact Chinese text",
                "formulas",
                "code snippets",
                "labels",
                "numbers",
                "source marks",
                "UI states",
            ],
            "imagegen_direct_render_only_when_imagegen_owns_scene": [
                "Chinese text",
                "formulas",
                "code",
                "labels",
                "numbers",
                "source marks",
                "UI states",
                "semantic flowcharts",
                "mechanism diagrams",
                "process maps",
                "system maps",
                "engineering cutaways",
                "storyboard keyframes",
            ],
            "imagegen_asset_source_only_when_sidecar_owns_scene": [
                "cutouts",
                "textures",
                "backgrounds",
                "materials",
                "object parts",
                "style keyframes",
                "decorative motion plates",
            ],
            "remotion_shell_only_for": ["crop", "timing", "subtitle", "audio", "transition", "mask", "highlight", "composition"],
            "truth_labels": ["exact", "schematic", "metaphor", "not-to-scale", "exaggerated-for-visibility"],
            "asset_job_types": _copy(DEFAULT_IMAGEGEN_ASSET_JOBS),
            "default_stack": ["visual_ownership_decision", "body_visual_source_provenance", "visual_qa", "regenerate_or_rebuild_if_owner_output_fails"],
            "regeneration_policy": "If imagegen-owned Chinese text, formulas, code, labels, numbers, sources, UI states, flow direction, phase order, or component relation are wrong, regenerate the image. If a sidecar/code-owned scene is weak, rebuild the sidecar/code output rather than patching it in the composition layer.",
            "imagegen_base_plus_remotion_variables": "If an imagegen bitmap is only a backdrop while Remotion variables carry the actual explanation, visual QA must fail the scene.",
            "do_not_use_imagegen_for": ["fake UI passed off as real", "fake measurements", "fake source evidence", "unverified data"],
        },
        "animation_plan": {
            "required_when_story_turn_in": ["contradiction", "mechanism_model", "proof_anchor"],
            "motion_strategy_guide": _copy(DEFAULT_MOTION_STRATEGY_GUIDE),
            "cognitive_modes": ["content_derived"],
            "cognitive_operations": ["introduce_variable", "transform_state", "refute_model", "reveal_path", "compare_boundary", "summarize_rule", "inspect_evidence", "move_camera_through_space", "compare_samples"],
            "motion_verbs": _copy(DEFAULT_SEMANTIC_MOTION_VERBS),
            "static_card_rule": "mechanism_model, contradiction, and proof_anchor beats cannot be static-card-only; choose a motion strategy that visibly changes the viewer's tracked variable, causal model, evidence confidence, or boundary judgment.",
            "imagegen_plate_rule": "imagegen may supply final semantic plates when it owns the scene, or clean asset-source plates/keyframes when sidecar/code owns the scene. Pan/zoom alone fails.",
            "sidecar_preference_rule": "Use Manim/Motion Canvas for formula/geometry/state-space/continuous-variable scenes; use Blender/Three.js for spatial, mechanical, camera, rigid-body, or physical state scenes; use Matplotlib/PyVista/scientific Python for data, trajectories, vector fields, meshes, point clouds, or simulation frames.",
            "sample_evidence_rule": "Use before/mid/after only when it fits the visual idea. Other valid evidence includes setup/reveal/result, wide/detail/proof, camera path samples, data-frame manifests, or sidecar render reports with representative frames.",
            "sync_artifacts_required": [
                "spoken_triggers",
                "motion_events",
                "voice_timing_manifest",
                "remotion/input-props.json",
                "remotion_frames/*.png or sidecar sample frames proving semantic change",
            ],
            "audio_visual_sync_gates": _copy(DEFAULT_AUDIO_VISUAL_SYNC_GATES),
            "bad_animation_blockers": _copy(DEFAULT_BAD_ANIMATION_BLOCKERS),
            "event_schema": {
                "motion_events": ["t_start", "t_end", "target", "verb", "from", "to", "easing", "reason"],
                "arrow_events": ["semantic_type", "from", "to", "appears_on", "disappears_on", "moves_with"],
                "whiteboard_events": ["draw", "erase", "cross_out", "annotate", "box", "number"],
                "mechanism_layer_events": ["cutaway", "flow", "pulse", "pressure_zone", "zoom_in", "loop_cycle"],
                "spoken_triggers": ["spoken_phrase", "visual_event_ref"],
            },
        },
        "assets": [],
    }


def build_segments_data() -> list[dict]:
    return []


def build_screenshot_plan_data(topic: str) -> dict:
    return {
        "version": "v1",
        "topic": topic,
        "status": "needs_screenshot_plan",
        "next_owner": "production-engineer",
        "required_samples": ["opening", "middle", "ending", "dense-information", "all-formula-scenes", "all-real-screenshot-scenes"],
        "minimum_interval_seconds": 10,
        "manifest_path": "content/screenshot_manifest.json",
        "frame_samples": [],
        "samples": [],
    }


def build_visual_qa_report_data(topic: str) -> dict:
    return {
        "version": "v1",
        "topic": topic,
        "status": "needs_visual_qa",
        "next_owner": "visual-qa-fixer",
        "source_artifacts": {
            "remotion_code": "remotion/src/**/*",
            "frame_samples": "remotion_frames/*.png",
            "remotion_props": "remotion/input-props.json",
            "segments": "content/segments.json",
            "shot_intents": "content/shot_intents.json",
            "visual_asset_plan": "content/visual_asset_plan.json",
            "cover": "publish/cover.png",
            "cover_prompt": "publish/cover_prompt.md",
        },
        "must_check": [
            "remotion_frame_pixels",
            "cover_pixels",
            "motion_strategy_is_content_derived",
            "visual_ownership_mode_declared",
            "imagegen_owner_and_motion_owner_not_conflicting",
            "imagegen_base_plus_remotion_variables_absent",
            "sidecar_considered_for_formula_geometry_state_space_or_3d_mechanism",
            "motion_verb_visible",
            "static_card_only_false_for_mechanism_contradiction_and_proof_anchor",
            "semantic_sample_frames_or_equivalent_evidence",
            "tracked_variable_visible",
            "animation_sequence_matches_narration",
            "semantic_motion_events_visible",
            "spoken_trigger_to_visual_event_sync",
            "voice_timing_manifest_matches_motion_events",
            "audio_cue_to_frame_sample_alignment",
            "push_only_pan_zoom_only_absent",
            "camera_motion_not_counted_as_semantic_motion",
            "subtitles_off_causal_chain_still_visible",
            "exact_chinese_text",
            "mojibake_or_question_marks",
            "missing_characters",
            "text_overlap_or_clipping",
            "white_bars_or_bad_crop",
            "wrong_or_stale_cover_file",
            "unreadable_labels_or_formulas",
            "thumbnail_mobile_legibility",
            "body_visual_source_presence_and_provenance",
            "cover_only_imagegen_false_positive",
            "imagegen_text_exactness",
            "imagegen_formula_code_label_exactness",
            "imagegen_flow_direction_and_phase_order_exactness",
            "semantic_diagram_correctness",
            "visual_ownership_conflict_absent",
            "source_claim_traceable",
            "same_layout_repetition_count",
            "consecutive_static_card_count",
        ],
        "fix_permissions": [
            "edit_final_composition_code",
            "edit_or_regenerate_visual_assets",
            "rerun_imagegen_for_cover_or_assets",
            "regenerate_imagegen_until_text_symbols_and_labels_pass",
            "replace_conflicting_semantic_layer",
            "regenerate_clean_imagegen_asset_source",
            "add_or_fix_layer_manifest",
            "rebuild_or_escalate_to_manim_blender_threejs_motion_canvas",
            "rerender_remotion_frame_samples_after_fixes",
        ],
        "constraints": {
            "do_not_change_facts_or_narration": True,
            "must_inspect_rendered_pixels_not_source_only": True,
            "blocking_findings_must_be_fixed_before_production": True,
            "body_visual_sources_required_for_semantic_scenes": True,
            "imagegen_base_plus_remotion_variables_allowed_in_publish": False,
            "semantic_motion_required_for_explainer_scenes": True,
            "pan_zoom_only_is_publish_blocker": True,
            "visual_ownership_conflicts_must_be_fixed_not_only_reported": True,
        },
        "body_visual_sources_required": True,
        "body_visual_sources_present": False,
        "imagegen_body_assets_required": False,
        "imagegen_body_assets_present": False,
        "imagegen_base_plus_remotion_variables_allowed_in_publish": False,
        "visual_ownership_conflicts_absent": None,
        "imagegen_base_plus_remotion_variables_absent": None,
        "sidecar_escalation_reviewed": None,
        "semantic_motion_required": True,
        "semantic_motion_present": False,
        "semantic_sample_evidence_present": False,
        "push_only_animation_present": None,
        "voice_timing_manifest_checked": False,
        "audio_visual_sync_verified": False,
        "per_scene_motion_checks": [],
        "spoken_trigger_sync_checks": [],
        "remotion_props_contract_checked": False,
        "static_card_fake_animation_absent": None,
        "only_pan_zoom_absent": None,
        "animation_samples_checked": [],
        "asset_jobs_checked": [],
        "visual_ownership_checks": [],
        "visual_ownership_fixes": [],
        "checks": [],
        "motion_checks": [],
        "fixes_applied": [],
        "unresolved_blockers": [],
        "go_no_go": "pending",
    }


def build_acceptance_report_data(topic: str) -> dict:
    return {
        "version": "v1",
        "topic": topic,
        "status": "needs_acceptance_review",
        "next_owner": "acceptance-reviewer",
        "source_contracts": {
            "meaning_contract": "content/meaning_contract.json",
            "visual_asset_plan": "content/visual_asset_plan.json",
            "screenshot_plan": "content/screenshot_plan.json",
            "visual_qa_report": "content/visual_qa_report.json",
            "narration_polish": "content/narration_polish.json",
            "segments": "content/segments.json",
            "voice_status": "voice_jobs/qwen_master_status.json",
        },
        "must_pass": _copy(DEFAULT_ACCEPTANCE_GATES),
        "voice_must_pass": _copy(DEFAULT_VOICE_HUMAN_REVIEW_GATES),
        "sync_must_pass": _copy(DEFAULT_AUDIO_VISUAL_SYNC_GATES),
        "gate_results": [],
        "narration_style_review": {
            "status": "pending",
            "gpt_cliche_absent": None,
            "voice_contract_fit": None,
            "blocking_hits": [],
        },
        "voice_naturalness_review": {
            "status": "pending",
            "ai_voice_undetectable": None,
            "ab_audition_passed": None,
            "full_audio_listened": None,
            "recovery_loop_completed": None,
        },
        "motion_sync_review": {
            "status": "pending",
            "spoken_trigger_motion_sync": None,
            "state_triplets_verified": None,
            "remotion_props_carry_motion_contracts": None,
        },
        "findings": [],
        "go_no_go": "pending",
    }


def build_cover_prompt(topic: str) -> str:
    return (
        "# B 站封面提示词\n\n"
        f"- 当前选题：{topic}\n"
        f"- 默认输出：`{DEFAULT_BILIBILI_COVER_PATH}`\n"
        "- 推荐时机：本地 QA 通过、标题候选锁定之后，执行 `prepare_publish_job.py` 之前\n"
        "- 默认 owner：`visual-architect`\n"
        "- 默认策略：`visual-architect` 根据本期内容、标题候选、受众和视觉资产计划临场写 imagegen prompt；不得复用固定封面模板、固定配色或固定构图\n"
        "- QA：`visual-qa-fixer` 负责逐字看图，不对就重生\n"
        "- 发布到 B 站前必须准备好这张封面\n\n"
        "请在生成前把本期专用 prompt 写在这里；不要保留占位模板。\n"
    )


def build_publish_notes(topic: str) -> str:
    return (
        f"# 发布备注\n\n"
        f"- 标题候选：\n"
        f"- 简介要点：\n"
        f"- 标签：\n"
        f"- 封面主标题/钩子：\n"
        f"- 封面必须保留的识别元素：\n"
        f"- 封面文件：{DEFAULT_BILIBILI_COVER_PATH}\n"
        f"- 上传浏览器：Microsoft Edge 正式版（不是 Edge Dev）\n"
        f"- 额外说明：\n\n"
        f"# 流程提醒\n\n"
        f"- 内容默认走 content-strategist -> script-writer -> narration-polisher 三段串行\n"
        f"- 主 agent 是 coordinator，只负责统筹、简单命令、合并和最终决策；内容、视觉、音频、装配和验收都交给 subagent\n"
        f"- subagent 默认优先用原生 spawn_agent；不可用时再尝试已配置的 OpenSpace 或 codex exec 子进程，全部不可用才生成任务包并报告 blocker\n"
        f"- script-writer 先生成 content/script_draft.json；narration-polisher 再按本期 voice/narration contract 去掉 GPT 模板腔、翻译腔、书面腔、假悬念和空泛转折，不改主线判断\n"
        f"- 可选双人提问式科普必须让提问者承担疑惑/误解/追问，解释者承担建模/纠偏/推进；不能写空转捧哏\n"
        f"- scene 编译默认走 style contract -> shot intent -> visual ownership -> Remotion final assembly；不复用固定 Remotion 场景模板\n"
        f"- visual-architect 在 visual_asset_plan 内记录本期视觉策略、可选灵感来源和 key visual；不复制任何固定画风、配色、构图或转场\n"
        f"- 不预建默认 Video.tsx 画面壳；先锁内容与 shot intent，再生成对应最终编排代码和视觉资产\n"
        f"- 风格由本期内容生成；每个 scene 先声明 imagegen / sidecar / real evidence 谁拥有主体语义\n"
        f"- visual-architect 可调用 imagegen 生成视觉设计、流程图、系统图、爆炸图、机制图、asset source、动画关键帧和 B 站封面\n"
        f"- imagegen 拥有 scene 时负责高质量终图；sidecar/code 拥有 scene 时 imagegen 只做 asset source；visual-qa-fixer 逐字/逐项核对，不对就重生或重做 owner 输出\n"
        f"- 机制/冲突/证明场景不得只是静态卡片；必须根据本期概念选择能体现变量、因果、证据或边界变化的 motion strategy\n"
        f"- visual-qa-fixer 必须读取实际 Remotion frame samples 和封面图，发现错字、缺字、乱码、重叠、白边、坏裁切或过期封面就重生图片或修 Remotion 代码并重渲染\n"
        f"- production-engineer 负责配音生成和视频装配：先做开头/高密度中段/结尾短样 A/B，锁定后直接生成整条视频长度的单一 audio/master.wav，不拼接短样或 scene clips\n"
        f"- 如果听起来像 AI 配音、播音员或客服腔，必须回 narration-polisher 改 tts_text/分句/停顿，再回 production-engineer 改 instruct/A-B 重生；不能只靠调音量或后期通过\n"
        f"- 中文语速由本期内容、声线和 A/B 听感决定；时长不匹配但内容和 QA 通过时不阻塞发布\n"
        f"- acceptance-reviewer 必须看多张实际截图、读 Remotion 代码和内容合同，并完整听完 master 音频\n"
        f"- 封面默认在本地 QA 通过且标题锁定后由 visual-architect 生成，再由 visual-qa-fixer 看图修正；输出到 `{DEFAULT_BILIBILI_COVER_PATH}`\n"
        f"- 最终交给 UI worker 上传 B 站时，默认打开已登录的 Microsoft Edge 正式版，不要用 Edge Dev\n"
    )
