"""Tóm tắt một hoặc nhiều thư mục job: điểm (nếu có bộ chấm), số lời gọi, token, thời gian, lý do dừng.

python harness/tools/summary.py runs/kit/jobs/<job> [...]      python harness/tools/summary.py --budget runs/kit/jobs
"""
import json, sys, pathlib


def load(p):
    try:
        return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def usage(trial):
    f = trial / "agent" / "usage.jsonl"
    rows = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines()] if f.exists() else []
    ok = [r for r in rows if r.get("status") == 200]
    return {"calls": len(ok), "in": sum(r["prompt"] or 0 for r in ok), "out": sum(r["completion"] or 0 for r in ok), "r429": sum(r.get("status") == 429 for r in rows),
            "err": sum(r.get("status") not in (200, 429) for r in rows), "unver": sum(r.get("unverified_tokens") or 0 for r in rows)}


def trials(job):
    return sorted(p for p in pathlib.Path(job).iterdir() if p.is_dir() and (p / "agent").exists())


def main(args):
    if args[:1] == ["--budget"]:
        tot = {"confirmed": 0, "unverified": 0, "calls": 0, "r429": 0}
        for j in pathlib.Path(args[1]).iterdir():
            if j.is_dir():
                for t in trials(j):
                    u = usage(t)
                    tot["confirmed"] += u["in"] + u["out"]; tot["unverified"] += u["unver"]; tot["calls"] += u["calls"]; tot["r429"] += u["r429"]
        print(tot)
        return
    for job in args:
        n = s = tk = calls = 0
        print(f"== {job}")
        for t in trials(job):
            r, u = load(t / "result.json"), usage(t)
            rw = load(t / "verifier" / "reward.json").get("reward")
            m = (r.get("agent_result") or {}).get("metadata") or {}
            ex = (r.get("exception_info") or {}).get("exception_type") or ""
            n += 1; s += rw or 0; tk += u["in"] + u["out"]; calls += u["calls"]
            print(f"{t.name.rsplit('__')[0]:38s} reward={rw} calls={u['calls']:3d} in={u['in']:7d} out={u['out']:6d} sec={m.get('seconds')} steps={m.get('steps')} rev={m.get('reviewed')} 429={u['r429']} err={u['err']} {ex}")
        if n:
            print(f"-- {n} luot, tong diem {s:.2f}, {tk / n / 1000:.0f}K token/luot, {calls / n:.1f} loi goi/luot, tong {tk / 1e6:.2f}M")


main(sys.argv[1:])
