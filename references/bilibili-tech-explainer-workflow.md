# Bilibili Tech Explainer Workflow

This is the default reusable workflow for Chinese Bilibili explainer videos bootstrapped by `video-maker`.

## Content-first start

Start by locking a coverage contract and a meaning contract.

Problem contract answers:

- what exact question drives the episode
- why this question is worth solving now
- what easy answer is tempting but wrong, shallow, or incomplete
- why the question is hard: hidden variable, wrong scale, missing evidence, false analogy, or tradeoff
- what would change the viewer's judgment
- what shape a satisfying answer should have: mechanism, proof, comparison, rule, workflow, or boundary

Audience contract answers:

- what the viewer can already understand without setup
- what terms must be defined before they can carry reasoning
- what everyday intuition will mislead the viewer
- what level of math, history, engineering, or domain context is allowed
- which details belong in the main line and which should be deferred

Opening contract answers:

- what false intuition the episode will overturn
- why the topic is weird, timely, useful, or consequential
- what concrete question the viewer is watching to resolve
- what route map the episode will follow
- what answer the opening implicitly promises not to dodge

Coverage contract answers:

- what the viewer currently misunderstands
- what the episode is really trying to explain
- what needs evidence, boundaries, or clarification

Meaning contract answers:

- why this episode is worth watching now
- what is at stake if the viewer keeps the old mental model
- what bigger map, system, or worldview this topic connects to
- what transferable tool the viewer should leave with
- what human anchor keeps the topic from becoming abstract sludge

Then let the serial content pipeline refine the beat plan.

## Answer Shape Selection

Before outline, define the answer shape from the actual question. Do not choose from a fixed mode list. The answer shape should say what the viewer gains: a workflow, a mechanism, a formula intuition, a component model, a mental model, a tradeoff lens, an evidence judgment, or any other structure the topic earns.

Each beat must declare:

- `target_misunderstanding`
- `why_people_misread`
- `scale_jump`
- `model_element`
- `evidence_carrier`
- `visual_job`
- `evidence_mode`
- `primary_representation`
- `analogy_boundary`
- `authenticity_note`

## Story Spine

Each episode needs a story spine before detailed beats, but the spine must be generated from the current question. It should specify the opening misconception, the evidence path, the variable or relationship that changes, the boundary of the answer, and the final viewer judgment. Do not reuse a fixed sequence of beats just because it worked for a previous topic.

## Bilibili benchmark observations

Use this as creative pressure from sampled Bilibili science/technology videos, not as a mandate to copy their surface style.

- Strong episodes start with a social, visual, or counter-intuitive promise: "why is this not what you think?", "how does this process actually happen?", or "what rule decides the result?"
- The most useful shots are relationship shots: a system boundary, process arrow, coordinate frame, force/trajectory line, before/after comparison, or component callout.
- Large UPs often rely on real footage or lecture boards, but the transferable lesson is not the rough visual quality; it is that the viewer always knows what layer of the system they are looking at.
- A good explainer changes visual scale deliberately: object -> component -> mechanism -> consequence. Random detail jumps make the episode feel like trivia.
- Subtitles and captions work best as short conclusions, questions, or term locks; they should not become a full paragraph pasted over the image.
- Pacing target: roughly one small conclusion every 5-12 seconds, one question/turn every 15-30 seconds, and a visible layer change every 2-6 seconds when the scene is not a deliberate slow proof.
- Formula narration should not read symbols aloud. It should say what grows, what shrinks, what stays invariant, and what that pushes in the real object.
- Engineering, natural-science, medical, mathematical, social-science, and other domain episodes become weak when they only show topic footage or mood material. They need boundary, mechanism, variable/flow/causal paths, proof anchors, and tradeoff scenes.
- Manufacturing/process episodes work because they alternate macro process and local mechanism. Preserve that alternation when replacing factory footage with generated diagrams or animation.

## Coordinator Framing

Before assigning scene work, the coordinator should route three statements into the content pipeline and lock them only after subagent review:

- `audience_problem`
- `episode_thesis`
- `episode_scope`

And one constraint list:

- `what_not_to_overclaim`

And one meaning layer:

- `why_now`
- `stakes_if_ignored`
- `worldview_delta`
- `transferable_tool`
- `human_anchor`

