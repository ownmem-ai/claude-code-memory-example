# ADR-0002: Store money as integer cents

Status: accepted

## Context

We discussed this over two planning sessions and in the #backend channel. The notes below summarise the thread;
the full discussion is linked from the original issue. Several people raised concerns about migration cost, test
coverage and how the change interacts with the reporting exports, which are consumed by two external accountants
who import our CSV files into their own tools. We also looked at how comparable open-source invoicing projects
handle the same question, and at the incidents we had in the first quarter, two of which traced back to this area.
In March an invoice total was off by one cent after a 7.5% discount because of floating point rounding.

## Decision

All monetary values are integer cents, typed as `Cents` from `src/lib/money.ts`. Never use floats for money.
Percent calculations round half-up to the nearest cent with `Math.round`, and the result goes back through `cents()`.

## Alternatives considered

### Decimal library

Rejected: adds a dependency and the team did not want to learn its API.

### Store as string

Rejected: awkward arithmetic.

## Consequences

Any function that does money arithmetic takes and returns `Cents`.
Formatting for display uses `formatCents`.
