import json
import sys
import os

# hook 的输入从 stdin 来
hook_input = json.load(sys.stdin)
transcript_path = hook_input["transcript_path"]
session_id = hook_input["session_id"]

# ===== 这里放 export.py 的解析逻辑 =====
turns = []          # 存对话回合
files = set()       # 存碰过的文件路径（set 自动去重）
session_id = None
cwd = None
first_time = None
last_time = None

for line in open(transcript_path):
    e = json.loads(line)     # 把这一行文本解析成字典
    t = e.get("type")

    # 顺手收集元信息（哪行有就用哪行的）
    if e.get("sessionId"):
        session_id = e["sessionId"]
    if e.get("cwd"):
        cwd = e["cwd"]
    if e.get("timestamp"):
        if first_time is None:
            first_time = e["timestamp"]
        last_time = e["timestamp"]

    if t == "user":
        content = e["message"]["content"]
        # content 是字符串 = 人打的话；是数组 = 工具返回，跳过
        if isinstance(content, str):
            turns.append({"role": "user", "text": content})

    elif t == "assistant":
        for block in e["message"]["content"]:
            if block["type"] == "text":
                turns.append({"role": "assistant", "text": block["text"]})
            elif block["type"] == "tool_use":
                turns.append({
                    "role": "assistant",
                    "tool_call": {
                        "name": block["name"],
                        "input": block["input"],
                    }
                })
                # Write/Edit 工具的 input 里有文件路径，收集起来
                if "file_path" in block.get("input", {}):
                    files.add(block["input"]["file_path"])

result = {
    "schema_version": "0.1",
    "agent": "claude-code",
    "session_id": session_id,
    "project_dir": cwd,
    "started_at": first_time,
    "ended_at": last_time,
    "turns": turns,
    "files_touched": sorted(files),
}

# 把 export.py 里从 turns = [] 到 result = {...} 那一整段复制过来，
# 唯一改动：开头的 jsonl_path = sys.argv[1] 改成 jsonl_path = transcript_path
# =====================================

# 输出目录：~/.ctx/sessions/
out_dir = os.path.expanduser("~/.ctx/sessions")
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, f"{session_id}.json")

with open(out_path, "w") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)