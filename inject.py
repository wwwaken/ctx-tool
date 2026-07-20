import json
import sys
import os
import glob

# SessionStart 的 stdin 里有 cwd（你从哪个目录启动的）
hook_input = json.load(sys.stdin)
cwd = hook_input.get("cwd", "")

# 在 ~/.ctx/sessions/ 里找属于当前项目的、最新的一份导出
out_dir = os.path.expanduser("~/.ctx/sessions")
candidates = []
for path in glob.glob(os.path.join(out_dir, "*.json")):
    with open(path) as f:
        data = json.load(f)
    if data.get("project_dir") == cwd:
        candidates.append((data.get("ended_at", ""), data))

if not candidates:
    sys.exit(0)   # 这个项目没有历史，什么都不注入，正常退出

# 按结束时间排序，取最新的
candidates.sort(key=lambda x: x[0])
latest = candidates[-1][1]

# 把它拼成一段给模型看的摘要
lines = [f"[以下是本项目上一次会话的记录，结束于 {latest['ended_at']}]"]
for turn in latest["turns"]:
    if "text" in turn:
        role = "用户" if turn["role"] == "user" else "助手"
        lines.append(f"{role}: {turn['text']}")
    elif "tool_call" in turn:
        name = turn["tool_call"]["name"]
        lines.append(f"助手调用了工具 {name}")
if latest.get("files_touched"):
    lines.append("涉及的文件: " + ", ".join(latest["files_touched"]))

summary = "\n".join(lines)

# SessionStart 的注入格式：stdout 输出这个结构的 JSON
print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "SessionStart",
        "additionalContext": summary
    }
}))