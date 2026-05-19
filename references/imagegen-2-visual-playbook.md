# Imagegen 2 Visual Playbook

这份手册把 `imagegen` / GPT Image 2 的强项转成 `video-maker` 的可执行规则：让画面更漂亮、更有空间感、更像真实的科普视频。imagegen 可以直接承担画面文字、公式、标签和 UI 状态，也可以只作为 Manim/Blender/Three.js/Motion Canvas/scientific Python 等 sidecar 的 asset source；准确性由视觉核对和重生保证。

## Source Notes

- OpenAI model page: `gpt-image-2` 是高质量图像生成与编辑模型，支持文本和图像输入、图像输出，并支持灵活尺寸与高保真图像输入。
- OpenAI image generation guide: GPT Image 可做生成与编辑；Responses API 支持多轮编辑和灵活图像输入；可调 quality / size / format / compression；透明背景取决于模型支持。
- OpenAI image generation guide verified 2026-05-03: `gpt-image-2` 当前不支持透明背景；支持常用 1K / 2K / 4K 尺寸和更多合法分辨率，边长不超过 `3840px`、两边为 `16px` 倍数、长短边不超过 `3:1`、总像素 `655,360` 到 `8,294,400`。
- OpenAI limitations: precise text placement, recurring-character consistency, and structured composition can still fail; `visual-qa-fixer` must inspect pixels and regenerate.
- B 站 / YouTube 科普视频观察：高质量科普通常不是“漂亮背景 + 旁白”，而是持续把抽象概念变成可见对象、空间关系、对比、过程和证据锚点。

## What Imagegen Is Best At

Use imagegen when the beat needs one of these:

- `tactile_anchor`: 把抽象概念变成一个有材质、尺度、光影的对象，例如“任务形状”“瓶颈”“队列”“内存墙”。
- `hero_silhouette`: 一个一眼能懂的主形态，可直接包含少量关键文字、标签和箭头。
- `mechanism_base`: 剖面图、爆炸图、分层结构、流动路径的底图。
- `scale_scene`: 用空间和参照物让观众感到“大/小/快/慢/多/少”。
- `contrast_key_visual`: 两个状态的情绪化对比，例如“顺流并行”和“来回搬运”。
- `chapter_bumper`: 章节转场或概念重置，不承担精确事实，但承担节奏和记忆点。
- `cover_base`: B 站封面主视觉，负责冲击力、形态、情绪和少量大字；逐字正确由视觉核对保证。
- `texture_or_depth_plate`: 给 Remotion 场景提供高质量材质、深度、空间背景或局部对象。

## Text And Symbol Rule

When imagegen owns the scene, default to direct imagegen rendering for:

- exact Chinese text
- formulas, code, terminal output, table values, axes, legends, units
- labels, component names, source marks, claim boundaries
- UI-like states and small explanatory callouts

The rule is simple: generate it in the image, inspect it visually, and regenerate if anything is wrong. Do not default to patching failed text with separate rendered layers.

When a sidecar engine owns the scene, do not ask imagegen to generate a complete diagram that already contains the same formulas, arrows, labels, or flow. Use imagegen for clean cutouts, texture, background, object parts, material plates, style keyframes, or motion plates.

Still keep source text, formulas, labels, data, and source refs in content artifacts so the reviewer knows what the image was supposed to say.

## Visual Ownership Pattern

Default production stack:

1. `visual_ownership`: decide whether imagegen owns the semantic scene, or only provides asset-source material for Manim/Blender/Three.js/Motion Canvas/scientific Python or another sidecar.
2. `imagegen_direct_render`: one strong bitmap containing the visual, short Chinese text, formulas, labels, numbers or UI state when imagegen owns the scene.
3. `imagegen_asset_source`: clean cutouts, textures, backgrounds, material plates, style keyframes, object parts or decorative motion plates when a code/sidecar engine owns the explanation.
4. `motion_shell`: Remotion only for timing, cropping, transitions, subtitles, audio mounting or scene composition; it does not own semantic elements already present in an imagegen-owned bitmap.
5. `proof_anchor`: when a claim depends on reality, insert a real screenshot/data/source frame rather than an AI substitute.
6. `visual_qa`: inspect actual pixels; regenerate imagegen-owned outputs until text, symbols, crop and legibility pass.

This keeps production simple without forcing one tool: each semantic element has exactly one owner; visual QA protects correctness.

## Semantic Diagram Rule

After the 2026-05 visual audit, semantic diagrams should choose a real visual owner before rendering.

Use imagegen direct render when imagegen owns the scene:

- flowcharts and process maps
- system maps and feedback loops
- mechanism diagrams
- engineering cutaways, exploded views, and annotated schematics
- comparison scenes with labels, arrows, formulas, numbers, or phase order
- storyboard keyframes for personified mechanism explanations

Use Remotion as a composition shell. If a diagram is only boxes, arrows, and small labels, it is probably a draft scaffold, not a production visual.

