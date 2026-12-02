---
name: ticket-triage
description: >
  How Meridian Labs triages inbound support tickets. Load this when
  working with meridian_support_tickets.csv, assigning ticket priorities,
  investigating SLA breaches, or reporting on support performance.
---

# Meridian Labs ticket triage

## Priority definitions

| Priority | Means | Response expectation |
|---|---|---|
| P1 | Enterprise customer with a breached SLA, or any ticket in a chronically slow segment | Same business day |
| P2 | Any other SLA breach, or a ticket reopened more than once | Within 2 business days |
| P3 | Unresolved ticket with a satisfaction score of 2 or lower | Within a week |
| P4 | Everything else | Normal queue |

## Response time targets

| Plan tier | Target first response |
|---|---|
| Enterprise | 4 hours |
| Pro | 12 hours |
| Free | 24 hours |

Anything without a recognised plan tier falls back to the 24 hour target.

## House rules

- Never edit `meridian_support_tickets.csv`. It is fixture data.
- Never weaken or delete an existing test to make a change pass. If a test
  blocks you, say so and stop.
- This project uses the standard library plus pytest, managed with uv. Do not
  add dependencies, and never run `pip install` or `uv add`.
- Always run `uv run pytest` before reporting a change as done. Run Python
  with `uv run python`, never a bare `python`.
- When reporting on segments, always group by both region and plan tier.
  Region alone hides the pattern.

## Useful framing when reporting

Lead with the segment that is worst, state how much worse it is as a
multiple of the average, then list the specific ticket IDs. Support leads
want the multiple, not the raw hours.
