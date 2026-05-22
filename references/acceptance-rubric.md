# Video Maker Acceptance Rubric

Use this as an independent review checklist, not a creative template.

## Content

Pass when the video answers the root question, corrects the false easy answer, uses evidence honestly, and ends with a useful takeaway. The opening should feel like a real Bilibili creator beginning this specific video; the ending should close the argument.

Route back to `content-strategist` when the explanation is shallow, scattered, unsupported, or overclaims.

## Narration

Pass when spoken text sounds like natural Chinese, not essay Chinese or translated English. Remove stiffness, fake suspense, filler transitions, and generic value props. Keep only the voice template fixed.

Route back to `script-writer` for rewrite issues; route to `production-engineer` only when the text is good but voice generation is bad.

## Visuals

Pass when actual pixels show clear source, owner, and cognitive job. Explanatory visuals should explain, not decorate. Exact labels, formulas, arrows, UI states, geometry, and evidence must be legible and truthful.

Remotion is a hard fail for new animation or semantic motion. HTML/CSS/browser frontend pages and `html2d` are hard fails for the visualization layer. Imagegen-only scenes are fine for covers, analogy, mood, or simple visuals, but not for precise proof unless another explicit layer owns exact labels. Manim should be the default candidate for exact 2D formulas, graphs, vector fields, variables, and geometry unless the scene explains why another professional animation engine is better.

Route weak visual ideas to `visual-architect`, render/assembly bugs to `production-engineer`, and small pixel fixes to `visual-qa-fixer`.

## Motion And Sync

Mechanism/proof/contradiction scenes pass only when the viewer can see cognitive change. Pan, zoom, fade, parallax, or decoration alone is not semantic motion.

## Audio

Pass when:

- `tts_audition.json` passed with a selected voice.
- `tts_feasibility.json` passed.
- `tts_master_status.json` passed with `mode=master-track`.
- `content/project.json.voice_review.full_audio_review_status=passed`.
- Delivery is natural, stable, and free of gibberish, speaker drift, broadcast tone, customer-service tone, or obvious AI read.

If the master is natural but slow, use one whole-track speed adjustment and re-review.

## Publish

Pass when final video and cover exist, cover text is checked, `bilibili_publish_job.json` points to existing files, and Bilibili UI shows one upload task, custom cover, title/type/partition/tags/intro. After upload, record result URL, progress URL, or BV id.

## Go/No-Go

Set `qa_report.go_no_go = "go"` only when required checks pass, blockers are empty, and routed-back fixes are resolved.
