"""Dòng thời gian mọi lần gửi của một hoặc nhiều job, dùng để soi nhịp gọi và 429: python harness/tools/calls.py <job> [...]"""
import collections, json, pathlib, sys
rows = []
for j in sys.argv[1:]:
    for f in pathlib.Path(j).glob("*/agent/usage.jsonl"):
        rows += [dict(json.loads(l), task=f.parts[-3][:26]) for l in f.read_text(encoding="utf-8").splitlines()]
rows.sort(key=lambda r: r["ts"])
per = collections.Counter()
for r in rows:
    per[r["ts"][11:16]] += 1
    print(r["ts"][11:19], f"{per[r['ts'][11:16]]:2d}", r["task"].ljust(26), r["role"], r["model"].split("/")[-1], r["status"], r["sec"], r.get("prompt"), r.get("completion"), (r.get("error") or "")[:230])
