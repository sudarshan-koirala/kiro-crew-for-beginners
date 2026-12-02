# Meridian Labs - Support Ticket Triage

Demo project for the Kiro Crew tutorial on @datasciencebasics.

Meridian Labs is a fictional B2B SaaS company with Free, Pro and Enterprise
customers across North America, Europe, APAC and LATAM. This little project
reads their support tickets and works out what the team should pick up first.

## What is in here

| File | What it is |
|---|---|
| `triage.py` | The triage logic. Assigns P1 to P4 to every ticket. |
| `test_triage.py` | Pytest suite. 15 tests. All passing. |
| `meridian_support_tickets.csv` | 52 support tickets. |
| `TASK.md` | A spec for Kiro Crew's Task Runner to execute. |
| `skills/ticket-triage/SKILL.md` | A Kiro Crew skill for triage work. |
| `pyproject.toml` + `uv.lock` | Project and locked dependencies, for uv. |
| `requirements.txt` | Fallback for people who do not use uv. |

## Setup

This project uses [uv](https://docs.astral.sh/uv/). Install it once:

```bash
# macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then, from this folder:

```bash
uv sync
```

That creates a `.venv` and installs pytest at the exact versions in
`uv.lock`. No virtual environment to activate.

## Run it

```bash
uv run python triage.py
```

## Test it

```bash
uv run pytest
```

You should see `15 passed`.

<details>
<summary>No uv? Use pip instead</summary>

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python triage.py
pytest -q
```
</details>

## The thing you are meant to notice

Run `uv run python triage.py` and look at the bottom of the output, at the average
first response time by segment.

One segment is roughly two and a half times slower than everything else.
That is the discovery moment in the video, and it is also what `TASK.md`
asks Kiro Crew to automate.

## Using this with Kiro Crew

```bash
# read and explain the project
# (ask in the Crew dashboard chat, pointed at this folder)

# hand the whole spec over and walk away
kirocrew run TASK.md
```
