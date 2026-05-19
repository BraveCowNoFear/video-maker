# Video Maker v2 Schema

This is the complete v2 source artifact schema. Keep fields useful and sparse; omit empty optional details instead of filling placeholders.

## `content/content_contract.json`

```json
{
  "version": "v2",
  "status": "draft|locked",
  "topic": "",
  "root_question": "",
  "false_easy_answer": "",
  "why_it_is_hard": "",
  "audience": "",
  "assumed_knowledge": [],
  "answer_shape": "",
  "primary_evidence_carrier": "",
  "outline": [
    {
      "id": "s01",
      "job": "",
      "viewer_confusion": "",
      "claim": "",
      "needed_evidence": [],
      "depth_boundary": "",
      "visual_job": ""
    }
  ],
  "transfer_rule": "",
  "do_not_claim": []
}
```

## `content/evidence_map.json`

```json
{
  "version": "v2",
  "status": "draft|locked",
  "claims": [
    {
      "id": "c01",
      "claim": "",
      "support_type": "source|calculation|experiment|screen-recording|inference",
      "source_refs": [],
      "proof_anchor": "",
      "confidence": "high|medium|low",
      "overclaim_boundary": ""
    }
  ]
}
```

## `content/script.json`

```json
{
  "version": "v2",
  "status": "draft|locked",
  "voice_direction": {
    "speaker": "",
    "pace": "",
    "tone": "",
    "avoid": ["AI read", "broadcast", "customer-service"]
  },
  "beats": [
    {
      "id": "s01",
      "claim_refs": ["c01"],
      "draft_text": "",
      "spoken_text": "",
      "tts_text": "",
      "gpt_tone_audit": {
        "status": "passed|needs_rewrite",
        "notes": ""
      }
    }
  ]
}
```

## `content/visual_plan.json`

```json
{
  "version": "v2",
  "status": "draft|locked",
  "visual_language": "",
  "cover_strategy": "",
  "scenes": [
    {
      "id": "s01",
      "visual_owner": "imagegen|sidecar-code|real-evidence|hybrid-layered",
      "cognitive_change": "",
      "visual_source": {
        "kind": "imagegen|manim|threejs|blender|motion-canvas|screenshot|video-frame|other",
        "path": "",
        "provenance": ""
      },
      "motion": {
        "required": false,
        "events": [],
        "sync_evidence": []
      },
      "qa_risks": []
    }
  ]
}
```

## `content/segments.json`

Final compiled timeline. This is a runtime contract, not a brainstorming file.

```json
[
  {
    "id": "s01",
    "start": 0,
    "duration": 12,
    "tts_text": "",
    "claim_refs": ["c01"],
    "visual_owner": "imagegen|sidecar-code|real-evidence|hybrid-layered",
    "visual_source": "",
    "motion_events": [],
    "spoken_triggers": []
  }
]
```

## `content/qa_report.json`

```json
{
  "version": "v2",
  "status": "pending|passed|failed",
  "checks": {
    "content": "pending|passed|failed",
    "evidence": "pending|passed|failed",
    "visual_pixels": "pending|passed|failed",
    "semantic_motion": "pending|passed|failed",
    "audio": "pending|passed|failed",
    "cover": "pending|passed|failed",
    "publish_handoff": "pending|passed|failed"
  },
  "reviewed_artifacts": [],
  "visual_fixes": [
    {
      "artifact_path": "",
      "finding": "",
      "fix_applied": "",
      "rerendered_output_path": "",
      "status": "fixed|routed_back|accepted_risk"
    }
  ],
  "blockers": [],
  "go_no_go": "pending|go|no-go"
}
```

## `content/project.json`

`project.json` is intentionally small:

```json
{
  "version": "v2",
  "topic": "",
  "slug": "",
  "output_name": "",
  "voice_provider": "local-qwen",
  "preview_voice_provider": "preview-edge-tts",
  "qwen": {
    "python_executable": "",
    "model_dir": "",
    "profile": "",
    "speaker": "",
    "language": "Chinese",
    "runtime_instruct": "自然中文科技讲解口播；保持同一声线、气质、语速和停顿。开头直接进入正文；英文名和缩写按中文语境自然带过。避免乱码、外语混入、播音腔和 AI 读稿感。",
    "attn_implementation": "sdpa",
    "dtype": "bfloat16",
    "synthesis_timeout_sec": 900
  },
  "remotion": {
    "composition_id": "VideoMaker",
    "fps": 30,
    "width": 1920,
    "height": 1080
  },
  "publish": {
    "platform": "bilibili",
    "cover_path": "publish/cover.png",
    "browser": "edge-stable"
  },
  "voice_review": {
    "full_audio_review_status": "pending|passed|failed",
    "human_like_delivery": false,
    "ai_voice_detectability": "pending|not_detectable|detectable",
    "notes": ""
  }
}
```

## `publish/bilibili_submission_result.json`

Written after real Bilibili submission, not before.

```json
{
  "version": "v2",
  "status": "draft|submitted|failed",
  "submitted_at": "",
  "result_url": "",
  "progress_url": "",
  "bvid": "",
  "visible_verification": {
    "one_upload_task": false,
    "custom_cover_visible": false,
    "metadata_checked": false,
    "tags_landed": false,
    "intro_checked": false
  },
  "screenshots": [],
  "notes": ""
}
```
