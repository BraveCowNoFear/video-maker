# Video Maker

[English](./README.md) | [简体中文](./README.zh-CN.md)

`video-maker` 是一个面向 Codex 的 skill，用于在 Windows 上端到端制作 B 站讲解类视频。

## 仓库地图

- `SKILL.md`：skill 入口和运行规则。
- `scripts/bootstrap_project.py`：新项目完整脚手架和运行时 helper 生成。
- `scripts/bootstrap_video_project.py`：完整 bootstrap 包装器使用的底层内容脚手架。
- `scripts/upgrade_project.py`：升级已有项目并复制运行时 helper 脚本。
- `references/artifact-contract.md`：标准产物和发布闸门清单。
- `references/agent-orchestration.md`：coordinator/subagent 权责边界。
- `references/bilibili-tech-explainer-workflow.md`：按叙事 beat 组织的讲解视频工作流。
- `references/explainer-visual-asset-rules.md`：视觉权责、imagegen、sidecar、Remotion 和 QA 规则。
- `references/imagegen-2-visual-playbook.md`：imagegen 直接成图、视觉 QA 和重生规则。
- `references/narration-polisher.md`：口播润色职责和输出形态。
- `references/chinese-voice-rules.md`：中文旁白 QA 和 master-track 规则。
- `references/video-acceptance-rubric.md`：最终 QA 闸门。
- `scripts/doctor.py`：环境检查器。

## 模型

默认流程：

1. `coordinator` 创建项目、运行简单命令、分配 subagent 任务包，并做最终 go / no-go 决策。
2. `content-strategist` 写问题、观众、开头、意义、提纲、深度、细节和证据合同。
3. `script-writer` 写 `content/script_draft.json`。
4. `narration-polisher` 把完成稿润色成自然 B 站口播，输出 `content/narration_polish.json`。
5. `coordinator` 基于通过的口播编译 shot intents 和可渲染 segments。
6. `visual-architect` 设计当期专属视觉语言、imagegen 资产、动画方案、Remotion 代码和封面底图。
7. `visual-qa-fixer` 检查 Remotion frame samples 和 `publish/cover.png`，修复代码、资产、封面文字或重生 imagegen 输出，直到没有视觉阻塞。
8. `production-engineer` 负责 Qwen audition、可行性检查、master-track 音频、Remotion props、时间线、渲染和导出。
9. `acceptance-reviewer` 检查真实截图、关键 Remotion 代码、内容合同和完整音频。
10. 只有视频、封面、元数据、视觉 QA 和验收都通过后，才进入发布交接。

稳定规则：

- 新项目不使用固定 Remotion scene template；`visual-architect` 必须基于内容合同和 shot intents 为每期编写 `remotion/src/Video.tsx`。
- skill 不内置默认品牌风格、配色、封面提示词、创作者 benchmark、页面骨架、人设、声线或语速目标。
- 视觉和声音选择必须来自当前选题、观众、证据、shot intent 和 A/B 结果。
- Remotion 保持最终 composition/render 路径；imagegen、sidecar、科学 Python 渲染和真实截图按每个场景的解释价值竞争。
- 完整音频通过必须写入 `voice_profile.full_audio_review_status = passed`；抽听只作为辅助记录。
- B 站封面在标题锁定和本地 QA 后生成，不放在早期内容阶段。

真实发布到 B 站时，优先用 `browser-harness` 接管已登录 Edge；只有遇到原生文件选择器、拖放、验证码或系统弹窗时，再回退到 `desktop-control-for-windows`。

使用方式见 [SKILL.md](./SKILL.md)。Remotion 执行遵循配套的 `remotion-best-practices` skill。

## 许可证

MIT
