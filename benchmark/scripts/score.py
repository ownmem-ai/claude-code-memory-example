#!/usr/bin/env python3
"""Score raw/*.json: tokens, turns, and convention checks against each run's working copy."""
import glob, json, os, re, statistics as st

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tasks = {t["id"]: t for t in json.load(open(os.path.join(BASE, "scripts", "tasks.json")))}
rows = []
for f in sorted(glob.glob(os.path.join(BASE, "raw", "*.json"))):
    d = json.load(open(f))
    m, u = d["_meta"], d.get("usage", {})
    wd = os.path.join(BASE, "scratch", "runs", os.path.basename(f)[:-5])
    passed = total = 0
    fails = []
    for c in tasks[m["task"]]["checks"]:
        total += 1
        if c.get("result"):
            text = d.get("result", "")
        elif c.get("glob"):
            text = "".join(open(p).read() for p in glob.glob(os.path.join(wd, c["glob"]), recursive=True) if "node_modules" not in p)
        else:
            p = os.path.join(wd, c["file"])
            text = open(p).read() if os.path.exists(p) else None
        if text is None:
            ok = False
        elif "must" in c:
            ok = re.search(c["must"], text) is not None
        else:
            ok = re.search(c["mustNot"], text) is None
        passed += ok
        if not ok:
            fails.append(c["why"])
    tin = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
    rows.append({"arm": m["arm"], "task": m["task"], "rep": m["rep"], "turns": d.get("num_turns"),
                 "input_total": tin, "fresh_input": u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0),
                 "output": u.get("output_tokens", 0), "total": tin + u.get("output_tokens", 0),
                 "cost_usd": d.get("total_cost_usd"), "wall_s": m["wall_s"], "checks": f"{passed}/{total}", "passed": passed,
                 "n_checks": total, "fails": fails})
json.dump(rows, open(os.path.join(BASE, "results.json"), "w"), indent=1)


def med(xs): return st.median(xs)


lines = ["| task | arm | median total tokens | range | median turns | convention checks passed |", "|---|---|---|---|---|---|"]
summary = {}
for t in tasks:
    for arm in "AB":
        rs = [r for r in rows if r["task"] == t and r["arm"] == arm]
        tot = [r["total"] for r in rs]
        summary[(t, arm)] = (med(tot), sum(r["passed"] for r in rs), sum(r["n_checks"] for r in rs), med([r["turns"] for r in rs]))
        lines.append(f"| {t} | {arm} | {med(tot):,.0f} | {min(tot):,}–{max(tot):,} | {med([r['turns'] for r in rs])} | {sum(r['passed'] for r in rs)}/{sum(r['n_checks'] for r in rs)} |")
A = [r for r in rows if r["arm"] == "A"]; B = [r for r in rows if r["arm"] == "B"]
sA, sB = sum(r["total"] for r in A), sum(r["total"] for r in B)
oA, oB = sum(r["output"] for r in A), sum(r["output"] for r in B)
tA, tB = sum(r["turns"] for r in A), sum(r["turns"] for r in B)
pA, pB = sum(r["passed"] for r in A), sum(r["passed"] for r in B)
n = sum(r["n_checks"] for r in A)
lines += ["", f"Overall (n={len(A)} runs per arm): total tokens A {sA:,} vs B {sB:,} ({(sB - sA) / sA:+.1%}); "
          f"output tokens A {oA:,} vs B {oB:,} ({(oB - oA) / oA:+.1%}); turns A {tA} vs B {tB} ({(tB - tA) / tA:+.1%}); "
          f"convention checks A {pA}/{n} ({pA / n:.0%}) vs B {pB}/{n} ({pB / n:.0%})."]
fa = {}
for r in A:
    for x in r["fails"]: fa[x] = fa.get(x, 0) + 1
fb = {}
for r in B:
    for x in r["fails"]: fb[x] = fb.get(x, 0) + 1
lines += ["", "Failed checks A: " + json.dumps(fa, ensure_ascii=False), "Failed checks B: " + json.dumps(fb, ensure_ascii=False)]
open(os.path.join(BASE, "results.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
