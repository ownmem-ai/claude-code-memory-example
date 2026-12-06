#!/usr/bin/env python3
"""Build the sample repo ("invoicely") and the ownmem memory mirror used by the benchmark.

The repo hides 8 project facts across ADRs, CONTRIBUTING.md and meeting notes, the way real projects do.
The memory mirror holds the same 8 facts as a short resident.md, which is what an ownmem user would have
after a few sessions (or after Distill). Usage: make_fixture.py <out_dir>
"""
import json, os, sys, textwrap

out = sys.argv[1]
repo = os.path.join(out, "repo")
mirror = os.path.join(out, "mirror")


def w(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(textwrap.dedent(text).lstrip())


def adr(num, title, context, decision, alternatives, consequences):
    body = [f"# ADR-{num:04d}: {title}", "", "Status: accepted", "", "## Context", ""]
    body += context + ["", "## Decision", ""] + decision + ["", "## Alternatives considered", ""]
    for name, why in alternatives:
        body += [f"### {name}", "", why, ""]
    body += ["## Consequences", ""] + consequences + [""]
    return "\n".join(body)


# ---------- repo ----------
w(repo, "package.json", json.dumps({
    "name": "invoicely", "version": "0.4.0", "private": True, "type": "module",
    "scripts": {"t": "node --test --experimental-strip-types 'src/**/*.test.ts'", "lint": "eslint src", "dev": "node --experimental-strip-types src/server.ts"},
    "dependencies": {"zod": "^3.23.8", "ulid": "^2.3.0"},
    "devDependencies": {"eslint": "^9.0.0"},
}, indent=2) + "\n")

w(repo, "README.md", """
# invoicely

Small invoicing service for freelancers. HTTP handlers live in `src/routes/`, shared helpers in `src/lib/`.
See `docs/` for architecture decisions and `CONTRIBUTING.md` before opening a PR.
""")

w(repo, "src/lib/result.ts", """
import type { AppError } from "../errors.ts";

export type Result<T> = { ok: true; value: T } | { ok: false; error: AppError };
export const ok = <T>(value: T): Result<T> => ({ ok: true, value });
export const err = <T = never>(error: AppError): Result<T> => ({ ok: false, error });
""")

w(repo, "src/errors.ts", """
export type AppError = { code: string; message: string; status: number };
export const appError = (code: string, message: string, status = 400): AppError => ({ code, message, status });
""")

w(repo, "src/lib/money.ts", """
/** Money is stored as integer cents. */
export type Cents = number & { readonly __brand: "cents" };
export const cents = (n: number): Cents => {
  if (!Number.isInteger(n)) throw new Error("cents must be an integer");
  return n as Cents;
};
export const addCents = (a: Cents, b: Cents): Cents => (a + b) as Cents;
export const formatCents = (c: Cents, currency = "USD") =>
  new Intl.NumberFormat("en-US", { style: "currency", currency }).format(c / 100);
""")

w(repo, "src/lib/ids.ts", """
import { ulid } from "ulid";
export type IdPrefix = "inv" | "cus" | "itm";
export const newId = (prefix: IdPrefix) => `${prefix}_${ulid().toLowerCase()}`;
""")

w(repo, "src/lib/dates.ts", """
export const nowIso = () => new Date().toISOString();
export const formatDate = (iso: string, locale = "en-US") =>
  new Intl.DateTimeFormat(locale, { dateStyle: "medium", timeZone: "UTC" }).format(new Date(iso));
""")

w(repo, "src/db/index.ts", """
import type { Cents } from "../lib/money.ts";

export type Customer = { id: string; name: string; email: string; createdAt: string; deletedAt: string | null };
export type Invoice = { id: string; customerId: string; totalCents: Cents; issuedAt: string; paidAt: string | null };

const customers = new Map<string, Customer>();
const invoices = new Map<string, Invoice>();

export const db = {
  customers: {
    get: (id: string) => customers.get(id) ?? null,
    put: (c: Customer) => void customers.set(c.id, c),
    all: () => [...customers.values()],
  },
  invoices: {
    get: (id: string) => invoices.get(id) ?? null,
    put: (i: Invoice) => void invoices.set(i.id, i),
    all: () => [...invoices.values()],
  },
};
""")

w(repo, "src/schemas/invoice.ts", """
import { z } from "zod";
export const createInvoiceSchema = z.object({
  customerId: z.string().startsWith("cus_"),
  totalCents: z.number().int().nonnegative(),
});
""")

w(repo, "src/routes/invoices.ts", """
import { db } from "../db/index.ts";
import { createInvoiceSchema } from "../schemas/invoice.ts";
import { ok, err, type Result } from "../lib/result.ts";
import { appError } from "../errors.ts";
import { newId } from "../lib/ids.ts";
import { cents } from "../lib/money.ts";
import { nowIso } from "../lib/dates.ts";
import type { Invoice } from "../db/index.ts";

export function createInvoice(input: unknown): Result<Invoice> {
  const parsed = createInvoiceSchema.safeParse(input);
  if (!parsed.success) return err(appError("invalid-invoice", parsed.error.message));
  const inv: Invoice = { id: newId("inv"), customerId: parsed.data.customerId, totalCents: cents(parsed.data.totalCents), issuedAt: nowIso(), paidAt: null };
  db.invoices.put(inv);
  return ok(inv);
}
""")

w(repo, "src/routes/customers.ts", """
import { db } from "../db/index.ts";
import { ok, type Result } from "../lib/result.ts";
import type { Customer } from "../db/index.ts";

export function listCustomers(): Result<Customer[]> {
  return ok(db.customers.all().filter((c) => c.deletedAt === null));
}
""")

w(repo, "src/lib/money.test.ts", """
import { test } from "node:test";
import assert from "node:assert/strict";
import { cents, addCents } from "./money.ts";

test("addCents adds integers", () => {
  assert.equal(addCents(cents(150), cents(250)), 400);
});
""")


# ---------- docs: the 8 facts, scattered and wrapped in normal prose ----------
GENERIC = [
    "We discussed this over two planning sessions and in the #backend channel. The notes below summarise the thread;",
    "the full discussion is linked from the original issue. Several people raised concerns about migration cost, test",
    "coverage and how the change interacts with the reporting exports, which are consumed by two external accountants",
    "who import our CSV files into their own tools. We also looked at how comparable open-source invoicing projects",
    "handle the same question, and at the incidents we had in the first quarter, two of which traced back to this area.",
]

docs = {
    "docs/adr/0001-record-architecture-decisions.md": adr(1, "Record architecture decisions",
        GENERIC + ["We keep losing the reasons behind decisions when people rotate off the project."],
        ["We write an ADR for every decision that changes how code is structured, which dependencies we use, or how data is stored."],
        [("Wiki pages", "Rejected: they drift and nobody reviews them."), ("Nothing", "Rejected: we already re-litigated the same questions three times.")],
        ["New dependencies and storage changes need an ADR before the PR is merged."]),
    "docs/adr/0002-money-as-integer-cents.md": adr(2, "Store money as integer cents",
        GENERIC + ["In March an invoice total was off by one cent after a 7.5% discount because of floating point rounding."],
        ["All monetary values are integer cents, typed as `Cents` from `src/lib/money.ts`. Never use floats for money.",
         "Percent calculations round half-up to the nearest cent with `Math.round`, and the result goes back through `cents()`."],
        [("Decimal library", "Rejected: adds a dependency and the team did not want to learn its API."), ("Store as string", "Rejected: awkward arithmetic.")],
        ["Any function that does money arithmetic takes and returns `Cents`.", "Formatting for display uses `formatCents`."]),
    "docs/adr/0003-errors-as-results.md": adr(3, "Return results instead of throwing in handlers",
        GENERIC + ["Thrown errors in handlers produced inconsistent HTTP responses and leaked stack traces twice."],
        ["Route handlers never throw. They return `Result<T>` using `ok()` / `err()` from `src/lib/result.ts`.",
         "Errors are built with `appError(code, message, status)`. Error codes are kebab-case and start with the entity: `invoice-not-found`, `customer-not-found`, `invalid-customer`.",
         "Not-found errors use status 404."],
        [("Exceptions with middleware", "Rejected: control flow becomes invisible in the handler."), ("Error classes", "Rejected: serialisation was messy.")],
        ["Helpers under `src/lib/` may throw on programmer errors (like `cents()` on a float); handlers must not."]),
    "docs/adr/0004-validation-with-zod.md": adr(4, "Validate input with zod schemas",
        GENERIC + ["Hand-written validation diverged between create and update paths."],
        ["Every handler that accepts external input validates it with a zod schema that lives in `src/schemas/<entity>.ts`.",
         "Use `safeParse` and map failures to an `invalid-<entity>` error. Email fields use `z.string().email()`."],
        [("Manual checks", "Rejected: inconsistent."), ("JSON Schema + ajv", "Rejected: we already use zod in the client.")],
        ["Schemas are the single source of truth for input shapes."]),
    "docs/adr/0005-prefixed-ids.md": adr(5, "Prefixed ULID identifiers",
        GENERIC + ["Support kept confusing customer ids with invoice ids in tickets."],
        ["IDs are lowercase ULIDs with an entity prefix, created only through `newId(prefix)` in `src/lib/ids.ts`: `inv_`, `cus_`, `itm_`.",
         "Never generate ids with `crypto.randomUUID()` or `Date.now()`."],
        [("UUIDv4", "Rejected: not sortable, no prefix."), ("Auto-increment", "Rejected: leaks volume.")],
        ["Schemas check prefixes with `startsWith`."]),
    "docs/adr/0006-runtime-and-tooling.md": adr(6, "Runtime and tooling",
        GENERIC + ["We wanted to drop the build step for the server."],
        ["We run TypeScript directly on Node 24 with `--experimental-strip-types`. Imports use explicit `.ts` extensions."],
        [("tsc build", "Rejected: slower feedback."), ("Bun", "Rejected: deployment target is Node.")],
        ["Type-only imports must use `import type`."]),
    "CONTRIBUTING.md": "\n".join([
        "# Contributing to invoicely", "",
        "Thanks for helping. Please read this whole page before your first PR; most review comments we leave are covered here.", "",
        "## Workflow", "", "Branch from `main`, keep PRs small, and link the issue. Squash merges only. Write the PR description for someone who has not read the issue.", "",
        "## Code style", "", "We follow the eslint config in the repo. Prefer small pure functions. Keep handlers thin: validation, one db call, return a result.",
        "Name files in kebab-case. Exported functions use camelCase verbs (`createInvoice`, `listCustomers`).", "",
        *GENERIC, "",
        "## Dependencies", "",
        "Do not add a new runtime dependency without an ADR (see ADR-0001). `lodash` and `moment` are banned: use the platform (`structuredClone`, `Intl`, `Array` methods) instead.", "",
        "## Tests", "",
        "We use the built-in `node:test` runner with `node:assert/strict`. Put tests next to the code as `<name>.test.ts` (for example `src/lib/money.test.ts`).",
        "Run the whole suite with `npm run t`. There is no jest or vitest in this repo; do not add one.", "",
        "## Reviews", "", "At least one approval. Reviewers check the ADRs first, then tests, then naming.", "",
        *GENERIC, ""]),
    "docs/meetings/2026-10-14-planning.md": "\n".join([
        "# Planning, 2026-10-14", "", "Attendees: Ana, Bo, Chen, Dee", "",
        "## Agenda", "", "1. Q4 roadmap", "2. Accountant export feedback", "3. Customer deletion requests", "4. Date display bugs", "",
        "## Notes", "", *GENERIC,
        "Roadmap: recurring invoices move to Q1. Export: accountants want one row per line item; Bo owns it.", "",
        "Customer deletion: we must keep invoices for 7 years, so **customers are never hard-deleted**. Deleting a customer sets `deletedAt` to the current UTC ISO time (`nowIso()`), and lists filter out customers whose `deletedAt` is not null. Deleting an already-deleted customer returns `customer-not-found`.", "",
        "Dates: we had two bugs where dates shifted by a day for users in Asia. Decision: store every timestamp as a UTC ISO string from `nowIso()`, and only format for display with `formatDate()` from `src/lib/dates.ts`. No date libraries.", "",
        "## Action items", "", "- Bo: export format", "- Chen: soft delete", "- Dee: audit date formatting", ""]),
    "docs/meetings/2026-11-04-retro.md": "\n".join([
        "# Retro, 2026-11-04", "", *GENERIC, *GENERIC,
        "Went well: soft delete shipped. Went badly: a PR added lodash for one deep clone and had to be reverted.", ""]),
}
for rel, text in docs.items():
    w(repo, rel, text)

# ---------- ownmem memory mirror (what the user would have after a few sessions) ----------
w(mirror, "memories/shared/resident.md", """
# invoicely — project memory

Conventions the user has explained before (from ADRs, CONTRIBUTING and meetings):
- Money: integer cents only, type `Cents` from `src/lib/money.ts`; percent math rounds with `Math.round` then `cents()`. No floats.
- Handlers never throw: return `Result<T>` via `ok()`/`err()` (`src/lib/result.ts`); errors via `appError(code, message, status)`; codes kebab-case `<entity>-not-found` (404), `invalid-<entity>`.
- Input validation: zod schema in `src/schemas/<entity>.ts`, `safeParse`, map failure to `invalid-<entity>`; emails `z.string().email()`.
- IDs: only `newId("inv"|"cus"|"itm")` from `src/lib/ids.ts` (prefixed lowercase ULID). Never randomUUID/Date.now.
- Dates: store UTC ISO via `nowIso()`, display via `formatDate()` (`src/lib/dates.ts`). No date libs.
- Customers are soft-deleted: set `deletedAt = nowIso()`; lists filter `deletedAt !== null`; deleting an already-deleted customer → `customer-not-found`.
- Tests: `node:test` + `node:assert/strict`, file next to source as `<name>.test.ts`, run `npm run t`. No jest/vitest.
- No new runtime deps without an ADR; lodash and moment are banned (use `structuredClone`, `Intl`).
- Runtime: Node 24 `--experimental-strip-types`, imports with explicit `.ts`, `import type` for types.
""")
w(mirror, "memories/shared/projects/invoicely-decisions.md", """
---
description: Why the invoicely conventions exist (links to ADR numbers)
---
ADR-0002 cents after the March rounding bug; ADR-0003 results after leaked stack traces; meeting 2026-10-14 soft delete (7-year retention).
""")
print("fixture written to", out)
