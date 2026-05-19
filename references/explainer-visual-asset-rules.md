# Explainer Visual Asset Rules

这份规则用于让 `video-maker` 做跨领域科普，而不是只做静态文字页。

## Representation Decision Tree

Generated projects intentionally do not include a reusable `Video.tsx` scene template. `visual-architect` must write the Remotion scene code for the current episode from the content contracts, shot intents, visual ownership decision, and asset plan. Copying a previous left-title/right-panel shell is a visual QA blocker unless the current content specifically earns that composition.

每一拍先选 `primary_representation`，再写画面：

- `imagegen`：整体形态感、爆炸图、剖面概念图、机制图、封面主视觉、中文标题、公式、代码、标签、数字、UI 状态；也可以只作为 `asset_source`，提供 cutout、纹理、背景、局部部件、材质、风格 keyframe 或 motion plate。
- `remotion`：视频 composition、字幕、音频挂载、时间轴、镜头组合和最终渲染。
- `composition`：布局、裁切、镜头节奏、场景组合、mask、highlight 和转场；不承担主体机制或变量解释。
- `latex`：公式源文本和验收基准；最终公式画面可由 imagegen 直接生成。
- `animation`：随时间展开才成立的过程，例如反馈控制、轨道/姿态变化、信号传播、算法迭代、状态切换、误差积累。只有 pan/zoom/fade 不算 animation。
- `real-screenshot`：真实软件界面、真实网站、真实实验/视频帧。
- `hybrid`：先声明视觉主权。若 imagegen 拥有主体语义，Remotion 只做外壳、裁切、转场或必要组合；若 sidecar engine 拥有主体语义，imagegen 只提供 asset source。
- `semantic-motion`: 由 imagegen keyframes、sidecar frame sequence 或其他可复现视觉资产承载主体变化，再由 Remotion 编排、对齐和抽帧验收。

## Scene Visual Ownership

每个 scene 必须先选 `visual_ownership_mode`，再写 prompt 或代码：

- `imagegen_owned_scene`: imagegen 拥有主体语义。它可以直接生成短中文、公式、标签、箭头、流程、机制图或关键数字；Remotion 只做镜头、mask、reveal、字幕和时间轴。
- `code_or_sidecar_owned_scene`: Manim、Motion Canvas、Three.js、Blender 或其他 sidecar engine 拥有主体语义。imagegen 只能作为 `asset_source`，提供物体、背景、纹理、材质、局部部件、风格 keyframe 或装饰 plate。
- `layered_hybrid_scene`: 多层共同完成一幕时，必须写 `layer_manifest`：每个公式、箭头、标签、变量、物体、背景分别由谁拥有；同一个语义元素不能被两个系统重复画。

视觉主权是创作规则，不是程序检测规则。`visual-qa-fixer` 用视觉判断主体解释是否真的由声明的视觉 owner 完成。

## Technology Selection And Sync Contract

Read `references/animation-technology-spike-2026-05-05.md` before choosing the visual engine. Choose the engine from the current explanation need and produce reviewable visual assets:

- Remotion: timeline, subtitles, masks, scene assembly, audio mounting, frame sampling, and final render.
- Manim: formula/geometry/state-space scenes where variables need exact mathematical continuity.
- Motion Canvas: precise timeline-driven diagrams when code-controlled tweening is clearer than the final composition layer.
- Three.js/WebGL: spatial or 3D system states where camera, depth, or object motion carries the explanation.
- Blender: physical visualization, modeled objects, camera path, biomechanics, rigid body states, or simulated motion that would be brittle in the composition layer.
- Scientific Python: Matplotlib / PyVista / NumPy / simulation scripts for data curves, trajectories, vector fields, meshes, point clouds, or measured states.
- imagegen keyframes + composition shell: high-quality semantic plates, cutaways, state images, and texture/label bases assembled into a timed sequence.
- AI video: only for dynamic backgrounds, texture, concept shots, transition ideas, or mechanism shots that remain schematic and are labeled with provenance; it cannot replace exact diagrams, data, or source evidence.
- Rive/Lottie/GSAP/p5 or other tools: acceptable as sidecars only if they export deterministic frames/assets and preserve the spoken-motion contract.

Every nontrivial shot must leave a reviewable visual evidence contract. The contract can be a state triplet, a proof-frame set, a camera-path sample set, a sidecar render report, or a data-frame manifest. Do not force all shots into `state_before` / `state_mid` / `state_after`; use that shape only when the explanation is actually a continuous variable or state transition.

