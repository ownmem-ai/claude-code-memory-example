# Contributing to invoicely

Thanks for helping. Please read this whole page before your first PR; most review comments we leave are covered here.

## Workflow

Branch from `main`, keep PRs small, and link the issue. Squash merges only. Write the PR description for someone who has not read the issue.

## Code style

We follow the eslint config in the repo. Prefer small pure functions. Keep handlers thin: validation, one db call, return a result.
Name files in kebab-case. Exported functions use camelCase verbs (`createInvoice`, `listCustomers`).

We discussed this over two planning sessions and in the #backend channel. The notes below summarise the thread;
the full discussion is linked from the original issue. Several people raised concerns about migration cost, test
coverage and how the change interacts with the reporting exports, which are consumed by two external accountants
who import our CSV files into their own tools. We also looked at how comparable open-source invoicing projects
handle the same question, and at the incidents we had in the first quarter, two of which traced back to this area.

## Dependencies

Do not add a new runtime dependency without an ADR (see ADR-0001). `lodash` and `moment` are banned: use the platform (`structuredClone`, `Intl`, `Array` methods) instead.

## Tests

We use the built-in `node:test` runner with `node:assert/strict`. Put tests next to the code as `<name>.test.ts` (for example `src/lib/money.test.ts`).
Run the whole suite with `npm run t`. There is no jest or vitest in this repo; do not add one.

## Reviews

At least one approval. Reviewers check the ADRs first, then tests, then naming.

We discussed this over two planning sessions and in the #backend channel. The notes below summarise the thread;
the full discussion is linked from the original issue. Several people raised concerns about migration cost, test
coverage and how the change interacts with the reporting exports, which are consumed by two external accountants
who import our CSV files into their own tools. We also looked at how comparable open-source invoicing projects
handle the same question, and at the incidents we had in the first quarter, two of which traced back to this area.
