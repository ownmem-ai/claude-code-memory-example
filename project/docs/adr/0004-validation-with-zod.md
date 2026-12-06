# ADR-0004: Validate input with zod schemas

Status: accepted

## Context

We discussed this over two planning sessions and in the #backend channel. The notes below summarise the thread;
the full discussion is linked from the original issue. Several people raised concerns about migration cost, test
coverage and how the change interacts with the reporting exports, which are consumed by two external accountants
who import our CSV files into their own tools. We also looked at how comparable open-source invoicing projects
handle the same question, and at the incidents we had in the first quarter, two of which traced back to this area.
Hand-written validation diverged between create and update paths.

## Decision

Every handler that accepts external input validates it with a zod schema that lives in `src/schemas/<entity>.ts`.
Use `safeParse` and map failures to an `invalid-<entity>` error. Email fields use `z.string().email()`.

## Alternatives considered

### Manual checks

Rejected: inconsistent.

### JSON Schema + ajv

Rejected: we already use zod in the client.

## Consequences

Schemas are the single source of truth for input shapes.