The engine choice must answer six questions: can it sync to spoken triggers, can it be automated, can it be visually QA'd, can it show variables/mechanisms/causal chains, what is its render cost/failure rate, and what part remains editable next week.

Tool selection rule:

- Formula derivation, geometry, coordinate frames, state spaces, vector fields, matrices, integrals, probability distributions, loss curves, or continuous variables should evaluate Manim / Motion Canvas or an equivalent exact-animation sidecar.
- Mechanical structure, spatial scale, optics, fluids, materials, device motion, camera path, rigid body or physical state changes should evaluate Blender / Three.js or an equivalent spatial/physical sidecar.
- Data-driven explanations, measured trajectories, force-time curves, scatter/field plots, simulation snapshots, and mesh/point-cloud views should evaluate Matplotlib / PyVista / scientific Python or an equivalent reproducible plotting/render path.
- The chosen engine records why it fits the explanation, what imagegen owns, what the motion engine owns, and which artifacts can be visually reviewed.

## 2D / 3D Visualization Menu

Use this as a creative menu, not a required stack:

- `Manim`: equations, vectors, force diagrams, geometry, state spaces, continuous-variable derivations.
- `Motion Canvas`: 2D vector timelines, whiteboard explanation, flow/state transitions, deterministic diagram tweens.
- `Blender`: biomechanics, bones/joints, levers, rigid bodies, physical mechanisms, materials, camera paths.
- `Three.js/WebGL`: lightweight programmable 3D, depth/occlusion, camera-driven spatial comparison, object state changes.
- `Matplotlib / PyVista / scientific Python`: data plots, trajectories, vector fields, meshes, point clouds, simulation frames.
- `Rive / Lottie`: small state machines, mechanism loops, compact vector assets.
- `AI video / imagegen keyframes`: concept texture, transitions, cinematic schematic shots, and non-evidence motion plates.

## Asset Economy

解释型视觉的目标是减少认知负担，不是把每秒都装满。

- 每个 beat 至少有一个真正承担解释责任的元素：关系图、流程图、公式可视化、剖面图、受力/轨迹线、真实截图或 proof anchor。
- 没有解释增益的 bitmap、发光、粒子、纹理和装饰直接删。
- 能用 imagegen 直接画清楚时，不要拆成额外文字层；也不要用气氛图替代解释图。
- 连续构图是否重复由内容推进判断；如果观众会误以为信息没有变化，就必须换表达。
- 需要证明现实 claim 时安排 `proof anchor scene`：真实截图、原始数据、公开来源、板书推导、实验画面或可追溯图表。
- 视觉克制不是空白，而是每个留在画面上的东西都有 job：`orient` / `compare` / `explain` / `prove` / `hedge`。

## Imagegen Policy

`video-maker` 把 GPT Image 2 / `imagegen` 当成高质量视觉资产生成器，不强迫它永远生成最终整张解释图。它可以是 `imagegen_owned_scene` 的成图器，也可以是 `code_or_sidecar_owned_scene` 的 asset source。准确性由视觉核对和重生保证。

`imagegen` 适合：

- 观众先需要整体形态感，再需要精确定义。
- 真实摄影拿不到，或真实画面看不见内部机制。
- 需要爆炸图、剖面图、机制图来解释部件关系。
- 需要统一审美的 B 站封面或视频关键视觉。
- 需要直接生成少量短中文、公式、代码、标签、数字或 UI 状态。
- 需要一个可记住的视觉隐喻、尺度场景、失败/成功对比、章节主视觉或 motion texture。
- 需要动画时的机制底图、关键帧、剖面层、状态前后图和可被编排层组合的 plate。
- 需要 Manim/Blender/Three.js/Motion Canvas/scientific Python 等 sidecar 负责主体解释时，生成物体 cutout、纹理、材质、背景、局部部件、style keyframe 或装饰性 motion plate。

`imagegen` 不适合：

- 精密仪表读数、芯片版图、未验证内部构造、假 UI、假实验结果、假轨迹。
- 大段正文、密集表格、整页代码、必须像真实系统截图一样逐像素准确的界面。

硬规则：

