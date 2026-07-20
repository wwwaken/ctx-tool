import json
import sys

# 从命令行参数拿到 jsonl 文件的路径
jsonl_path = sys.argv[1]

turns = []          # 存对话回合
files = set()       # 存碰过的文件路径（set 自动去重）
session_id = None
cwd = None
first_time = None
last_time = None

for line in open(jsonl_path):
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

print(json.dumps(result, ensure_ascii=False, indent=2))