Without these items, do not move to final `segments.json`.

## Required content artifacts

1. `content/problem_contract.json`
   - root question
   - false easy answer
   - difficulty source
   - judgment change target
   - answer shape
2. `content/audience_contract.json`
   - viewer baseline
   - likely misreadings
   - term budget
   - plain-language targets
3. `content/opening_contract.json`
   - false intuition
   - where it breaks
   - opening question
   - route map
   - promised answer
4. `content/meaning_contract.json`
   - why-now framing
   - stakes
   - worldview delta
   - transferable takeaway
   - human anchor
5. `content/outline_plan.json`
   - flexible beat map
   - pacing strategy
   - `provisional_claim`
   - beat-by-beat visual focus and bridge
   - beat-by-beat reason to exist
6. `content/depth_contract.json`
   - `resolved_claim`
   - `beat_progression`
   - `context_role`
   - `overclaim_boundary`
   - `required_support`
   - scale jump and meaning gain
7. `content/detail_weave.json`
   - examples
   - misconceptions
   - adjacent concepts
   - edge cases
   - source-backed constraints
   - human anchors and deferred details
8. `content/evidence_map.json`
   - claim support
   - confidence and boundary
   - source refs
   - annotation dependencies
9. `content/script_draft.json`
   - first complete narration draft
   - source claim refs
   - visual cues and terms to define
10. `content/narration_polish.json`
   - polished spoken Chinese
   - plain-language cleanup
   - translationese / machine-tone cleanup
11. `content/style_contract.json`
   - visual invariants
   - style-not-template rules
   - chrome/content/layer constraints
12. `content/shot_intents.json`
   - beat-by-beat shot role
   - narrative job
   - visual goal
   - must show / must avoid
   - meaning-carrying visual emphasis
13. `content/visual_asset_plan.json`
   - imagegen / hybrid / animation / real-screenshot / latex-source / composition asset responsibilities
   - benchmark pattern, key visual, provenance, text/symbol targets and QA risk
14. `content/segments.json`
   - final render-ready scene list
15. `content/visual_qa_report.json`
   - rendered Remotion frame and cover pixel checks
   - fixes applied and unresolved blockers

`segments.json` should be treated as the compiled artifact, not the brainstorming surface.

## Content flow

1. `coordinator` runs simple commands, assigns subagent task packets, and locks handoffs
2. `content-strategist` locks problem, audience, opening, meaning, outline, depth, detail, and evidence contracts
3. `script-writer` turns the locked contracts into `content/script_draft.json`
4. `narration-polisher` polishes the finished draft into natural spoken Chinese without changing claims
5. `coordinator` reviews the approved narration and routes it into shot intents without authoring the scene content directly
6. `visual-architect` writes the episode-specific `style_contract`, `shot_intents`, visual strategy and optional key visual inside `visual_asset_plan`, then generates final composition code and uses `imagegen`, sidecar engines, real evidence, or scientific Python renders for visual assets / diagrams / animation assets / cover
7. `visual-qa-fixer` inspects actual rendered Remotion frame samples and cover pixels, fixes Remotion code/assets/cover bugs, and writes `content/visual_qa_report.json`
8. `production-engineer` handles Qwen master-track audio, Remotion props, timeline, subtitles, audio mounting, rendering, and export
9. `acceptance-reviewer` checks real screenshots, Remotion code, `visual_qa_report`, content authenticity, and audio samples before final handoff

Delegation should use the first available backend: native `spawn_agent`, then another configured delegation backend such as OpenSpace, then a `codex exec` child process when that path is available. Only when all delegation backends are unavailable should the coordinator prepare task packets and report the blocker; do not let the coordinator silently become every specialist.

## Meaning rules

The episode should not merely explain. It should also change how the viewer looks at something.

At the episode level, confirm:

- the topic has a concrete reason to matter now
- the viewer's old mental model is explicitly insufficient
- the episode earns one non-forced scale jump
- the ending leaves a reusable way of thinking, not just a conclusion sentence

If these are absent, the project may still be clear, but it is not yet meaningful enough.

The story order should be generated from the current question. Whatever order it uses, it must change the viewer's judgment rather than list topics. It should cover the tempting answer, the evidence that changes it, the mechanism or rule that explains it, the boundary of the answer, and the final judgment the viewer can reuse.

