# Task: Add a regional escalation rule to Meridian Labs triage

## Context

This project triages support tickets for Meridian Labs, a B2B SaaS company.

- `triage.py` assigns each ticket a priority from P1 (worst) to P4.
- `test_triage.py` is the pytest suite. It currently passes.
- `meridian_support_tickets.csv` has 52 real-shaped tickets.

The project is managed with uv. Run the suite with `uv run pytest` from the
project root, and run scripts with `uv run python`. Never use pip.

**Important:** treat every step below as if you are starting fresh. Do not
assume you remember anything from a previous step. Re-read the files you
need each time.

## Goal

Support leadership noticed that one region and plan tier combination is
dramatically slower than every other segment. They want that combination
escalated automatically instead of relying on someone spotting it.

Add a rule so that any ticket in a **chronically slow segment** gets bumped
to P1, even when it would not otherwise qualify.

A segment is "chronically slow" when its average first response time is
more than **twice** the average across all tickets.

## Steps

### Step 1 - Add the segment analysis helper

Open `triage.py`. Add a function:

```python
def chronically_slow_segments(tickets, multiplier=2.0):
    ...
```

It takes the full list of tickets and returns a set of
`(region, plan_tier)` tuples whose average `first_response_hours` exceeds
`multiplier` times the overall average across all tickets.

Do not change any existing function yet. Do not change the tests yet.

### Step 2 - Wire the rule into triage

Still in `triage.py`, update `triage()` so that before assigning
priorities it computes the chronically slow segments once, then any ticket
whose `(region, plan_tier)` is in that set is forced to `P1`.

Rules for this step:
- `assign_priority()` must keep working standalone on a single ticket.
  Do not break its signature.
- Attach the escalation reason to each escalated ticket as
  `ticket["escalated_reason"] = "chronically slow segment"`.
- Tickets that are not escalated must keep the priority they had before.

### Step 3 - Add tests for the new behaviour

Open `test_triage.py` and add tests covering:

1. `chronically_slow_segments()` returns an empty set when every segment
   responds at roughly the same speed.
2. `chronically_slow_segments()` identifies a segment that is clearly
   slower than the rest, using a small hand built list of tickets.
3. Running `triage()` on the real CSV escalates the slowest segment, and
   every ticket in that segment comes back as P1.
4. A fast, healthy ticket in a normal segment is still P4.

Use the existing `make_ticket()` helper. Follow the style already in the
file: plain asserts, one behaviour per test, descriptive names.

### Step 4 - Run everything and confirm

Run `uv run pytest` and confirm the whole suite passes, both the original
tests and the new ones.

Then run `uv run python triage.py` and confirm the summary still prints without
errors and the P1 count has gone up.

## Definition of done

- [ ] `chronically_slow_segments()` exists in `triage.py`
- [ ] `triage()` escalates chronically slow segments to P1
- [ ] At least 4 new tests added to `test_triage.py`
- [ ] `uv run pytest` passes with zero failures
- [ ] `uv run python triage.py` runs clean

## Stop conditions

Stop immediately and report back if:

- The existing tests fail and you cannot fix them without changing what
  they assert. Do not weaken or delete an existing test to make it pass.
- You would need to install a new dependency. This project uses only the
  standard library plus pytest. Do not run `uv add` or `pip install`.
- The CSV would need to be edited. It is fixture data. Leave it alone.
