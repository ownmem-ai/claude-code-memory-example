#!/usr/bin/env python3
"""Run the A/B: arm A = fresh Claude Code session, arm B = same session plus the ownmem SessionStart memory block.

Each run gets a fresh copy of fixture/repo. Both arms use identical flags; the only difference is the
--settings hook that prints fixture/sessionstart-hook.json (rendered by the real ownmem CLI context code).
Usage: run.py <reps> <parallel>
"""
import concurrent.futures as cf, json, os, shutil, subprocess, sys, time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(BASE, "fixture")
RUNS = os.path.join(BASE, "scratch", "runs")
RAW = os.path.join(BASE, "raw")
MODEL = "sonnet"
APPEND = ("This is an isolated benchmark repository. Work only inside the current directory and do not read files "
          "outside it. Any startup protocol about agent-memory-nest or other repositories does not apply here. "
          "When you finish, reply with a short summary of what you changed.")

tasks = json.load(open(os.path.join(BASE, "scripts", "tasks.json")))
if os.environ.get("ONLY"):
    tasks = [t for t in tasks if t["id"] in os.environ["ONLY"].split(",")]
reps, par = int(sys.argv[1]), int(sys.argv[2])
# The hook output was rendered by the ownmem CLI's context code; the mirror path is filled in at run time.
os.makedirs(os.path.join(BASE, "scratch"), exist_ok=True)
HOOK = os.path.join(BASE, "scratch", "sessionstart-hook.json")
with open(os.path.join(FIX, "sessionstart-hook.template.json")) as f:
    open(HOOK, "w").write(f.read().replace("__MIRROR__", os.path.join(FIX, "mirror", "memories")))
hook_settings = json.dumps({"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": f"cat '{HOOK}'"}]}]}})


def one(arm, task, rep):
    name = f"{arm}-{task['id']}-r{rep}"
    wd = os.path.join(RUNS, name)
    shutil.rmtree(wd, ignore_errors=True)
    shutil.copytree(os.path.join(FIX, "repo"), wd)
    subprocess.run(["git", "init", "-q"], cwd=wd)
    subprocess.run(["git", "add", "-A"], cwd=wd)
    subprocess.run(["git", "-c", "user.email=b@b", "-c", "user.name=b", "commit", "-qm", "fixture"], cwd=wd)
    cmd = ["claude", "-p", task["prompt"], "--model", MODEL, "--output-format", "json", "--no-session-persistence",
           "--setting-sources", "project", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
           "--permission-mode", "acceptEdits", "--max-turns", "30",
           "--disallowedTools", "Bash", "WebFetch", "WebSearch", "Task", "Agent",
           "--append-system-prompt", APPEND]
    if arm == "B":
        cmd += ["--settings", hook_settings]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=wd, capture_output=True, text=True, timeout=900)
    dt = time.time() - t0
    try:
        out = json.loads(p.stdout)
    except Exception:
        out = {"parse_error": p.stdout[-2000:], "stderr": p.stderr[-2000:]}
    out["_meta"] = {"arm": arm, "task": task["id"], "rep": rep, "wall_s": round(dt, 1), "model": MODEL}
    json.dump(out, open(os.path.join(RAW, name + ".json"), "w"), indent=1)
    return name, out.get("num_turns"), out.get("usage", {}).get("output_tokens")


jobs = [(arm, t, r) for r in range(1, reps + 1) for t in tasks for arm in ("A", "B")]
os.makedirs(RUNS, exist_ok=True)
os.makedirs(RAW, exist_ok=True)
with cf.ThreadPoolExecutor(par) as ex:
    for name, turns, outtok in ex.map(lambda j: one(*j), jobs):
        print(name, "turns", turns, "out", outtok, flush=True)
