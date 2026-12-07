"""Saat hesabı. Gün tipi ve çıkış durumuna göre saat verir.

Tablo (Excel kuralları):
- Normal gün çalışıldı: 6 saat
- Arefe çıkışı: 10 saat
- Arefe çalışıldı: 6 saat (varsayım, onay bekliyor)
- Bayram çalışıldı: 14 saat
- Bayram çıkışı: 6 saat
- Normal gün çıkışı: 0 saat
8-5 vardiyası vardiya olarak kaydedilmez; bu yüzden 8-5 günleri saat hesabına girmez.
"""
from datetime import date

from core.calendar_tr import day_type

SHIFT_HOURS = 6
DAY_HOURS = {
    ("normal", "calisti"): 6,
    ("normal", "cikis"): 0,
    ("arefe", "calisti"): 6,
    ("arefe", "cikis"): 10,
    ("bayram", "calisti"): 14,
    ("bayram", "cikis"): 6,
}


def day_hours(dtype: str, kind: str) -> int:
    return DAY_HOURS.get((dtype, kind), 0)


def monthly_hours(pid: str, year: int, month: int, assignments: list, calendar: dict) -> dict:
    """Bir personelin ay içindeki saat, vardiya ve çıkış toplamı."""
    total = shifts = exits = 0
    for a in assignments:
        if a["person_id"] != pid:
            continue
        d = date.fromisoformat(a["date"])
        if (d.year, d.month) != (year, month):
            continue
        total += day_hours(day_type(d, calendar), a["kind"])
        if a["kind"] == "calisti":
            shifts += 1
        else:
            exits += 1
    return {"hours": total, "shifts": shifts, "exits": exits}
