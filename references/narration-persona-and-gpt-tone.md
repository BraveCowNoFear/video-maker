# Narration Voice And GPT Tone Gate

`narration-polisher` 的目标不是把稿子“润色得更高级”，而是让观众第一次听就顺着因果链理解。人设、亲疏距离、幽默程度、节奏和声线目标都必须由本期内容、受众、证据和标题承诺生成；本文件只定义反模板检查，不提供固定声线模板。

## Voice Contract

每个项目保存一份本期专用 contract：

```json
{
  "narration_style_profile": {
    "profile_id": "episode_specific",
    "viewer_relationship": "",
    "authority_source": "",
    "sentence_music": "",
    "allowed_moves": [],
    "forbidden_moves": ["模板反转", "假悬念", "口号式总结", "营销式夸张", "为了像真人乱加口头禅"]
  },
  "voice_contract": {
    "persona_name": "",
    "knowledge_posture": "",
    "humor_bounds": "",
    "certainty_style": "",
    "forbidden_traits": ["播音腔", "客服腔", "论文腔", "广告腔", "AI 总结腔"]
  }
}
```

## Beat Schema

`content/narration_polish.json` 的每个 beat 至少补齐：

```json
{
  "beat_id": "scene-001",
  "polished_narration": "",
  "tts_text": "",
  "spoken_units": [
    {
      "text": "",
      "pause_after_ms": null,
      "emphasis_words": [],
      "tone": "",
      "breath_group": ""
    }
  ],
  "gpt_tone_audit": {
    "status": "passed|revise|hard_fail",
    "hits": [],
    "metrics": {
      "template_hits_per_1000_chars": 0,
      "written_register_hits_per_1000_chars": 0,
      "max_sentence_cjk": 0,
      "long_sentence_count": 0,
      "empty_transition_count": 0
    },
    "rewrite_required": false,
    "rewrite_done": false
  },
  "voice_contract_fit": {
    "status": "passed|revise|hard_fail",
    "violations": []
  }
}
```

## GPT Tone Rules

Hard or warning patterns:

- 模板反转：`不是.*而是`、`你可能以为.*其实`
- 空泛承接：`这背后的关键是`、`这就引出了`
- 视频套路：`让我们先来看看`、`在这个视频中`、`接下来我们来看`
- 书面腔：`进行`、`实现`、`具有`、`其`、`该`、`由于`、`因此`、`此外`、`然而`、`从而`
- 翻译腔：`这就是为什么`、`被设计来`、`有能力去`、`当.*涉及到`
- 假悬念：`你绝对想不到`、`更离谱的是`、`接下来才是重点`、`答案可能超乎你的想象`
- 空泛总结：`综上所述`、`总的来说`、`从本质上说`

Thresholds:

- `max_template_hits_per_1000_chars`: 3
- `max_written_register_hits_per_1000_chars`: 12
- `max_sentence_cjk_soft`: 38
- `max_sentence_cjk_hard`: 55
- `max_same_transition_repeats`: 1

命中不一定逐字删除，但必须记录在 `gpt_tone_audit.hits[]`。发布前不得残留 `status=hard_fail` 或 `rewrite_required=true` 且 `rewrite_done!=true`。

## Optional Dialogue Mode

可选双人提问式科普只有在本期内容需要时才启用：

```json
{
  "dialogue_mode": {
    "enabled": false,
    "schema": "episode_specific_questioner_explainer",
    "rendering_mode": "single_voice_roleplay|dual_locked_speakers",
    "questioner_role": "提出误解、追问、卡住点",
    "explainer_role": "建模型、纠偏、推进结论",
    "turn_rules": {
      "questioner_max_consecutive_turns": 1,
      "explainer_must_advance_model_each_turn": true,
      "no_empty_banter": true
    }
  }
}
```

提问者不能明知故问，解释者不能端着输出论文摘要。每轮对话都要推进一个认知动作。
