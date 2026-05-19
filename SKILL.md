---
name: video-maker
description: End-to-end B 站视频制作主 skill。用于起项目、内容研究、成稿润色、imagegen 视觉/动画资产、Remotion 编排、本地 Qwen3-TTS 配音、本地 QA、封面与发布交付。
---

# Video Maker

主 agent 永远是 `coordinator`：只做统筹、命令、任务包、合并和 go/no-go；内容、视觉、配音、装配、验收都交给 subagent。全局 `AGENTS.md` 已授权本 skill 实际使用 subagents；当前环境同时活跃 subagents 上限为 6。发布阶段如需 `publish-ui-worker`，先关闭或等待一个已完成核心 subagent。

真实 B 站上传、稿件删除、稿件编辑或网页发布，优先用 `browser-harness` 连接已登录 Edge；只有 CDP 不能处理文件选择器、拖拽、验证码、系统弹窗或登录态时，才 fallback 到 `desktop-control-for-windows` 单一 UI worker。

## Commands

```powershell
$skillRoot = "C:\Users\Clr\.codex\skills\video-maker"
$python = "C:\Users\Clr\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"

# 新项目
& $python "$skillRoot\scripts\bootstrap_project.py" `
  --root "C:\Users\Clr\Desktop\Video Maker\bilibili projects\my-video-maker-project" `
  --topic "desktop-control-for-windows" `
  --slug "desktop-control-for-windows-bilibili"

# 旧项目升级
& $python "$skillRoot\scripts\upgrade_project.py" `
  --root "C:\Users\Clr\Desktop\Video Maker\bilibili projects\my-video-maker-project"

# 环境检查
& $python "$skillRoot\scripts\doctor.py"
& $python "$skillRoot\scripts\delegation_doctor.py"

# 本地链路。注意：这会在 master 生成前要求 Qwen A/B 已 passed。
& "C:\Users\Clr\Desktop\Video Maker\bilibili projects\my-video-maker-project\scripts\render_all.ps1" `
  -Root "C:\Users\Clr\Desktop\Video Maker\bilibili projects\my-video-maker-project"
