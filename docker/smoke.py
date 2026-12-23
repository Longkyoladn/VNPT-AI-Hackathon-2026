"""Chạy thử trọn vòng trong image với gateway giả, không cần khóa: python smoke.py <thư mục kit> [đường dẫn đề trong kit]

Model giả ghi một tệp rồi gọi finish. Mục đích là thử nối giữa track2, Harbor, Docker của máy và harness, không phải thử năng lực làm bài.
"""
import glob
import json
import os
import subprocess
import sys

sys.path[:0] = ["/opt/harness"]
from tests.gateway import Gateway, error, reply  # noqa: E402

kit, task = os.path.abspath(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "tasks/examples"
turn = iter([error(429), reply("", [("bash", {"command": "mkdir -p /app/output && echo smoke > /app/output/smoke.txt && python3 -c 'import web' && ls /app"})]), reply("", [("finish", {"summary": "xong"})])])


def answer(body):
    return reply("OK") if "independent examiner" in str(body["messages"][0]["content"]) else next(turn, reply("", [("finish", {"summary": "xong"})]))


gw = Gateway([answer])
env = os.path.join(kit, ".env.smoke")
with open(env, "w", encoding="utf-8") as f:
    f.write(f"VNPTAI_API_KEY=khoa-gia\nVNPTAI_BASE_URL={gw.url}\nVNPTAI_MODELS=mock/v-pro\n")
rc = subprocess.run(["bengbeng", "track2", "run", "-p", task, "--agent-import-path", "bengbeng.agent:HarnessAgent", "--job-name", "smoke", "-n", "1", "--env-file", env], cwd=kit).returncode
os.remove(env)
seen = glob.glob(os.path.join(kit, "jobs/smoke/*/result.json"))
ok = bool(seen)
for f in seen:
    d = json.load(open(f, encoding="utf-8"))
    m = (d.get("agent_result") or {}).get("metadata") or {}
    print(os.path.basename(os.path.dirname(f)), m.get("outcome"), "| lời gọi", m.get("calls"), "| 429", m.get("rejected_429"), "| ngoại lệ", (d.get("exception_info") or {}).get("exception_type"))
    ok &= m.get("outcome") == "finished" and not d.get("exception_info")
print("SMOKE", "ĐẠT" if ok and rc == 0 else f"HỎNG (rc={rc})")
sys.exit(not ok)