## Beat rules

Each beat should do one thing well.

When a beat exists, it should usually answer:

- `purpose`
- `shot_role`
- `viewer_question`
- `provisional_claim`
- `visual_focus`
- `bridge_out`
- `why_this_beat_exists`
- `what_new_way_of_seeing_is_gained`

If one beat is doing too many jobs, split it.
If two adjacent beats are doing the same job, merge them.

## Depth rules

Each beat should also answer:

- what changes or advances here
- how this beat connects to neighboring beats
- what misconception it is breaking
- where the overclaim boundary is
- what support detail is still required
- whether this beat completes a necessary `scale_jump`
- whether this beat increases the viewer's judgment, not just their vocabulary

If a beat cannot answer these without breaking the outline, route it back to the outline phase.

## Evidence And Uncertainty Discipline

Every core claim should have a `claim_id` in `content/evidence_map.json`.

Each claim should declare:

- `support_type`: `first-principles` / `empirical` / `historical` / `consensus` / `primary-source` / `informed-analogy`
- `confidence_level`: `high` / `medium` / `low`
- `proof_anchor_scene`: the beat or visual where the viewer can see why the claim is plausible
- `source_refs`: local notes, links, screenshots, papers, official pages, or sampled video references
- `known_unknowns`
- `controversy_status`
- `overclaim_boundary`

Rules:

- If a claim drives the thesis, it needs either a proof anchor or an explicit limitation.
- If a visual annotation includes a number, dimension, component name, arrow direction, formula, or phase order, it must map back to an evidence-map claim.
- If a claim is only an analogy, mark it as analogy and say where the analogy breaks.
- Do not let a smooth narration pass hide weak evidence. A beautiful sentence with weak support is still a weak beat.

## Detail rules

`content-strategist` may add support material only inside `detail_weave`:

- examples
- source-backed facts
- misconception cleanup
- term unpacking
- boundary cases
- human anchors
- transferable heuristics
- deferred material that should stay out of the main line

It may not rewrite `resolved_claim`.
It may not stuff the episode with extra facts that do not increase understanding.

## Visual system

Default render engine: `remotion`.

What is fixed:

- `16:9` horizontal output for B 站 video delivery
- content-first hierarchy
- phone-readable Chinese typography
- no fabricated data or fake source evidence
- no fixed brand style, palette, creator benchmark, page naming, module inventory, mandatory demo page, or recurring layout skeleton

Optional shot-role vocabulary:

- `hook`
- `problem-frame`
- `thesis`
- `system-map`
- `mechanism`
- `comparison`
- `tradeoff`
- `demo`
- `caveat`
- `takeaway`
- `scale-jump`
- `human-anchor`

Use `remotion-best-practices` for composition, layout, typography, motion, subtitles, audio mounting, timeline, and rendering. The visual language must be generated from the current content contract and shot intents.
Use `imagegen` through `visual-architect` for bitmap visual assets, exploded diagrams, mechanism diagrams, asset-source cutouts/textures/backgrounds, animation assets, and the final Bilibili cover base. Then route rendered Remotion frame samples and cover to `visual-qa-fixer`; exact Chinese cover text, verified labels, and formulas must be checked visually and regenerated when imagegen owns them.

Read `imagegen-2-visual-playbook.md` before creating visual assets. The default pattern is visual ownership plus visual QA: if imagegen owns the scene, it should generate the key visual, short Chinese text, formulas, labels, numbers, code snippets and UI-like states directly; if Manim/Blender/Three.js/Motion Canvas or another sidecar owns the scene, imagegen should only provide clean asset-source material. If imagegen-owned pixels are wrong, regenerate the image.

For `contradiction`, `mechanism_model`, and `proof_anchor`, avoid static card-only scenes and avoid push-only imagegen plates. Choose a content-derived motion strategy that makes the relevant variable, model, evidence, path, or boundary visibly change.

Remotion is the final timeline and composition layer. Flowcharts, system maps, mechanism diagrams, engineering cutaways, annotated comparisons, and storyboard keyframes must first choose a visual owner: imagegen direct render, sidecar render, real evidence, or another reviewable visual asset. Remotion then assembles timing, masks, highlights, subtitles and sampling. Pan/zoom/fade alone does not count as animation.

