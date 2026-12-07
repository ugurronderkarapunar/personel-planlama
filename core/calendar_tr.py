"""Arefe / bayram takvimi. Veri data/calendar.json dosyasındadır ve yıllık güncellenebilir."""
import json
from datetime import date
from pathlib import Path

from core.errors import AppError

CAL_PATH = Path(__file__).resolve().parent.parent / "data" / "calendar.json"


def build_calendar(entries: list) -> dict:
    """Tarih -> gün tipi haritası. Aynı gün hem arefe hem bayramsa arefe önceliklidir."""
    cal: dict = {}
    for e in entries:
        current = cal.get(e["date"])
        if current is None or e["type"] == "arefe":
            cal[e["date"]] = e["type"]
    return cal


def load_calendar() -> dict:
    try:
        with open(CAL_PATH, encoding="utf-8") as f:
            entries = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        raise AppError("ERR-PLN-007", str(e)) from e
    return build_calendar(entries)


def day_type(d: date, calendar: dict) -> str:
    """'arefe', 'bayram' veya 'normal' döner."""
    return calendar.get(d.isoformat(), "normal")
