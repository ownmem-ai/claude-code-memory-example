# claude-code-memory-example

A small TypeScript project for trying **persistent, encrypted memory in Claude Code and Codex** with
[ownmem](https://ownmem.ai/?ref=gh-example), plus the scripts and raw data of a small A/B test we ran on it.

`project/` is *invoicely*, a fictional invoicing service. Like most real projects, its conventions are scattered:
money as integer cents (ADR-0002), handlers that never throw (ADR-0003), soft-deleted customers (a meeting note),
`npm run t` for tests (CONTRIBUTING). A fresh agent session has to rediscover them every time, or misses them.
ownmem keeps them in one memory that every session, machine and agent starts with.

## Try it in 5 minutes

You need an ownmem account ([sign up](https://ownmem.ai/chat?ref=gh-example), free credits included; agent memory
itself costs no credits), Node.js 20+, and Claude Code or Codex CLI.

```bash
git clone https://github.com/ownmem-ai/claude-code-memory-example
cd claude-code-memory-example

npm install -g @ownmem/cli     # https://github.com/ownmem-ai/cli
ownmem login                    # approve this machine in the browser where ownmem is open
ownmem install claude           # or: ownmem install codex (then trust the hooks in Codex: /hooks)
ownmem status                   # last line should say "All set"
```

Put the project's conventions into your memory and sync:

```bash
mkdir -p ~/ownmem/memories/shared/projects
cp memory/shared/resident.md ~/ownmem/memories/shared/projects/invoicely.md
ownmem sync
```

(`shared/resident.md` is loaded at every session start. To try it the way the benchmark did, merge
`memory/shared/resident.md` into your own `~/ownmem/memories/shared/resident.md`; otherwise keep it as a topic file,
which the agent finds through the index and reads when it needs it.)

Now open the project and give the agent a task without explaining anything:

```bash
cd project
claude "Implement deleteCustomer(id) in src/routes/customers.ts."
```

Check the result against the conventions: soft delete with `deletedAt = nowIso()`, `customer-not-found` for an
already-deleted customer, no hard delete. Then run `ownmem uninstall claude`, start a fresh session, and compare.

No install? Use the remote MCP server instead:

```bash
claude mcp add --transport http --scope user ownmem https://mcp.ownmem.ai/mcp
```

Step-by-step guide for both: [Memory for coding agents (tutorial)](https://ownmem.ai/docs/coding-agent-memory?ref=gh-example).

## What we measured

36 Claude Code sessions on this project (6 tasks × 3 runs × with/without the ownmem memory block, model
claude-sonnet-5-5, Claude Code 2.1.302). Arm B is identical to arm A except for a SessionStart hook that adds the
memory block rendered by the ownmem CLI's own context code.

| | A: no memory | B: ownmem memory | change |
|---|---|---|---|
| Convention checks passed | 52/60 (87%) | 60/60 (100%) | +13 points |
| Agent turns | 128 | 119 | −7.0% |
| Total tokens | 1,375,796 | 1,313,239 | −4.5% |
| Output tokens | 21,217 | 20,068 | −5.4% |
| API-price equivalent | $0.947 | $0.961 | +1.5% |

- Tasks whose rules lived only in ADRs or meeting notes (delete customer, create customer): **13–16% fewer tokens**
  with memory, and all the convention misses in arm A happened there.
- Tasks where the existing code already showed the pattern (add a getter, add a discount helper): **5–6% more
  tokens** with memory, because the memory block itself is input.

**Caveats.** Small sample (3 runs per task and arm), one fictional repo, one model. The memory content was written to
contain exactly the conventions these tasks need, which is the best case for arm B. Claude Code's own system prompt
(about 18k tokens per turn) dominates the totals and dilutes the percentages. Arm A could read the docs in the repo;
projects where the rules aren't written down anywhere weren't tested. Details, per-task numbers and how to rerun:
[benchmark/README.md](benchmark/README.md).

## Layout

| Path | What it is |
|---|---|
| `project/` | The sample project, with a short `CLAUDE.md` |
| `memory/shared/` | The project memory used in the test (`resident.md` + a decisions note) |
| `benchmark/` | Scripts, the exact fixture, raw JSON for all 36 runs, results |

## About ownmem

ownmem keeps one end-to-end encrypted memory for your AI tools: Claude Code and Codex through hooks or the remote
MCP server, Cursor, ChatGPT and Claude Desktop through MCP, and a web app for chat. Files are encrypted on your
device; the server stores ciphertext only. The [CLI](https://github.com/ownmem-ai/cli) is open source; the hosted
service is not. ownmem is independent and not affiliated with Anthropic or OpenAI.

MIT licensed.
