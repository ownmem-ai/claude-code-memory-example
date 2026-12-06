# Benchmark: Claude Code with and without ownmem memory

Run on 2026-12-06 with Claude Code 2.1.302 and `--model sonnet` (claude-sonnet-5-5).

## Setup

- `fixture/repo/`: the sample project. 8 conventions are spread over 6 ADRs, 2 meeting notes and CONTRIBUTING.md.
  `scripts/make_fixture.py <out_dir>` regenerates it and the memory mirror.
- `fixture/mirror/memories/`: the ownmem memory (a 2.5 KB `shared/resident.md` with the same 8 conventions, plus a
  short decisions note).
- `fixture/sessionstart-hook.template.json`: what ownmem's SessionStart hook prints for that memory, rendered with the
  ownmem CLI's context code. The local mirror path is replaced with `__MIRROR__` and filled in at run time (the
  original run used the author's absolute path, a few tokens longer). Vault sync was skipped; the injected text is
  the same as the real hook's output.
- `scripts/tasks.json`: 6 tasks, prompts written the way a user would type them (no context), and the regex checks
  used to score each one.

## Arms

Both arms: a fresh copy of the repo per run, `claude -p` with `--output-format json --no-session-persistence
--setting-sources project --strict-mcp-config` (no MCP servers), `--permission-mode acceptEdits --max-turns 30`,
Bash/WebFetch/WebSearch/Task disabled, and the same appended system prompt (it tells the agent to stay inside the repo
and ignore the author's own global startup instructions). Arm B adds `--settings` with the SessionStart hook above.
Nothing else differs. Note: `--setting-sources project` still loaded the author's global `~/.claude/CLAUDE.md` in both
arms, as the same fixed overhead.

## Rerun

```bash
cd benchmark
python3 scripts/run.py 3 4      # reps, parallel sessions; writes raw/*.json (uses your Claude Code quota)
python3 scripts/score.py        # writes results.json and prints the table
```

`raw/` and `results.*` here are from our run. Token totals count input + cache writes + cache reads + output from
the `usage` field.

## Results

See [results.md](results.md) for the per-task table. Summary: convention checks 52/60 → 60/60, turns −7.0%, total
tokens −4.5%, output tokens −5.4%; 13–16% fewer tokens on the two tasks whose rules lived only in ADRs/meeting
notes; 5–6% more on tasks where the code already showed the pattern.

## Limits

Small n (3 per task and arm); one fictional repo; one model; memory written to match the tasks (best case for B);
Claude Code's ~18k-token system prompt per turn dilutes percentages; untested: projects with no written conventions.
