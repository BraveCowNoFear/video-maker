# Audio Visual Sync Contract

`video-maker` 的默认主路径是口播驱动动画：先锁定自然口播和触发词，再让时间轴、画面状态、motion events、frame samples、视觉 QA、音频听审和 ASR 回查互相校验。

## Required Fields

每个依赖动画、镜头路径、变量变化或证据揭示的 shot 必须声明 sync evidence。三态只是其中一种格式：

```json
{
  "spoken_triggers": [
    {
      "id": "trig-001",
      "phrase": "触发词",
      "time_sec": 1.25,
      "motion_event_ref": "event-001"
    }
  ],
  "motion_events": [
    {
      "id": "event-001",
      "verb": "flow|draw|cross_out|accumulate|transform_state",
      "target": "visible_object_or_variable",
      "t_start": 1.1,
      "t_end": 2.0,
      "reason": "这次运动解释什么"
    }
  ],
  "state_before": "",
  "state_mid": "",
  "state_after": "",
  "sample_frames": [
    {
      "label": "setup|reveal|result|wide|detail|proof|camera_sample",
      "time_sec": 0,
      "why_this_sample_matters": ""
    }
  ],
  "primary_variable": "",
  "viewer_should_track_variable": ""
}
```

如果镜头不是连续变量动画，可以不用 `state_before/state_mid/state_after`，但必须提供等价的 `sample_frames`、proof frames、camera path samples、sidecar frame manifest 或 data-frame manifest。`spoken_triggers` 可以先由字符位置估算时间码，但发布前必须由真实音频听审或 ASR/timeline 回查校准。

## Remotion Props

`scripts/prepare_remotion_props.py` 必须把 motion contract 带入 `remotion/input-props.json`：

- `spokenTriggers`
- `motionEvents`
- `arrowEvents`
- `whiteboardEvents`
- `mechanismLayerEvents`
- `stateBefore`
- `stateMid`
- `stateAfter`
- `sampleFrames`
- `primaryVariable`
- `viewerShouldTrackVariable`

如果 props 丢了视觉 owner、视觉来源、事件、采样证据或同步信息，说明动画和口播已经在装配层断开，发布失败。

## Frame Samples

每个同步解释 shot 至少有语义采样证据。连续变量动画可采样：

- `state_before`
- `state_mid`
- `state_after`

其他镜头可采样 `setup/reveal/result`、`wide/detail/proof`、camera path samples、sidecar render frames 或 data-frame manifest。抽帧必须显示变量、路径、模型、证据、边界或视角发生语义变化。整图位置变化、推拉、缩放、淡入淡出、字幕变化和发光变化不算。

## Visual QA Report

`content/visual_qa_report.json` 必须包含：

```json
{
  "semantic_motion_present": true,
  "push_only_animation_present": false,
  "voice_timing_manifest_checked": true,
  "audio_visual_sync_verified": true,
  "semantic_sample_evidence_present": true,
  "per_scene_motion_checks": [],
  "spoken_trigger_sync_checks": [],
  "remotion_props_contract_checked": true
}
```
