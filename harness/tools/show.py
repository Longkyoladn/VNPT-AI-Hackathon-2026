"""In gọn một trajectory để gỡ lỗi: python harness/tools/show.py <thu muc luot> [tu buoc] [so ky tu moi phan]"""
import json, sys, pathlib
t = pathlib.Path(sys.argv[1]); a = int(sys.argv[2]) if len(sys.argv) > 2 else 1; cap = int(sys.argv[3]) if len(sys.argv) > 3 else 900
d = json.loads((t / "agent" / "trajectory.json").read_text(encoding="utf-8"))
def c(s): s = str(s); return s if len(s) <= cap else s[:int(cap * .7)] + f" …[{len(s) - cap}]… " + s[-int(cap * .3):]
for s in d["steps"]:
    if s["step_id"] < a or s["source"] == "system": continue
    m = s.get("metrics") or {}
    print(f"\n#### {s['step_id']} {s['source']} {(s.get('extra') or {}).get('role', '')} {m.get('prompt_tokens', '')}/{m.get('completion_tokens', '')} {s['timestamp'][11:19]}")
    if s.get("reasoning_content"): print("~~", c(s["reasoning_content"]))
    if s["message"]: print(c(s["message"]))
    for k in s.get("tool_calls") or []:
        v = k["arguments"]; print(f">> {k['function_name']}:", c(v.get("command") or json.dumps(v, ensure_ascii=False)))
    for o in (s.get("observation") or {}).get("results", []): print("<<", c(o["content"]))
