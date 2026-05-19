# Video Maker v2 Acceptance Rubric

Use this as the independent reviewer checklist. The reviewer may fail the project even when `quick_check.py` passes.

## Content

Pass only when:

- The video answers the root question, not just the topic.
- The false easy answer is corrected.
- Each beat advances one cognitive job.
- The transfer rule is useful and not generic.

Fail to `content-strategist` when the explanation is shallow, scattered, or missing boundaries.

## Evidence

Pass only when every core claim appears in `evidence_map.claims[]` with source refs or an explicit inference boundary.

Fail to `content-strategist` when source refs are missing, confidence is overstated, or visuals imply evidence that does not exist.

## Narration

Pass only when spoken text sounds like natural Chinese, not written Chinese or translated English. Remove template turns such as "not X but Y", fake suspense, filler transitions, and generic value props.

Fail to `script-writer` when the text needs rewriting; fail to `production-engineer` only when the text is good but voice generation is bad.

## Visuals

Pass only when actual rendered pixels prove:

- The visual owner is clear for every explanatory scene.
- Body visual sources exist for body explanation scenes.
- Imagegen is not merely a pretty backdrop for Remotion variables.
- Formula, labels, phase order, arrows, and UI states are correct.
- Mobile readability is acceptable.

Fail to `visual-architect` for visual ownership conflicts or weak visual concepts. Fail to the same owner for imagegen regeneration if text/symbols are wrong. Fail to `production-engineer` for Remotion assembly/crop/render issues.

## Visual QA Fixes

`visual-qa-fixer` handles light pixel-level fixes before final acceptance: typo repair, stale cover replacement, broken crop, unreadable labels, missing glyphs, overlap, wrong imagegen text, and simple Remotion layout bugs.

Pass only when `content/qa_report.json.visual_fixes[]` either records the applied fixes or is empty because no visual fixes were needed. Visual ownership conflicts, weak visual ideas, or scenes where imagegen is only a backdrop for Remotion variables must be routed back to `visual-architect`, not patched over.

## Motion And Sync

Pass only when mechanism/proof/contradiction scenes show visible cognitive change. Camera pan, zoom, push, fade, and parallax alone do not count.

Pass sync only when spoken triggers are visible in frame samples or equivalent sidecar sample evidence.

## Audio

Pass only when:

- Qwen A/B audition passed.
- Feasibility passed before master generation.
- `qwen_master_status.json` says `status=passed` and `mode=master-track`.
- `content/project.json.voice_review.full_audio_review_status=passed`.
- `content/project.json.voice_review.human_like_delivery=true`.
- `content/project.json.voice_review.ai_voice_detectability=not_detectable`.
- No gibberish, foreign-language filler, speaker drift, obvious AI read, broadcast tone, or customer-service tone.

If master is natural but too slow, back up raw audio, apply one whole-track speed adjustment, then re-review.

## Publish

Pass only when:

- `publish/cover.png` exists and is final.
- Cover text is visually checked.
- `publish/bilibili_publish_job.json` references existing video and cover files.
- Before actual publish, Edge/Bilibili UI visibly shows one upload task, custom cover, title, type, partition, tags, and intro.
- After actual publish, `publish/bilibili_submission_result.json` records submitted status plus result URL/progress URL or BV id.

## Required Hard Gates

Final acceptance should stay compact. These eight gates are enough:

- `root_question_answered`
- `evidence_covered`
- `natural_chinese_narration`
- `visual_ownership_clear`
- `body_visual_sources_present`
- `semantic_motion_or_valid_static_proof`
- `qwen_audio_fully_reviewed`
- `bilibili_visible_verification_ready`

## Go/No-Go

Set `content/qa_report.json`:

- `go_no_go = "go"` only when all required checks pass, blockers are empty, and routed-back fixes are resolved.
- `go_no_go = "no-go"` when any blocker remains.
- `go_no_go = "pending"` while production or review is incomplete.
