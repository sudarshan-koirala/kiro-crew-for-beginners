"""Tests for the Meridian Labs triage rules."""

import pytest

from triage import (
    SLA_HOURS,
    assign_priority,
    breached_sla,
    load_tickets,
    segment_report,
    triage,
)


def make_ticket(**overrides):
    """A baseline healthy ticket. Override any field you care about."""
    ticket = {
        "ticket_id": "MER-9999",
        "created_at": "2026-06-15 09:00",
        "company": "Northwind Retail",
        "region": "Europe",
        "plan_tier": "Pro",
        "category": "Billing",
        "subject": "Test ticket",
        "status": "Resolved",
        "assigned_to": "a.reyes",
        "first_response_hours": 2.0,
        "reopened_count": 0,
        "csat_score": 5,
    }
    ticket.update(overrides)
    return ticket


# ----------------------------------------------------------------- SLA

def test_enterprise_sla_is_four_hours():
    assert SLA_HOURS["Enterprise"] == 4.0


def test_breach_detected_when_over_target():
    ticket = make_ticket(plan_tier="Enterprise", first_response_hours=9.0)
    assert breached_sla(ticket) is True


def test_no_breach_when_inside_target():
    ticket = make_ticket(plan_tier="Enterprise", first_response_hours=2.0)
    assert breached_sla(ticket) is False


def test_unknown_tier_falls_back_to_24_hours():
    ticket = make_ticket(plan_tier="Trial", first_response_hours=30.0)
    assert breached_sla(ticket) is True


# ------------------------------------------------------------ PRIORITY

def test_enterprise_breach_is_p1():
    ticket = make_ticket(plan_tier="Enterprise", first_response_hours=31.0)
    assert assign_priority(ticket) == "P1"


def test_non_enterprise_breach_is_p2():
    ticket = make_ticket(plan_tier="Pro", first_response_hours=20.0)
    assert assign_priority(ticket) == "P2"


def test_repeatedly_reopened_ticket_is_p2():
    ticket = make_ticket(reopened_count=2)
    assert assign_priority(ticket) == "P2"


def test_unhappy_open_ticket_is_p3():
    ticket = make_ticket(status="Open", csat_score=1)
    assert assign_priority(ticket) == "P3"


def test_healthy_ticket_is_p4():
    assert assign_priority(make_ticket()) == "P4"


def test_resolved_unhappy_ticket_is_not_p3():
    ticket = make_ticket(status="Resolved", csat_score=1)
    assert assign_priority(ticket) == "P4"


# ------------------------------------------------------------- SORTING

def test_triage_puts_p1_first():
    tickets = [
        make_ticket(ticket_id="MER-1", plan_tier="Pro"),
        make_ticket(
            ticket_id="MER-2", plan_tier="Enterprise", first_response_hours=40.0
        ),
    ]
    assert triage(tickets)[0]["ticket_id"] == "MER-2"


def test_ties_break_on_slowest_response():
    tickets = [
        make_ticket(ticket_id="MER-A", plan_tier="Pro", first_response_hours=14.0),
        make_ticket(ticket_id="MER-B", plan_tier="Pro", first_response_hours=22.0),
    ]
    ranked = triage(tickets)
    assert [t["ticket_id"] for t in ranked] == ["MER-B", "MER-A"]


# ---------------------------------------------------------- REAL DATA

def test_csv_loads():
    tickets = load_tickets()
    assert len(tickets) == 52


def test_every_ticket_gets_a_priority():
    ranked = triage(load_tickets())
    assert all(t["priority"] in {"P1", "P2", "P3", "P4"} for t in ranked)


def test_apac_enterprise_is_the_slowest_segment():
    """This is the signal the support team is supposed to notice."""
    report = segment_report(load_tickets())
    worst_segment = next(iter(report))
    assert worst_segment == ("APAC", "Enterprise")
