# ADR-0001: Record architecture decisions

Status: accepted

## Context

We discussed this over two planning sessions and in the #backend channel. The notes below summarise the thread;
the full discussion is linked from the original issue. Several people raised concerns about migration cost, test
coverage and how the change interacts with the reporting exports, which are consumed by two external accountants
who import our CSV files into their own tools. We also looked at how comparable open-source invoicing projects
handle the same question, and at the incidents we had in the first quarter, two of which traced back to this area.
We keep losing the reasons behind decisions when people rotate off the project.

## Decision

We write an ADR for every decision that changes how code is structured, which dependencies we use, or how data is stored.

## Alternatives considered

### Wiki pages

Rejected: they drift and nobody reviews them.

### Nothing

Rejected: we already re-litigated the same questions three times.

## Consequences

New dependencies and storage changes need an ADR before the PR is merged.
