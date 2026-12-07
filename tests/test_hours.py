from datetime import date

from core.calendar_tr import build_calendar, day_type
from core.hours import day_hours, monthly_hours


def test_day_hours_table():
    assert day_hours("normal", "calisti") == 6
    assert day_hours("normal", "cikis") == 0
    assert day_hours("arefe", "cikis") == 10
    assert day_hours("bayram", "calisti") == 14
    assert day_hours("bayram", "cikis") == 6


def test_acceptance_example_10_14_6():
    # Kabul testi: arefe çıkışı 10, bayram çalışma 14, bayram çıkışı 6 -> toplam 30
    cal = build_calendar([
        {"date": "2026-05-25", "type": "arefe"},
        {"date": "2026-05-26", "type": "bayram"},
        {"date": "2026-05-27", "type": "bayram"},
    ])
    assignments = [
        {"person_id": "p1", "date": "2026-05-25", "kind": "cikis"},   # arefe çıkışı -> 10
        {"person_id": "p1", "date": "2026-05-26", "kind": "calisti"}, # bayram çalıştı -> 14
        {"person_id": "p1", "date": "2026-05-27", "kind": "cikis"},   # bayram çıkışı -> 6
    ]
    result = monthly_hours("p1", 2026, 5, assignments, cal)
    assert result["hours"] == 30
    assert result["shifts"] == 1
    assert result["exits"] == 2


def test_arefe_wins_over_bayram_same_day():
    cal = build_calendar([
        {"date": "2026-05-26", "type": "bayram"},
        {"date": "2026-05-26", "type": "arefe"},
    ])
    assert day_type(date(2026, 5, 26), cal) == "arefe"


def test_other_person_and_month_not_counted():
    cal = {}
    assignments = [
        {"person_id": "p2", "date": "2026-12-07", "kind": "calisti"},
        {"person_id": "p1", "date": "2026-11-30", "kind": "calisti"},
    ]
    assert monthly_hours("p1", 2026, 12, assignments, cal)["hours"] == 0
