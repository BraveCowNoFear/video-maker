# Video Maker

[English](./README.md) | [简体中文](./README.zh-CN.md)

`video-maker` is a Codex skill for end-to-end Bilibili explainer-video production on Windows.

## Repo Map

- `SKILL.md`: entrypoint and operating rules.
- `scripts/bootstrap_project.py`: full new-project scaffold plus runtime helper generation.
- `scripts/bootstrap_video_project.py`: low-level content scaffold used by the full bootstrap wrapper.
- `scripts/upgrade_project.py`: upgrade existing projects and copy runtime helper scripts.
- `references/artifact-contract.md`: canonical artifact and publish-gate checklist.
- `references/agent-orchestration.md`: coordinator/subagent ownership.
- `references/bilibili-tech-explainer-workflow.md`: beat-driven explainer workflow.
- `references/explainer-visual-asset-rules.md`: visual ownership, imagegen, sidecar, Remotion, and QA rules.
- `references/imagegen-2-visual-playbook.md`: imagegen production rules for direct-rendered visuals with visual QA and regeneration.
- `references/narration-polisher.md`: narration polishing responsibilities and output shape.
- `references/chinese-voice-rules.md`: Chinese voice QA and master-track rules.
- `references/video-acceptance-rubric.md`: final QA gates.
- `scripts/doctor.py`: environment checker.

## Model

Default flow:

1. `coordinator` creates the project, runs simple commands, assigns subagent task packets, and makes final go / no-go decisions.
2. `content-strategist` writes problem, audience, opening, meaning, outline, depth, detail, and evidence contracts.
3. `script-writer` writes `content/script_draft.json`.
4. `narration-polisher` polishes the finished draft into natural Bilibili narration in `content/narration_polish.json`.
5. `coordinator` compiles shot intents and render-ready segments from the approved narration.
6. `visual-architect` designs the episode-specific visual language, imagegen assets, animation plan, Remotion code, and cover base.
7. `visual-qa-fixer` inspects Remotion frame samples and `publish/cover.png`, then fixes Remotion code/assets/cover text or regenerates imagegen outputs until visual blockers are gone.
8. `production-engineer` owns Qwen audition, feasibility, master-track audio, Remotion props, timeline, render, and export.
9. `acceptance-reviewer` checks real screenshots, key Remotion code, content contracts, and full audio.
10. Publish handoff runs only after video, cover, metadata, visual QA, and acceptance all pass.

Stable rules:

- New projects do not use fixed Remotion scene templates; `visual-architect` writes `remotion/src/Video.tsx` for each episode from the content contract and shot intents.
- The skill has no default brand style, palette, cover prompt, creator benchmark, page skeleton, persona, speaker, or pace target.
- Visual and voice choices must be generated from the current topic, audience, evidence, shot intent, and A/B results.
- Remotion remains the final composition/render path; imagegen, sidecars, scientific Python renders, and real screenshots compete per scene based on explanatory value.
- Full-audio approval requires `voice_profile.full_audio_review_status = passed`; spot checks are supporting notes only.
- Bilibili cover generation happens after title lock and local QA, not during early content phases.

For real Bilibili publishing, use `browser-harness` first against the logged-in Edge session, then fall back to `desktop-control-for-windows` only for native file chooser, drag/drop, captcha, or system popups.

See [SKILL.md](./SKILL.md) for usage and the companion `remotion-best-practices` skill for Remotion execution.

## License

MIT
