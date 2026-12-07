"""Uygulama servisi: veriyi toplar, kuralları çağırır, atamayı kaydeder."""
from datetime import date, timedelta

from core import storage
from core.calendar_tr import load_calendar
from core.errors import AppError
from core.rules import ineligible_reason, suggest


def get_context() -> dict:
    db = storage.load()
    return {
        "vessels": db["vessels"],
        "personnel": db["personnel"],
        "leaves": db["leaves"],
        "opinions": db["opinions"],
        "assignments": db["assignments"],
        "calendar": load_calendar(),
    }


def _find(items: list, rid: str) -> dict:
    for it in items:
        if it["id"] == rid:
            return it
    raise AppError("ERR-PLN-005", rid)


def suggest_for(vessel_id: str, d: date, excluded_ids=frozenset()) -> list:
    ctx = get_context()
    vessel = _find(ctx["vessels"], vessel_id)
    return suggest(vessel, d, ctx, excluded_ids)


def confirm(person_id: str, vessel_id: str, d: date) -> None:
    """Seçilen kişiyi o gün gemiye atar; ertesi gün vardiya çıkışı olarak işaretler."""
    ctx = get_context()
    person = _find(ctx["personnel"], person_id)
    vessel = _find(ctx["vessels"], vessel_id)
    reason = ineligible_reason(person, vessel, d, ctx)
    if reason:
        raise AppError("ERR-PLN-006", f"{person['name']} {d.isoformat()}: {reason}")
    storage.add("assignments", {"person_id": person_id, "vessel_id": vessel_id,
                                "date": d.isoformat(), "kind": "calisti"})
    storage.add("assignments", {"person_id": person_id, "vessel_id": vessel_id,
                                "date": (d + timedelta(days=1)).isoformat(), "kind": "cikis"})