```

## Context Loading

默认只读本文件、`references/artifact-contract.md` 和 `references/agent-orchestration.md` 中当前角色相关段落。不要一次性加载全部 reference。

按需读取：

- 内容：`references/science-explainer-principles.md`、`references/bilibili-tech-explainer-workflow.md`
- 视觉/动画：`references/explainer-visual-asset-rules.md`、`references/imagegen-2-visual-playbook.md`、`references/animation-technology-spike-2026-05-05.md`、`references/audio-visual-sync-contract.md`
- 声音：`references/narration-polisher.md`、`references/narration-persona-and-gpt-tone.md`、`references/chinese-voice-rules.md`、`references/voice-naturalness-ab-qa.md`
- 验收：`references/video-acceptance-rubric.md`

## Workflow

1. `content-strategist` 锁定问题、观众、开头、意义、结构、深度、细节和证据合同。
2. `script-writer` 只根据已锁合同写 `content/script_draft.json`。
3. `narration-polisher` 去掉 AI 味、翻译腔和书面腔，不新增事实。
4. `coordinator` 整理任务包和 handoff，最后只把已批准的内容/视觉/音频合同合并成 `segments`；不亲自写长文案、视觉语言或镜头实现。
5. `visual-architect` 根据本期内容生成 `style_contract`、`shot_intents`、视觉语言、imagegen/sidecar 资产计划、最终编排代码和封面。
6. `visual-qa-fixer` 看实际像素，修轻量视觉 bug；若需要更换视觉 owner 或技术路线，打回 `visual-architect` 重做。
7. `production-engineer` 负责 Qwen A/B、feasibility、master track、Remotion props、时间轴、音频挂载、渲染和导出。
8. `acceptance-reviewer` 独立看截图、代码、内容合同和完整音频；失败按 owner 打回。

完整 artifact 契约以 `references/artifact-contract.md` 为准；主文件不再重复长清单。

## Hard Gates

- 内容入口是问题驱动合同，不是 `segments.json`。先锁 `root_question`、`false_easy_answer`、`why_it_is_hard`、`answer_shape`、`primary_evidence_carrier`。
- 每个核心 claim 必须进入 `evidence_map`，至少有 `support_type`、`confidence_level`、`proof_anchor`、`source_refs`、`overclaim_boundary`。
- Remotion 是最终装配和渲染路径，但不提供固定视觉模板。新项目不生成默认 `remotion/src/Video.tsx` 或 `styles.css`；`visual-architect` 必须根据当期内容生成最终编排代码。
- 不允许固定品牌、固定配色、固定封面 prompt、固定参考对象、固定页面骨架或固定声线成为默认值。所有创意选择必须来自本期内容合同、受众、证据、视觉目标和 A/B 结果。
- 每个 scene 先声明 `visual_ownership_mode`：`imagegen_owned_scene`、`code_or_sidecar_owned_scene` 或 `layered_hybrid_scene`。同一个公式、箭头、标签、变量、流程或机制只能有一个视觉 owner。
- 正文解释场景必须有可追溯主体视觉来源：`assets/imagegen/*`、sidecar render、真实截图/视频帧或其他可复现视觉资产。封面-only imagegen 不合格。
- `contradiction`、`mechanism_model`、`proof_anchor` 不得是 static-card-only。pan/zoom/push/fade/parallax 不算语义动画。
- 每个非平凡 shot 必须说明它要让观众看见的认知变化、视觉 owner、可追溯视觉来源和可复现输出形态；具体字段不应反过来规定画法。
- 如果 shot 依赖动画、推导、变量变化、镜头路径或证据揭示，必须留下可验收的 sync / sample evidence。三态 `state_before/state_mid/state_after` 只是连续变量动画的一种采样格式，不是所有镜头的固定模板。
- `visual_technology_choice` 必须写清 `why_this_tool`、`what_imagegen_owns`、`what_motion_engine_owns` 和可复现输出形态。只有使用 AI 视频时才需要 `ai_video_policy.not_evidence=true` 和 `ai_video_policy.not_primary_variable=true`。
- `spoken_triggers` 必须指向真实 motion event，并进入 `remotion/input-props.json` 的 `spokenTriggers`。props 丢失 motion contract 是 blocker。
- 发布前 `content/visual_qa_report.json` 必须明确 `body_visual_sources_present=true`、`semantic_motion_present=true`、`push_only_animation_present=false`、`remotion_props_contract_checked=true`、`audio_visual_sync_verified=true`。

## Visual Technology Hints

把这些当成可选路线，不当成默认答案；`visual-architect` 按本期问题、证据、观众误解和 QA 成本选择。

- Manim：公式、向量、受力、几何、状态空间、连续变量推导。
- Motion Canvas：时间轴精确的 2D 矢量图、白板推演、流程/状态转移。
- Blender：3D 生物力学、骨骼/关节、机械结构、材料/流体/刚体示意、相机路径。
- Three.js/WebGL：轻量 3D 空间关系、可编程相机、深度/遮挡/对象状态变化，输出帧序列或视频资产。
- Matplotlib / PyVista / scientific Python：真实数据曲线、轨迹、矢量场、网格、点云和仿真结果逐帧。
- Rive / Lottie：小型状态机、图标级机制循环和交互式概念循环。
- AI 视频或 imagegen keyframes：概念过场、质感、关键视觉和非证据性动态图；不得替代精确变量、真实证据或 proof anchor。

## Voice Strategy

中文终版优先 `local-qwen`，不可用才退回 `preview-edge-tts`，且 Edge 只适合粗剪。发布级默认只保留一条 `audio/master.wav`，但 voice profile、speaker、persona、base instruct、语速目标都必须由本期内容定位和 A/B 试听选择；skill 不再写死声线、人设或参考视频。

发布级流程：

1. `narration-polisher` 产出自然中文、`tts_text`、`spoken_units` 和 `gpt_tone_audit`。
2. `production-engineer` 先运行 `scripts/generate_qwen_ab_audition.py` 生成代表性短样任务，试听后写 `voice_jobs/qwen_ab_audition.json`，要求 `status=passed` 且有 `selected_variant_id`。
3. 生成 master 前，`generate_tts_local_qwen.py` 自动写 `voice_jobs/qwen_feasibility.json`；如果估算本机耗时超过 `voice_settings.local_qwen.synthesis_timeout_sec`，先缩稿或显式提高 timeout。
4. 锁定后直接生成整条视频长度的单一 `audio/master.wav`，不做 scene-level 拼接，也不把短样拼进 master。
5. 写入 `voice_jobs/qwen_master_status.json`。超时或失败不得拿旧音频继续发布。
6. 完整听完 master；只有 `voice_profile.full_audio_review_status=passed`、`voice_profile.ai_voice_detectability=not_detectable`、`voice_profile.human_like_delivery=true` 才算通过。

任何位置出现乱码、火星语、外语、无意义音节、明显外国人口音、断裂、人设漂移或明显拖沓，直接回到文案分句 / Qwen instruct / master 重生。

## Cover And Publish

封面只在本地 QA 通过、标题候选锁定之后生成。

- 输出：`publish/cover.png`
- owner：`visual-architect`
- QA owner：`visual-qa-fixer`
- 方式：`visual-architect` 根据本期内容、标题候选、受众和视觉策略临场写 imagegen prompt；不使用固定封面模板、固定配色或固定构图
- 封面必须是本期生成并通过视觉 QA 的最终位图，不使用旧草稿或临时预览图冒充正式封面

整理发布任务：

```powershell
& "C:\Users\Clr\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" `
  "C:\Users\Clr\Desktop\Video Maker\bilibili projects\my-video-maker-project\scripts\prepare_publish_job.py" `
  --root "C:\Users\Clr\Desktop\Video Maker\bilibili projects\my-video-maker-project"
```

上传前必须确认 B 站表单已显示自定义封面；否则不能点击最终发布。若只是预期时长和最终时长不一致，但内容、中文听感、视觉 QA、封面和发布元数据都通过，时长本身不阻塞发布。

B 站发布细则继续以 `references/artifact-contract.md` 的 upload backend policy 和 `references/video-acceptance-rubric.md` 为准。
