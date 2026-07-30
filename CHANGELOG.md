# Changelog

本项目采用简化的 Keep a Changelog 风格记录面向使用者和贡献者的可见变化。

## Unreleased

### Added

- 首批 AI Agent 项目精读、图解、学习任务和学习笔记骨架。
- Ponytail 项目精读、证据、图解、学习任务和进度记录。
- `scripts/check-agent-dive.py` 内容一致性校验。
- 6 个 Python 教学示例，覆盖 Agent Loop、SDK 工具循环、工具注册与并发、RAG 和 MCP 风格调用。
- GitHub 开源社区文件、Issue/PR 模板和 CI 校验配置。

### Changed

- 将仓库许可证从占位说明调整为正式 MIT License。
- 强化项目校验：检查 JSON 顶层类型、源码 commit、进度状态、Markdown 围栏、英文索引覆盖、项目计数和未索引目录。
- 以 AST 白名单替代 MCP 示例计算器中的 `eval()`，并为 Anthropic SDK 工具错误补充 `is_error` 语义和非 `tool_use` 停止处理。
- 同步中英文项目入口、示例状态和当前指标，修复未闭合代码块与文本文件末尾换行。

### Notes

- 当前样例多处于 `analyzing` 状态。没有 `evidence.md` 证据前，不应把生成文档视为已完成运行验证。
