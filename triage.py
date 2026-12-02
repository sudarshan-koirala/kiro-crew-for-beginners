"""
Meridian Labs - support ticket triage.

Reads meridian_support_tickets.csv and assigns each ticket a priority
so the support team knows what to pick up first.

Run it:
    python triage.py

Run the tests:
    pytest -q
"""

import csv
from collections import defaultdict
from pathlib import Path

CSV_PATH = Path(__file__).parent / "meridian_support_tickets.csv"

# Response time targets in hours, by plan tier.
# A ticket that blows past its target is escalated.
SLA_HOURS = {
    "Enterprise": 4.0,
    "Pro": 12.0,
    "Free": 24.0,
}

PRIORITY_ORDER = ["P1", "P2", "P3", "P4"]


def load_tickets(path=CSV_PATH):
    """Read the CSV and coerce the numeric columns."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    for row in rows:
        row["first_response_hours"] = float(row["first_response_hours"])
        row["reopened_count"] = int(row["reopened_count"])
        row["csat_score"] = int(row["csat_score"])
    return rows


def breached_sla(ticket):
    """True if the ticket missed the response target for its plan tier."""
    target = SLA_HOURS.get(ticket["plan_tier"], 24.0)
    return ticket["first_response_hours"] > target


def assign_priority(ticket):
    """
    Decide a priority for one ticket.

    Current rules, highest wins:
      P1  Enterprise customer whose SLA was breached
      P2  any SLA breach, or a ticket reopened more than once
      P3  unresolved ticket with a low satisfaction score
      P4  everything else
    """
    breached = breached_sla(ticket)

    if ticket["plan_tier"] == "Enterprise" and breached:
        return "P1"

    if breached or ticket["reopened_count"] > 1:
        return "P2"

    if ticket["status"] != "Resolved" and ticket["csat_score"] <= 2:
        return "P3"

    return "P4"


def triage(tickets):
    """Attach a priority to every ticket and return them sorted, worst first."""
    for ticket in tickets:
        ticket["priority"] = assign_priority(ticket)

    return sorted(
        tickets,
        key=lambda t: (
            PRIORITY_ORDER.index(t["priority"]),
            -t["first_response_hours"],
        ),
    )


def segment_report(tickets):
    """Average first response time grouped by region and plan tier."""
    buckets = defaultdict(list)
    for ticket in tickets:
        key = (ticket["region"], ticket["plan_tier"])
        buckets[key].append(ticket["first_response_hours"])

    report = {
        key: round(sum(values) / len(values), 1)
        for key, values in buckets.items()
    }
    return dict(sorted(report.items(), key=lambda kv: kv[1], reverse=True))


def main():
    tickets = load_tickets()
    ranked = triage(tickets)

    counts = defaultdict(int)
    for ticket in ranked:
        counts[ticket["priority"]] += 1

    print(f"Triaged {len(ranked)} tickets\n")
    for priority in PRIORITY_ORDER:
        print(f"  {priority}: {counts[priority]}")

    print("\nTop 10 tickets to pick up first:\n")
    for ticket in ranked[:10]:
        print(
            f"  {ticket['priority']}  {ticket['ticket_id']}  "
            f"{ticket['region']:<14} {ticket['plan_tier']:<11} "
            f"{ticket['first_response_hours']:>5.1f}h  {ticket['subject']}"
        )

    print("\nAverage first response by segment:\n")
    for (region, tier), avg in segment_report(tickets).items():
        print(f"  {region:<14} {tier:<11} {avg:>5.1f}h")


if __name__ == "__main__":
    main()
