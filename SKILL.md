---
name: video-maker
description: Lean workflow for making Bilibili tech/science explainer videos with minimal contracts, commercial TTS narration, sidecar visualization, FFmpeg assembly, QA, and publish handoff.
---

# Video Maker

Use this skill to create or maintain Bilibili tech/science explainer projects: a few shared artifacts, evidence-aware writing, episode-specific visuals, commercial TTS, sidecar rendering, FFmpeg assembly, QA, and publish handoff.

Only the voice layer has a stable template. Everything else is guidance, inspiration, or an acceptance check. Do not fix style, structure, palette, duration, scene count, creator benchmark, cover formula, or visual language unless the user asks.

Do not use Remotion for new animation or semantic motion. Do not use HTML/CSS/browser frontend pages as the visualization layer for new explanatory scenes. Old Remotion or HTML scene files may be inspected for historical comparison only. New projects render sidecar clips with Manim, Blender, Motion Canvas, Three.js, imagegen, or real evidence as appropriate, then assemble with FFmpeg.

## Quick Start

```powershell
$skillRoot = "C:\Users\Clr\.codex\skills\video-maker"
$python = "C:\Users\Clr\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"

& $python "$skillRoot\scripts\bootstrap_project.py" `
  --root "C:\Users\Clr\Desktop\Video Maker\bilibili projects\my-video" `
  --topic "your topic" `
  --slug "your-topic-slug"

& $python "$skillRoot\scripts\doctor.py" --root "C:\Users\Clr\Desktop\Video Maker\bilibili projects\my-video"
& "C:\Users\Clr\Desktop\Video Maker\bilibili projects\my-video\scripts\render_all.ps1" `
  -Root "C:\Users\Clr\Desktop\Video Maker\bilibili projects\my-video"
```

If `voice_jobs/tts_audition.json` is missing, `render_all.ps1` creates MiniMax A/B samples and stops. After skill updates, refresh project scripts with `scripts/sync_project_scripts.py --all-default-projects` or `--root <project>`.

## Roles

For full production, the main agent coordinates and may delegate: `content-strategist`, `script-writer`, `visual-architect`, `visual-qa-fixer`, `production-engineer`, and `acceptance-reviewer`.

## Core Artifacts

Source contracts:

```text
content/content_contract.json
content/evidence_map.json
content/script.json
content/visual_plan.json
content/segments.json
content/qa_report.json
```

Runtime/publish outputs include `content/project.json`, `content/render_manifest.json`, `audio/master.wav`, `voice_jobs/tts_*`, `publish/cover.png`, `publish/bilibili_publish_job.json`, and `publish/bilibili_submission_result.json`.

Avoid reviving old split contracts unless explicitly comparing historical projects.

## Workflow

1. Define the content contract: root question, audience, confusion, evidence carrier, answer shape, boundaries, and transfer rule.
2. Map evidence for core claims, confidence, and overclaim boundary.
3. Write the script as spoken Chinese. Include a natural topic-specific Bilibili up主-style opening and a clean ending; these are creative goals, not fixed catchphrases.
4. Plan visuals per scene with owner, engine, source/provenance, cognitive change, and render output. Use Manim first for formulas, graphs, vector fields, geometry, and other precise 2D mathematical explanations. Choose engines to serve the explanation, not a house style.
5. Compile `segments.json` from the script and visual plan.
6. Generate and approve commercial TTS samples, then create one `audio/master.wav` unless the user accepts another mode.
7. Render sidecar clips and assemble with FFmpeg.
8. Review pixels, audio, content, cover, and publish readiness; record fixes.
9. Upload through already logged-in Edge/Bilibili when approved, then record result URL or BV id.

## Hard Gates

These are checks, not creative templates:

- Evidence: core claims must appear in `evidence_map.claims[]`.
- Script shape: include an opening beat and an ending beat.
- Remotion/HTML: no new visual plan, render command, segment, or sidecar may use Remotion, HTML, CSS, browser frontend pages, or `html2d` as the visualization layer.
- Manim: precise formula, graph, vector-field, variable, and geometry scenes should prefer `manim` unless another professional animation engine is justified in the scene notes.
- Visual responsibility: explanatory visuals need clear owner/source; imagegen must not become decoration when exact explanation is needed.
- Motion: mechanism/proof/contradiction scenes need visible cognitive change; pan/zoom alone does not count.
- Audio: final commercial TTS must have audition, feasibility, master status, and listening review.
- Publish: before final submit, visibly verify one upload task, cover, metadata, tags, intro, and result recording.

## References

- `references/schema.md`: minimal fields.
- `references/acceptance-rubric.md`: review checks.
- `references/tts-prompting.md`: stable voice template and TTS tips.
- `references/visualization-engines.md`: engine suggestions.
- `references/html-frontend-scenes.md`: deprecated HTML visualization notes; read only to avoid old patterns.

## Creative Guidance

- Let each episode decide its own structure, pacing, visual language, and cover.
- Treat content/visual notes as prompts for judgment, not templates to fill.
- Use imagegen, Manim, Blender, Three.js, Motion Canvas, or real evidence when they fit the cognitive job.
- Do not choose `html2d`, HTML/CSS, React, Next, shadcn, or frontend pages for the video visualization layer.
- Keep `project.json` small: runtime paths, provider settings, output names, and publish preferences.
