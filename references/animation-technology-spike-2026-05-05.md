# Animation Technology Spike 2026-05-05

本记录用于把 `video-maker` 从“静态卡片 + 镜头推拉”升级成“口播驱动的语义动画”。结论不是把所有东西都塞进一个工具，而是每个 shot 先声明认知动作，再选最可控、最容易验收的制作路线。

## Sources Checked

- OpenAI video generation guide: `https://developers.openai.com/api/docs/guides/video-generation`
- OpenAI Sora 2 model page: `https://developers.openai.com/api/docs/models/sora-2`
- Motion Canvas docs: `https://motioncanvas.io/docs/`
- Motion Canvas rendering docs: `https://motioncanvas.io/docs/rendering/`
- Manim Community docs: `https://docs.manim.community/en/stable/reference_index/animations.html`
- Manim Community homepage: `https://www.manim.community/`
- Three.js WebGLRenderer docs: `https://threejs.org/docs/pages/WebGLRenderer.html`
- Blender Python API / rigid body docs: `https://docs.blender.org/api/current/bpy.ops.rigidbody.html`
- Matplotlib animation docs: `https://matplotlib.org/stable/api/animation_api.html`
- PyVista movie examples: `https://docs.pyvista.org/examples/02-plot/movie.html`
- Lottie docs: `https://docs.lottiefiles.com/en/format/lottie-json`
- Rive state machine docs: `https://rive.mintlify.dev/docs/editor/state-machine/state-machine`

## Local Probe Result

- `remotion`: available via Node `v24.14.0`; use as the final composition and render path.
- `motion_canvas`: npm package available; probed version on 2026-05-05 was `3.17.2`; use as sidecar when a deterministic vector timeline is worth the extra stack.
- `threejs`: npm package available; probed version on 2026-05-05 was `0.184.0`; use for spatial 3D explanation with explicit camera/frame QA.
- `lottie`: npm package available; probed version on 2026-05-05 was `5.13.0`; use for small reusable loops, not dense science derivations.
- `rive`: npm package available; probed version on 2026-05-05 was `2.37.5`; use for state-machine visuals, not exact proof scenes.
- `manim`: installed in `C:\Users\Clr\.cache\video-maker\manim-venv`; probed version `Manim Community v0.20.1`; real variable-animation sidecar render passed.
- `blender`: installed at `C:\Program Files\Blender Foundation\Blender 5.1\blender.exe`; probed version `Blender 5.1.1`; real 3D state-change sidecar render passed.
- `openai_video_api`: no `OPENAI_API_KEY` in the local environment; policy added, live generation not attempted in this spike.

## Decision Matrix

| Route | Sentence Sync | Control / Automation | Bilibili Science Fit | Variables / Mechanisms / Causal Chains | Visual QA | Cost / Risk |
|---|---|---|---|---|---|---|
| `remotion_final_composition` | strong | strong | strong | assembly, subtitles, masks, timing, frame sampling | strong: exact frame sampling | low local cost; final path |
| `imagegen_keyframes_remotion_motion_shell` | strong | medium-strong | strong | strong for cutaways, systems, complex objects | medium-strong: pixel QA + regeneration | image text/symbol failure risk |
| `manim_python_math_animation` | strong | strong | strong for math/geometry | strong for continuous variables and derivations | strong deterministic frames | install/style integration cost |
| `motion_canvas_timeline_animation` | strong | strong | strong for whiteboard/vector explanation | medium-strong | strong image sequence output | second TypeScript animation stack |
| `threejs_webgl_3d_scene` | medium-strong | medium | medium-strong for spatial state/geometry | strong for 3D state spaces and pipelines | medium: camera/pixel checks needed | shader/browser maintenance risk |
| `blender_3d_modeling_or_physics` | medium | medium | medium for hardware/physical mechanism shots | strong for 3D, rigid body, physical demos | medium-strong via PNG sequence | slow render, high maintenance |
| `scientific_python_data_or_simulation_frames` | medium-strong | strong | strong for measured/derived data | strong for curves, trajectories, vector fields, meshes, simulations | strong if data/source manifest is preserved | style integration and data provenance cost |
| `ai_video_generation` | weak-medium | weak | medium for mood, transitions, concept clips | weak for exact variables and proof | weak: semantic drift is hard to quantify | API/cost/failure variability |
| `rive_lottie_gsap_vector_motion` | medium-strong | strong | medium for icons, loops, micro mechanisms | medium | strong for small vector states | not enough for dense science derivation |

## Default Choice

Default production stack:

1. `narration_timed_remotion_composition`: Remotion handles audio mounting, timeline, subtitles, frame sampling, reveal order, masks, transitions and final assembly.
2. `imagegen_semantic_plates_or_keyframes`: imagegen owns complex visual bases, mechanism cutaways, system maps, labels, formulas, storyboard keyframes and cover visuals when it is the visual owner.
3. `per_shot_sidecar_engine`: use Manim for math/geometry, Motion Canvas for vector whiteboard beats, Three.js/Blender for spatial or physical scenes, scientific Python for data/simulation frames, and AI video only for non-evidence background, transition, concept texture or short non-primary-variable shots.

Static imagegen pan/zoom is not acceptable because it does not prove that `primary_variable` changes with narration. If subtitles are hidden and the causal chain disappears, the shot failed.

## Required Shot Fields

Every nontrivial sync-critical shot must include reviewable evidence, but the sample protocol should match the visual idea:

- `visual_technology_choice`: `engine`, `engine_role`, `fallback_engine`, `why_this_engine`, `why_not_static_imagegen`, `render_artifact_type`
- `sync_contract`: `spoken_triggers`, `trigger_timecodes` or equivalent timing anchors, `frame_ranges`, `motion_events`, and a sample protocol such as state triplet, setup/reveal/result, proof frames, camera path samples, sidecar frame manifest, or data-frame manifest
- `semantic_motion_assertion`: `primary_variable`, `viewer_should_track_variable`, `semantic_delta_per_sample`, `subtitle_hidden_causal_chain_visible`
- `engine_provenance`: `source_assets`, `render_command`, `determinism_level`, `rerenderable`, `external_api_used`
- `ai_video_policy`: `allowed_role`, `not_evidence`, `not_primary_variable`, `consistency_risk`, `fallback_if_failed`

## Blockers

- `semantic_motion_present` is not `true`.
- `push_only_animation_present` is not `false`.
- A sync-critical shot has no semantic sample evidence.
- A `spoken_trigger` does not link to a visible `motion_event`.
- A `motion_event` produces no visible state delta in frame samples.
- AI video is used as evidence, a precise mechanism, or the primary tracked variable.
- Three sampled frames only show pan, zoom, fade, glow, parallax, subtitle changes or whole-image push.
