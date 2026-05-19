# Voice Naturalness A/B QA

发布级中文配音的目标不是“能听懂”，而是尽量听不出 AI 配音。若音频明显是 AI，必须回到文案、分句、停顿和 TTS instruct 重做，不能只调音量、降噪、trim 或 fade。

## A/B Audition Artifact

发布级 Qwen master 前必须写：

```json
{
  "version": "v1",
  "status": "passed|failed",
  "sample_set": ["opening_context", "densest_explanation", "closing_or_transfer"],
  "variants": [
    {
      "variant_id": "A_baseline",
      "text_strategy": "current_tts_text",
      "instruct_strategy": "base",
      "speaker": "episode_selected_speaker",
      "output_path": "voice_jobs/audition/A_opening.wav",
      "review": {
        "human_like_score": 4,
        "ai_voice_detectability": "not_detectable|detectable",
        "broadcast_tone_score": 0,
        "mechanical_pause_score": 0,
        "emotion_flatness_score": 1,
        "term_reading_errors": []
      }
    }
  ],
  "selected_variant_id": "",
  "rejected_reasons": []
}
```

一次只改一个变量：`base_instruct`、分句策略、停顿策略、speaker/profile、术语读法。短样只用于试听和调参，不进入最终成片。

## Text Segmentation

- 单句长度由本期声线和听感决定；过长、过硬或主语丢失时必须拆。
- 一个句子只放一个重音目标。
- 英文缩写、型号、命令、URL、数字必须写入 `tts_text` 的中文读法。
- 停顿优先用标点和换行控制，不用括号提示让 TTS 念出来。

## Qwen Instruct Addendum

基础 instruct 必须包含：

```text
如果听起来像播音员、客服、广告配音或 AI 读稿，本次样音不合格；应先重写文本分句、停顿和 instruct，再重新生成。不要靠调音量、trim、fade 或后期处理掩盖 AI 感。
```

## Human Listening Gate

`voice_profile` 发布前必须记录：

- `full_audio_review_status = passed`
- `ai_voice_detectability = not_detectable`
- `human_like_delivery = true`
- `mechanical_pause_absent = true`
- `broadcast_tone_score <= 1`
- `emotion_flatness_score <= 1`
- `opening_review_status = passed`
- `densest_explanation_review_status = passed`
- `ending_review_status = passed`

如果 `recovery_action_required=true`，必须同时有 `recovery_loop_completed=true`，并说明是重写了 `tts_text`、`spoken_units`、Qwen instruct、speaker/profile 还是重新生成了 master。

## Acceptance Routing

- 明显 GPT 腔：回 `narration-polisher`。
- 分句导致机械停顿：回 `narration-polisher` 改 `spoken_units`，再回 `production-engineer` 试样。
- 声线像播音员/客服/AI：回 `production-engineer` 改 instruct / A-B / speaker；必要时回文案重写。
- 乱码、火星语、外语、无意义音节：直接重生，不做后期修补。
- 完整听审失败：不得只用开头/中段抽听替代。
