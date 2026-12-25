"""Run the six official examples from the checked-out kit. Never submit or run public tasks."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
from datetime import datetime
from collections import Counter

ROOT = Path(__file__).resolve().parent
KIT = ROOT / "runs" / "kit"
PYTHON = (KIT / ".venv/Scripts/python.exe" if os.name == "nt" else
          Path(os.environ.get("VNPT_LINUX_VENV", KIT / ".venv")) / "bin/python")


def graded_tasks(job):
    if not job.is_dir():
        sys.exit(f"Missing prior job: {job}")
    done = set()
    for path in job.glob("*/result.json"):
        trial = json.loads(path.read_text(encoding="utf-8"))
        rewards = (trial.get("verifier_result") or {}).get("rewards") or {}
        if not trial.get("exception_info") and rewards.get("reward") is not None:
            done.add(trial["task_name"].split("/")[-1])
    return done


def report(job):
    rows = []
    for path in sorted(job.glob("*/result.json")):
        trial = json.loads(path.read_text(encoding="utf-8"))
        context = trial.get("agent_result") or next((s["agent_result"] for s in reversed(
            trial.get("step_results") or []) if s.get("agent_result")), {})
        meta = context.get("metadata") or {}
        info = meta.get("v31") or {}
        usage = [json.loads(line) for log in path.parent.rglob("usage.jsonl")
                 for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
        tokens = Counter()
        for u in usage:
            tokens[u["model"].split("/")[-1]] += (u.get("prompt") or 0) + (u.get("completion") or 0)
        rows.append(dict(task=trial.get("task_name", path.parent.name),
                         reward=json.dumps((trial.get("verifier_result") or {}).get("rewards"), ensure_ascii=False),
                         error=(trial.get("exception_info") or {}).get("exception_type", ""),
                         outcome=meta.get("outcome"), reason=meta.get("stop_reason"), verified=meta.get("verified"),
                         seconds=meta.get("seconds"), attempts=len(usage), calls=meta.get("calls"),
                         tokens=sum(tokens.values()), uncertain=meta.get("unverified_tokens"),
                         pro=tokens["v-pro"], swift=tokens["v-swift"], flash=tokens["v-flash"],
                         http429=meta.get("rejected_429"), cache=info.get("cached_pages"),
                         banned=",".join(info.get("banned", [])), errors=json.dumps(info.get("errors", {}))))
    if not rows:
        print("No trial results found in", job)
        return
    dest = job.parent / (job.name + "-summary.csv")
    with dest.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        print(r["task"], r["reward"], r["outcome"], r["seconds"], "s", r["tokens"], "tokens")
    print("Trials:", len(rows), "  Summary:", dest)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--baseline", action="store_true", help="use current V3 without the V3.1 controller")
    p.add_argument("--check", action="store_true", help="validate local configuration only")
    p.add_argument("--continue-from", type=Path, help="skip graded examples from a stopped job")
    p.add_argument("--report", type=Path, help="summarize an existing job without running tasks")
    args = p.parse_args()
    if args.continue_from:
        args.continue_from = args.continue_from.resolve()
    if args.report:
        report(args.report.resolve())
        return 0
    if not PYTHON.is_file():
        sys.exit(f"Missing kit interpreter: {PYTHON}")
    if Path(sys.executable).absolute() != PYTHON.absolute():
        return subprocess.call([str(PYTHON), str(Path(__file__).resolve()), *sys.argv[1:]])
    os.chdir(KIT)
    os.environ["PYTHONPATH"] = os.pathsep.join([str(ROOT / "harness"), os.environ.get("PYTHONPATH", "")])
    os.environ.update(PYTHONUTF8="1", LITELLM_LOCAL_MODEL_COST_MAP="True")
    sys.path[:0] = [str(ROOT / "harness"), str(KIT)]
    from track2 import cli
    from bengbeng import agent, control, llm

    cls = agent.HarnessAgent if args.baseline else agent.V31Agent
    _, _, models = cli.team_env(KIT / ".env.team")
    for model in (["v-pro"] if args.baseline else control.MODELS):
        llm.pick_model(model, models)
    name = ("v3-" if args.baseline else "v31-") + datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    argv = ["run", "-p", "tasks/examples", "--agent-import-path", "bengbeng.agent:" + cls.__name__,
            "--job-name", name, "-n", "1"]
    tasks = list((KIT / "tasks/examples").glob("*/task.toml"))
    if len(tasks) != 6:
        sys.exit(f"Expected six examples, found {len(tasks)}")
    done = graded_tasks(args.continue_from) if args.continue_from else set()
    done &= {p.parent.name for p in tasks}
    for task in sorted(done):
        argv.extend(["-x", task, "-x", "*/" + task])
    cli.parser().parse_args(argv)
    if len(done) == len(tasks):
        print("All examples already graded.")
        return 0
    print(cls.__name__, f" | {len(tasks)-len(done)} examples | n=1 |", KIT / "jobs" / name, flush=True)
    if args.check:
        print("Local checks passed. Docker and gateway not contacted.")
        return 0
    if subprocess.call(["docker", "info"], stdout=subprocess.DEVNULL):
        sys.exit("Start Docker Desktop (Linux containers) before running examples.")
    status = cli.main(argv)
    report(KIT / "jobs" / name)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