- 在 `imagegen_owned_scene` 中，imagegen 直接负责最终图里的短文字、公式、标签、箭头、尺寸、单位和关键数字；`visual-qa-fixer` 必须逐项核对。
- 在 `code_or_sidecar_owned_scene` 中，不要让 imagegen 生成已经包含同一公式、流程、箭头或标签的完整底图；它只提供 asset source，主体公式/变量/机制由 Manim、Blender、Three.js、Motion Canvas、scientific Python 或其他 sidecar 表达。
- 任何由 imagegen 拥有的文字、公式、代码、标签、数字或 UI 状态不准确，默认重生 imagegen 图。
- 只生成封面不算使用了正文视觉资产。正文中承担解释责任的场景，必须有 `assets/imagegen/*` asset source / 终图、sidecar render、真实截图/视频帧或其他可复现视觉资产之一。
- 每个正文视觉资产都必须在 `content/visual_asset_plan.json` 的 `asset_jobs` 记录 scene id、asset 路径、生成来源/provider/prompt/render provenance、`text_symbol_targets` 或 QA 风险；字符串占位不算。
- 发布前 `content/visual_qa_report.json` 必须确认 `body_visual_sources_present: true`，并记录每个解释场景的主体视觉来源。
- 所有 AI 生成图必须标注表达性质：`示意`、`非按比例`、`概念结构`、`为便于观察已夸张`。
- 不把 AI 生成的纹理、几何细节、内部构造或仪表读数当事实。
- 每张 imagegen 图都要声明 `asset_job`: `tactile_anchor` / `hero_silhouette` / `mechanism_base` / `scale_scene` / `contrast_key_visual` / `storyboard_keyframe` / `motion_plate` / `asset_source_cutout` / `texture_or_depth_plate` / `cover_base`。
- 每张承担动画的 imagegen 图都要声明它对应的状态变化或关键帧序列；只写 pan/zoom/push-in 不合格。
- 需要透明贴纸或 cutout 时，默认先按 `imagegen` skill 的 chroma-key + 本地抠图流程；不要假设 GPT Image 2 原生透明背景可用。

## Explainer Motion Strategy

Do not start from a named creator, fixed recipe, or reusable storyboard. For every important beat, choose a `motion_strategy` from the current content:

- What variable must the viewer track?
- What hidden mechanism, missing path, boundary, scale, or proof anchor changes the viewer's judgment?
- What evidence carrier should be visible instead of merely described?
- Which engine can make that change visible, rerenderable, and QA-able?

For `contradiction`, `mechanism_model`, and `proof_anchor`, do not ship a static-card-only scene. Either provide a real proof screenshot/source frame, or make the relevant variable, model, evidence, or boundary change visible over time.

For complex engineered objects, natural structures, instruments, machines, organisms, software systems, mathematical objects, or social systems, choose one owner instead of stacking conflicting owners:

1. If imagegen owns the scene, it creates the hero silhouette, conceptual scene, exploded view, section visual, texture, labels, arrows, formulas and key numbers directly.
2. If code/sidecar owns the scene, Manim/Blender/Three.js/Motion Canvas/scientific Python or another sidecar renders the formula, variable, 3D mechanism, data frame, object motion or state transition; imagegen only contributes asset source material.
3. Remotion handles time: crop-safe framing, reveal timing, masks, highlights, transitions, subtitles, audio mounting, and optional scene composition.
4. Keep formula/code/source text in project artifacts as the target string for QA.
5. Motion reveals one relationship at a time; do not show every arrow, label, variable, and caveat on frame one.

## Formula Policy

公式场景默认保留 LaTeX 源文本供验收。若公式需要推导、变量连续变化、几何对应、坐标系或状态空间，优先用 Manim / Motion Canvas 或等价 sidecar；只有公式作为静态 proof anchor 或 imagegen 拥有整张语义图时，才由 imagegen 直接生成画面里的公式。

每个公式 beat 至少声明：

- `formula_latex`
- `variables`
- `assumptions`
- `what_stays_invariant`
- `where_it_breaks`
- `spoken_intuition`

公式页的目标不是堆公式墙，而是展示：

- 对象如何变换
- 哪些量保持不变
- 边界条件如何改变结论
- 推导中哪一步真正改变观众判断

Formula visual rules:

- Introduce one new variable at a time.
- Map every variable to a visible object, color, axis, arrow, or region.
- Highlight invariants more strongly than algebraic manipulation.
- Keep LaTeX source in the project artifact; use it to visually check the formula rendered by imagegen, Manim, Motion Canvas, or sidecar frames.
- On mobile screenshots, the main formula and variable labels must still be readable.

## Text And Label QA Policy

标注图默认直接由 imagegen 生成完整画面，包括短中文、标签、箭头、尺寸、单位、公式和关键数字。

