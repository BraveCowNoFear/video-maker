# Chinese Voice Rules

## Goal

把“能出声”升级成“中文观众听着不出戏”，并且让整条视频保持同一个已选 voice identity。voice identity、speaker/profile、语速和基础 instruct 必须由本期内容定位、受众关系、口播文本和 A/B 试听结果决定；本 skill 不再提供固定声线、人设或参考视频。

更严格的发布级自然度与 A/B artifact 见 `references/voice-naturalness-ab-qa.md`。

## Hard Rules

- 不要把英文母语 voice 当成中文默认 voice。
- 中文讲解终版必须完整听完一次，再算通过。
- 发布级 master 前必须做代表性短样 A/B；短样失败时先改文案分句、停顿、术语读法、speaker/profile 或 instruct。
- 如果听起来像播音员、客服、广告配音或 AI 读稿，必须回到 `tts_text` / `spoken_units` / Qwen instruct 重做，不允许只靠后期处理通过。
- 如果任意位置出现乱码、火星语、外语、无意义音节、拟声热场、明显断裂或语速明显不适合本期内容，直接判失败并重生。
- 如果当前 voice 听起来像外国人在念中文，直接判失败。
- 同一条视频里，不要频繁切换 speaker、profile 或基础风格提示词。

## Publish Order For Chinese

1. Local Qwen3-TTS + 本期选定 profile / speaker / instruct + 单一 `master-track`
2. Edge TTS only for preview / rough cut

## Voice Audition Rule

为了减少一次性生成整条 master 后才发现不自然，发布级中文先做代表性短样预听，再生成整条 master。

短样只用于锁定本期 voice settings，不能作为最终拼接片段：

- 开头或第一段模型建立：检查是否直接进入自然中文，没有热场、乱码或外语。
- 高密度解释段：检查英文缩写、型号、数字和术语是否自然。
- 收束或迁移规则段：检查句尾、情绪基线和停顿。

短样通过后直接生成整条视频长度的单一 `audio/master.wav`。如果短样不通过，先改 `tts_text`、术语读法、speaker/profile 或 base instruct；不要用多段 voice 风格硬拼，也不要把短样拼进 master。

## Master Track Rule

- 直接生成整条 `audio/master.*`
- 不保留 scene-level TTS 回退或拼接路径
- 视觉剪辑应该跟随已锁定的完整 narration，而不是为了配音切段去反向决定内容结构

## Local Qwen3 Consistency Rules

- `voice_settings.local_qwen.profile` 和 `speaker` 必须在本期 A/B 前显式选择，不能靠 skill 默认值。
- 基础提示词要写出本期受众关系、表达目标、禁忌倾向和一致性要求。
- 基础提示词必须明确要求：开头直接用标准自然中文进入正文，不要乱码、外语、无意义音节或非中文热场。
- 基础提示词必须明确要求：听起来像 AI 读稿、播音员、客服或广告配音时样音不合格；优先重写分句和停顿再重新生成。
- 一条视频从头到尾保持同一个 profile、同一个 speaker、同一条基础提示词。
- 如果要加额外提示词，只能在统一基础提示词后面追加，不能每个 scene 单独换风格。

## Persona Contract

建议在项目里显式保存一份 voice persona contract，而不是只靠一句 `instruct`。

最少应包含：

- `persona_name`
- `viewer_relationship`
- `temperament`
- `delivery`
- `pace_target_or_reason_unset`
- `emotion_floor`
- `emotion_ceiling`
- `forbidden_traits`
- `single_pass_preferred`
- `fallback_master_track_policy`

## Spoken Text Contract

- 屏幕展示文案和配音文案不必永远一字不差。
- 如果屏幕上有 URL、命令、缩写、数字、型号、日期、英文产品名，优先在 segment 里单独写 `tts_text` / `spoken_text` / `voice_spoken` / `narration_text`。
- 这些字段存在时，TTS 应优先读它们，而不是硬读 `voice`。
- 原则是“观众听起来自然”，不是“让模型把所有字符都机械念出来”。

## Minimum Review Checklist

- 全片有没有明显外国人口音
- 全片是否听得出 AI 配音、播音腔、客服腔或广告腔
- 全片是否都是自然中文，不能有火星语、乱码、外语或无意义音节
- 语速是否适合本期内容和声线；慢到影响观看节奏或快到无法理解就必须重生
- 中文停顿是否自然
- 停顿是否机械，是否像按标点硬切
- 情绪是否过平，是否只有“稳定但没有人味”
- 英文产品名有没有被夸张误读
- 句尾语气是否像人在说话，而不是播报器
- 多段切换后，情绪基线是否一致

## Suggested Agent Behavior

- 先确认当前项目的单一 `master-track` 配置是否完整。
- 先读取 `voice_jobs/qwen_ab_audition.json` 或生成它；没有短样 A/B 记录不能发布。
- 如果走本地 Qwen3，先确认 `voice_settings.local_qwen` 里的 profile / speaker / instruct 已为当前视频显式选择。
- 发布级先做同一 voice identity 的短样预听；短样只用于调参，不进入最终成片或最终拼接。
- 本地 Qwen3 master-track 生成必须先记录 `voice_jobs/qwen_feasibility.json`，再记录 `voice_jobs/qwen_master_status.json`，并使用硬超时；长片可显式提高 timeout，但不能无限等待。
- 生成 master 前必须记录 `tts_text` 字数、目标时长估算和本机 Qwen 可行性。
- `voice_profile.full_audio_review_status = passed` 只在完整听完 master 后写入；抽听只能作为补充记录，不能替代完整听审。
- 推荐用 ASR 回查 `audio/master_asr_review.json` 辅助发现乱码、外语、异常停顿和术语读错；ASR 不能替代人工完整听审。
- 若 `voice_profile.ai_voice_detectability != not_detectable`，先回文案/分句/instruct 重做，再生成 master。
- 最后再运行 `quick_check.py`。
