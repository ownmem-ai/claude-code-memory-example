# ADR-0006: Runtime and tooling

Status: accepted

## Context

We discussed this over two planning sessions and in the #backend channel. The notes below summarise the thread;
the full discussion is linked from the original issue. Several people raised concerns about migration cost, test
coverage and how the change interacts with the reporting exports, which are consumed by two external accountants
who import our CSV files into their own tools. We also looked at how comparable open-source invoicing projects
handle the same question, and at the incidents we had in the first quarter, two of which traced back to this area.
We wanted to drop the build step for the server.

## Decision

We run TypeScript directly on Node 24 with `--experimental-strip-types`. Imports use explicit `.ts` extensions.

## Alternatives considered

### tsc build

Rejected: slower feedback.

### Bun

Rejected: deployment target is Node.

## Consequences

Type-only imports must use `import type`.
