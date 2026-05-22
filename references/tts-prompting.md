# MiniMax TTS Prompting

Use this for `tts_text`. TTS is the only stable template layer.

## Stable Voice Template

- Provider/model: MiniMax `speech-2.8-hd`, `language_boost=Chinese`.
- Default voice: `Chinese (Mandarin)_Wise_Women`.
- Fallback voices: `Chinese (Mandarin)_IntellectualGirl`, `Chinese (Mandarin)_Warm_HeartedGirl`, `Chinese (Mandarin)_Mature_Woman`.
- Parameters: `speed=1.15`, `pitch=-1`, `emotion=happy`, mono WAV at 32 kHz.
- Intent: Chinese science explainer female voice, close, clear, lightly curious, and competent.
- Avoid: broadcast news, radio host, customer service, exaggerated suspense, over-acting, and constant interjections.

Keep this voice stable unless the user explicitly changes it. A/B audition validates output and fallback safety.

## Text Tips

- Write spoken Chinese first; use punctuation and short sentences before adding tags.
- Add a topic-specific Bilibili up主-style opening, not a fixed catchphrase or generic "今天我们来聊聊".
- Add a closing beat that lands the takeaway or transfer rule and ends cleanly.
- Use pause markers only where timing matters: `<#0.20#>` small contrast, `<#0.35#>` concept definition, `<#0.70#>` section reset.
- Use pronunciation hints only for terms likely to be misread.

## Avoid

- Do not put stage directions into the text field.
- Do not ask TTS to rescue stiff writing.
- Do not overuse emotional labels, sound tags, or repeated interjections.