图中文字和符号必须能追溯到：

- `content/depth_contract.json`
- `content/detail_weave.json`
- `content/shot_intents.json`
- 真实截图或公开来源

无法追溯的标注不得进入终版。生成后发现错字、缺字、乱码、伪公式、伪代码、数字错误或标签错位，默认重生 imagegen 图。

## Visual QA Fix Pass

`visual-qa-fixer` 必须在视觉交付后检查实际渲染像素，而不是只看源文件。

必须看：

- `remotion_frames/*.png`
- `remotion/src/**/*` 和相关编排样式
- `publish/cover.png`
- `publish/cover_prompt.md`
- 任何 imagegen 输出、提示词、目标文字/公式/标签、真实截图来源

必须修：

- 中文错字、缺字、乱码、`???`、字体缺字或编码问题
- 标题/封面文案与最终标题不一致，或仍引用旧封面
- 文本重叠、裁切、过小、被装饰物遮挡
- 公式、标签、箭头、数字不可读或不可追溯
- 右侧白条、底部白边、坏 crop、空白画面
- 只推拉整张 imagegen 图、只换字幕、没有语义运动的 scene
- `motion_events`、`arrow_events`、`whiteboard_events`、`mechanism_layer_events` 与口播触发词不一致
- 声称有 motion strategy，但实际帧没有变量、证据、模型、路径或边界变化

允许动作：

- 修改最终编排代码
- 重新生成或替换 imagegen 视觉资产
- 重新生成封面或视觉资产，直到 imagegen 直接生成的中文、公式、标签和数字正确
- 重渲染 `remotion_frames/*.png`
- 写 `content/visual_qa_report.json`

验收时必须额外检查正文 imagegen 门禁：

- `segments.json` 里需要 imagegen 的 scene 有 `asset`，路径指向 `assets/imagegen/*`。
- `remotion/input-props.json` 传入了同一批 asset。
- `remotion/src/Video.tsx` 优先渲染有明确视觉主权的资产或 sidecar 输出。
- 每个 scene 的 `visual_ownership_mode` 是否清楚：imagegen 拥有什么、motion/code engine 拥有什么、有没有同一公式/箭头/流程/标签被底图和上层重复表达。
- 若发现 imagegen 底图只提供背景、真正的变量/力线/机制变化由 Remotion 变量层承担，判为不通过；路由回 `visual-architect` 重生能承担解释的 imagegen 资产、拆 `layer_manifest`、或升级到 Manim/Blender/Three.js/Motion Canvas/scientific Python。
- `visual_asset_plan.asset_jobs` 能追溯每张正文图的来源和 QA 风险。
- 动画或同步解释 scene 有语义采样证据：可用 `state_before` / `state_mid` / `state_after`，也可用 `setup` / `reveal` / `result`、`wide` / `detail` / `proof`、camera path samples、sidecar frame manifest 或 data-frame manifest；连续采样帧没有语义变化时打回。
- 关掉字幕后仍能看出主因果链；否则说明字幕在替画面解释，打回。

不得改事实、口播、证据边界或结论。

## Screenshot Provenance Policy

凡声明为真实截图、真实 UI、真实 demo 或真实视频帧：

- 必须保存原始截图路径。
- 必须写入 `content/screenshot_plan.json` 或 `content/screenshot_manifest.json`。
- 不得用重绘图、AI 图或 placeholder 冒充真实截图。
- 如果为了隐私或清晰度做了裁切/遮挡/高亮，必须保留处理说明。

## Beat-Level Contract

每个 `shot_intents.beats[]` 至少回答：

- 这一拍要改变观众哪个判断，或让观众看见哪个隐藏关系。
- 这一拍的 visual owner 是谁：imagegen、sidecar/code、真实证据，还是带 `layer_manifest` 的 hybrid。
- 为什么这个技术路线适合本期问题，而不是因为 skill 默认。
- 哪个输出会被视觉 QA 检查：imagegen 位图、sidecar frame sequence、真实截图、数据图、3D render、AI video clip 或其他可复现资产。
- 如果它依赖动画、镜头路径、变量变化或证据揭示，使用哪种 sample evidence：state triplet、setup/reveal/result、wide/detail/proof、camera path samples、sidecar render report 或 data-frame manifest。
- 哪些文字、公式、数字、标签、来源和 truth label 必须逐项核对。

如果这一拍无法说明为什么选这种视觉形式，默认打回 `visual-architect`。