Cover-only imagegen is a false pass. Before post-render/publish, body semantic scenes must reference existing `assets/imagegen/*` bitmap assets, and `content/visual_asset_plan.json` must list those body assets in `asset_jobs` with scene id, asset path, provider/source/prompt provenance, and QA risk. If `asset_jobs` is empty, cover-only, or only placeholder strings, route back to `visual-architect`.

Push-only animation is also a false pass. Before publish, `segments.json` must include `motion_events` for semantic scenes, and `content/visual_qa_report.json` must set `semantic_motion_present: true` and `push_only_animation_present: false`.

2D/3D science visualization routes are open choices:

- Manim or Motion Canvas for force diagrams, equations, vector geometry, state spaces, process maps, and whiteboard derivations.
- Blender or Three.js/WebGL for biomechanics, spatial mechanisms, camera paths, joints, levers, rigid bodies, and 3D object states.
- Matplotlib, PyVista, or scientific Python for data curves, trajectories, vector fields, meshes, point clouds, and simulation frames.
- Rive/Lottie for compact state-machine loops; AI video or imagegen keyframes only for concept texture, transitions, and non-evidence motion plates.

## Real Screenshot vs Schematic vs Formula

- `real-screenshot`: use when the claim depends on an actual UI, experiment, video frame, or visible state. Must preserve screenshot provenance.
- `schematic`: use when the real object is too cluttered, hidden, microscopic, huge, or unavailable. Must label as schematic / not-to-scale when relevant.
- `formula`: use when the explanation depends on symbol correctness. Must preserve LaTeX source and render formulas structurally; formula derivations and continuous variables prefer Manim / Motion Canvas or another exact-animation sidecar.
- `hybrid`: use only when a complex object, system, structure, process, or mathematical relation needs multiple sources; first declare whether imagegen, sidecar/code, or real screenshot owns the semantic layer. Imagegen may be only an asset source.

Never accept imagegen text, formulas, dimensions, labels, or component names without visual QA. If they are wrong, regenerate the imagegen output.

## Narration rules

- Use sentence length that fits the current voice contract and is easy to speak.
- Explain the intuition first, terminology second.
- Let the viewer feel the stake or weirdness before naming the abstraction.
- Say the downside directly; do not oversell.
- Run one narration-polish pass before final `segments.json`.
- Use one continuous master narration track.
- Keep one selected voice identity across the full narration pass; do not fall back to scene-level stitching.
- `production-engineer` owns TTS generation and Remotion rendering together, so voice fixes and render/export fixes stay in one engineering loop.
- On Windows, never pipe raw Chinese contracts through PowerShell here-strings. Write Chinese artifacts from UTF-8 files/scripts or `apply_patch`, and read JSON in PowerShell with `-Encoding UTF8`.

## Bilibili publish loop

- Treat upload as a stateful UI workflow, not a blind submit script. After every destructive or state-changing action, reread the visible form.
- If Bilibili shows duplicate same-title upload task cards, remove duplicates before filling metadata. Deleting a task can reset category/tags/cover/title task state, so revalidate every required field afterward.
- Upload the imagegen cover through the cover editor and click the editor's finish button. A hidden image input value is not enough; the main form must visibly show the custom cover.
- Add tags one at a time and wait for each chip to materialize. Do not leave concatenated tag text sitting in the input.
- Final pre-submit snapshot must include one uploaded task, custom cover visible, final Chinese title, self-made type, correct category, tag chips, and description.
- A successful submit can stay on `/platform/upload/video/frame` and show `稿件投递成功`; the progress page URL can contain `bvid=...`. Record that URL and screenshot in `publish/bilibili_submission_result.json`.

## Demo guidance

- Tool or workflow explainers often benefit from a demo.
- A demo is optional whenever it would improve evidence or clarity.
- Demo is a content choice, not a mandatory fixed slot.
- If a demo beat exists but the real capture is missing, use the beat's Remotion scene as a temporary placeholder.

## Publish notes

Each project should keep:

- title candidates
- short description bullets
- tags
- style reminders
- the one-sentence `why_now` promise
