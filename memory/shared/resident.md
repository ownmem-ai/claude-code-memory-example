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
