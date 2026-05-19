---
name: video-maker-v2
description: Lean v2 workflow for making Bilibili tech/science explainer videos with minimal contracts, strict QA, local Qwen3-TTS, Remotion assembly, imagegen/sidecar visual assets, cover generation, and publish handoff. Use when the user asks to create or maintain a video-maker v2 project, simplify the original video-maker workflow, produce a Bilibili explainer with fewer artifacts, test the v2 architecture, or compare against the original video-maker skill.
---

# Video Maker v2

Use this as the lean replacement for the deprecated v1 `video-maker` skill. It keeps the hard-won production gates, but removes the workflow-engine feel: fewer contracts, less duplicated policy, no legacy migration maze, and no fixed visual templates.

## Quick Start

```powershell
$skillRoot = (Get-Location).Path
$python = if ($env:VIDEO_MAKER_PYTHON) { $env:VIDEO_MAKER_PYTHON } else { "python" }
$projectRoot = Join-Path $env:USERPROFILE "Desktop\Video Maker\bilibili projects\my-video-v2"

& $python "$skillRoot\scripts\bootstrap_project.py" `
  --root $projectRoot `
  --topic "your topic" `
  --slug "your-topic-slug"

& $python "$skillRoot\scripts\doctor.py"
& "$projectRoot\scripts\render_all.ps1" -Root $projectRoot
```

## Roles

The main agent is still coordinator, but v2 uses six roles instead of the old seven:

1. `content-strategist`: writes `content/content_contract.json` and `content/evidence_map.json`.
2. `script-writer`: writes `content/script.json`, including draft beats, final spoken text, and TTS text.
3. `visual-architect`: writes `content/visual_plan.json`, creates Remotion/imagegen/sidecar assets, and creates `publish/cover.png`.
4. `visual-qa-fixer`: checks actual rendered pixels and cover pixels, applies light visual fixes, regenerates bad assets when the visual owner does not change, and records fixes in `content/qa_report.json`.
5. `production-engineer`: prepares Remotion props, Qwen voice jobs, audio, optional pixel evidence, and final render.
6. `acceptance-reviewer`: writes final `content/qa_report.json` after checking content, visual pixels, audio, and publish readiness.

Use subagents when making a full production video; keep coordinator on planning, task packets, simple commands, integration, and go/no-go.

## Minimal Artifacts

Production projects use only these source contracts:

```text
content/content_contract.json
content/evidence_map.json
content/script.json
content/visual_plan.json
content/segments.json
content/qa_report.json
```

Runtime outputs:

```text
remotion/input-props.json
audio/master.wav
voice_jobs/qwen_ab_audition.json
voice_jobs/qwen_feasibility.json
voice_jobs/qwen_master_status.json
publish/cover.png
publish/cover_prompt.md
publish/bilibili_publish_job.json
publish/bilibili_submission_result.json
```

Do not recreate v1's split contracts (`problem_contract`, `audience_contract`, `opening_contract`, `meaning_contract`, `depth_contract`, `detail_weave`, `style_contract`, `shot_intents`, `visual_asset_plan`, `visual_qa_report`, `acceptance_report`). v1 is deprecated; use it only as historical context when explicitly comparing old projects.

## Workflow

1. Lock the content contract: root question, false easy answer, why it is hard, audience, answer shape, evidence carrier, outline beats, depth boundaries, and transfer rule.
2. Map evidence: every core claim needs source refs, confidence, proof anchor, and overclaim boundary.
3. Write and polish script in one artifact: each beat has `draft_text`, `spoken_text`, `tts_text`, and a short GPT-tone audit.
4. Plan visuals per scene: each scene declares one visual owner (`imagegen`, `sidecar-code`, `real-evidence`, or `hybrid-layered`), source/provenance, cognitive change, and motion/sync evidence when needed.
5. Compile `segments.json`: final scene list, narration text, visual source, motion events, and timing hints.
6. Generate Qwen A/B samples, approve one voice setting, then generate one full `audio/master.wav` unless the user explicitly accepts a fast chunked mode.
7. Render the final video and any project-specific pixel evidence the visual plan asks for.
8. `visual-qa-fixer` checks actual pixels and cover pixels, fixes light bugs, and records `qa_report.visual_fixes`.
9. Run `scripts/quick_check.py`; then `acceptance-reviewer` performs pixel/audio/content review and fills `content/qa_report.json`.
10. Generate cover after local QA and title lock.
11. Prepare publish job; upload with already logged-in Edge via `browser-harness` first, UI fallback only for file chooser/CAPTCHA/system-dialog blockers, then record `publish/bilibili_submission_result.json`.

## Hard Gates

- Evidence: no core claim without `evidence_map.claims[]`.
- Visual ownership: one owner per scene; no imagegen backdrop where Remotion variables secretly carry the explanation.
- Body visuals: explanatory scenes need body visual sources, not cover-only imagegen.
- Semantic motion: mechanism/proof/contradiction scenes need visible cognitive change; pan/zoom alone fails.
- Audio: local Qwen final voice must have passed A/B, feasibility, master status, and full listening review.
- QA: publish requires `qa_report.go_no_go = "go"`, every required `qa_report.checks` item set to `passed`, no unresolved blockers, and any visual fixes recorded.
- Bilibili: final submit requires visible verification of one upload task, custom cover, metadata, tags, intro, and `publish/bilibili_submission_result.json` with result URL/BV id.

## References

Read only what is needed:

- `references/schema.md`: exact minimal JSON fields.
- `references/acceptance-rubric.md`: reviewer checklist and failure routing.

## Design Rules

- Let content drive visual language, voice, structure, pacing, and cover. Do not use fixed house style, fixed palette, fixed scene template, fixed voice persona, or fixed duration.
- Put creative freedom in writer/visual roles; put strict checks in `quick_check.py` and `acceptance-reviewer`.
- Keep Remotion as final assembly and render path, but do not scaffold fixed scene code. `visual-architect` writes episode-specific code.
- Keep `project.json` small: runtime paths, provider settings, output names, and publish preferences only.
