# ADR-0005: Prefixed ULID identifiers

Status: accepted

## Context

We discussed this over two planning sessions and in the #backend channel. The notes below summarise the thread;
the full discussion is linked from the original issue. Several people raised concerns about migration cost, test
coverage and how the change interacts with the reporting exports, which are consumed by two external accountants
who import our CSV files into their own tools. We also looked at how comparable open-source invoicing projects
handle the same question, and at the incidents we had in the first quarter, two of which traced back to this area.
Support kept confusing customer ids with invoice ids in tickets.

## Decision

IDs are lowercase ULIDs with an entity prefix, created only through `newId(prefix)` in `src/lib/ids.ts`: `inv_`, `cus_`, `itm_`.
Never generate ids with `crypto.randomUUID()` or `Date.now()`.

## Alternatives considered

### UUIDv4

Rejected: not sortable, no prefix.

### Auto-increment

Rejected: leaks volume.

## Consequences

Schemas check prefixes with `startsWith`.
