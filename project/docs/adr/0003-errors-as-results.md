# ADR-0003: Return results instead of throwing in handlers

Status: accepted

## Context

We discussed this over two planning sessions and in the #backend channel. The notes below summarise the thread;
the full discussion is linked from the original issue. Several people raised concerns about migration cost, test
coverage and how the change interacts with the reporting exports, which are consumed by two external accountants
who import our CSV files into their own tools. We also looked at how comparable open-source invoicing projects
handle the same question, and at the incidents we had in the first quarter, two of which traced back to this area.
Thrown errors in handlers produced inconsistent HTTP responses and leaked stack traces twice.

## Decision

Route handlers never throw. They return `Result<T>` using `ok()` / `err()` from `src/lib/result.ts`.
Errors are built with `appError(code, message, status)`. Error codes are kebab-case and start with the entity: `invoice-not-found`, `customer-not-found`, `invalid-customer`.
Not-found errors use status 404.

## Alternatives considered

### Exceptions with middleware

Rejected: control flow becomes invisible in the handler.

### Error classes

Rejected: serialisation was messy.

## Consequences

Helpers under `src/lib/` may throw on programmer errors (like `cents()` on a float); handlers must not.
