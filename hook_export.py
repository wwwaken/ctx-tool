import json
import sys
import os

hook_input = json.load(sys.stdin)
transcript_path = hook_input["transcript_path"]
session_id = hook_input.get("session_id")

turns = []
files = set()
cwd = None
model = None
first_time = None
last_time = None

for line in open(transcript_path):
    e = json.loads(line)
    t = e.get("type")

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
        if isinstance(content, str):
            turns.append({"role": "user", "text": content})
        else:
            for block in content:
                if isinstance(block, dict) and block.get("type") == "tool_result":
                    result_text = str(block.get("content", ""))
                    if len(result_text) > 300:
                        result_text = result_text[:300] + "...[截断]"
                    turns.append({"role": "tool_result", "text": result_text})

    elif t == "assistant":
        if e["message"].get("model"):
            model = e["message"]["model"]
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
                if "file_path" in block.get("input", {}):
                    files.add(block["input"]["file_path"])

result = {
    "schema_version": "0.1",
    "agent": "claude-code",
    "session_id": session_id,
    "project_dir": cwd,
    "model": model,
    "started_at": first_time,
    "ended_at": last_time,
    "turns": turns,
    "files_touched": sorted(files),
}

out_dir = os.path.expanduser("~/.ctx/sessions")
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, f"{session_id}.json")

with open(out_path, "w") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