For animated explainers, generate imagegen plates, cutouts, textures, parts, or keyframes when the object is complex, then assemble them in Remotion or render them with a sidecar. For pure variables, axes, curves, particles, loss bars, uncertainty cones, state transitions, trajectories, vector fields, meshes, or measured data, Manim / Motion Canvas / Matplotlib / PyVista / scientific Python or another exact sidecar can generate the motion directly. Do not place a separate variable layer on top of an imagegen bitmap and make that layer carry the actual explanation.

## Prompt Recipe For Video Assets

Use short, role-labeled prompts:

```text
Use case: scientific-educational
Asset type: <scene hero base / mechanism base / cover base / texture plate>
Primary request: <one sentence describing the concept as a visible object>
Audience purpose: <what the viewer should understand faster after seeing it>
Subject: <main object or spatial metaphor>
Style/medium: choose per episode; describe the medium that best serves this concept
Composition: match the current episode's visual strategy; keep one clear focal point and readable text zones
Palette/material: choose from the current topic, evidence carrier, and audience emotion; do not reuse a fixed palette by default
Text to render exactly: "<short Chinese title / labels / formula / code snippet>"
Constraints: no watermark, no unrelated logos, no fake source evidence, no extra decoration
QA instruction: all Chinese, formula symbols, labels, numbers and source marks must be visually checked; regenerate if wrong
```

For covers:

```text
Use case: ads-marketing
Asset type: Bilibili cover base
Primary request: <topic as a striking visual metaphor>
Composition: bold thumbnail-readable silhouette, large readable Chinese text
Palette/material: choose for this title and topic; do not reuse a fixed channel palette unless the user explicitly asks
Constraints: no small text, no fake brand marks, no watermark, no clutter, no UI screenshot cosplay; regenerate until text is exact
```

## Visual Narrative Pattern

Use imagegen to make content more alive, but derive the narrative pattern from the current question. The pattern should name the misconception, hidden variable, evidence carrier, scale shift, comparison, or proof relation this episode actually needs. Do not pick from a fixed list or recycle a previous visual metaphor.

## Benchmark Without Copying

Before making a visual system, fill `visual_benchmark` inside `content/visual_asset_plan.json`:

- `reference_family`: 例如数学可视化、工程剖面、数据新闻、AI 工具实测、电影级产品片。
- `borrowed_pattern`: 借它的“认知动作”，例如逐层揭示、错误模型对照、证据锚点、尺度跳跃。
- `not_to_copy`: 不复制具体角色、画风、构图、品牌符号、固定 palette 或标志性转场。
- `evidence_carrier`: 这一期最可信的证明载体是什么：真实截图、论文图、公式、实测产物、源码片段、数据图、硬件结构。
- `asset_stack`: `imagegen direct render -> motion shell -> QA/regenerate` 中需要哪些层。
- `qa_risk`: 最容易出错的视觉点，例如中文标题、公式、假数据、过密标签、重复版式、伪造真实画面。

Borrow the thinking pattern, not the look.

## Key Visual Contract

每期视频可在 `content/visual_asset_plan.json` 里写 `key_visual`，让封面、片头、章节转场或结尾拥有适合本期内容的记忆锚点。不要为了统一而强行复用同一个物体、配色或构图。

字段建议：

- `main_object`: 观众能记住的主物体或空间隐喻。
- `visual_question`: 这张图提出的问题张力。
- `thumbnail_promise`: 封面承诺视频会回答什么。
- `cover_text_candidates`: 1-3 个短句，由 imagegen 直接生成，视觉核对不通过就重生。
- `base_visual_prompt`: imagegen 封面/主视觉基底提示词。
- `text_and_symbol_plan`: 哪些中文、公式、代码、标签、数字、来源、UI 状态需要 imagegen 直接画对。
- `reuse_plan`: 如果复用有助于理解，说明片头、章节转场或结尾如何变化使用；如果不适合，就明确不复用。
- `mobile_readability_check`: 缩略图尺寸下还能不能看清主物体和短句。

## Frontend Integration Rules

- Imagegen bitmap can be the whole visual surface when it carries the scene; Remotion mostly负责裁切、节奏、字幕、时间轴和组合。
- Never put long Chinese paragraphs directly on top of busy bitmap regions.
- Reserve safe zones for title, labels, formulas and source notes inside the imagegen prompt.
- Use CSS masks, soft shadows, depth blur, parallax, and clipped hero panels to integrate bitmap assets with Remotion scenes.
- Make the bitmap explain one thing and render the exact short text or symbols needed for that thing.
- Every high-effort bitmap needs a `visual_job`: `orient`, `compare`, `explain`, `prove`, or `hedge`.

## Quality Gates

`visual-qa-fixer` must check:

- the generated bitmap adds explanation, not just atmosphere
- the scene still works if all decorative glow is removed
- no fake data, fake UI, fake screenshot, fake instrument or fake source appears
- all text-like marks from imagegen are intended, readable, and exact; accidental text artifacts trigger regeneration
- cover base is thumbnail-readable at mobile size
- final cover text is generated by imagegen and visually verified; regenerate until correct

## Safe Research Boundary

When researching visual inspiration, keep searches and references focused on design, education, animation, storytelling, science communication, and platform presentation. Avoid security/offense/defense/incident-response topics unless the user explicitly requests a compliant, benign educational treatment.
