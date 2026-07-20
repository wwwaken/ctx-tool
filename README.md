# ctx-tool

从 Claude Code 会话导出上下文为统一格式，并注入新会话。

- export.py — 手动解析单个 transcript jsonl
- hook_export.py — Stop hook：会话结束自动导出到 ~/.ctx/sessions/
- inject.py — SessionStart hook：把本项目最近一次会话摘要注入新会话
