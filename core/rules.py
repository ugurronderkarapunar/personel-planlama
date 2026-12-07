"""Öneri kuralları. Saf fonksiyonlar: veri ctx sözlüğü olarak dışarıdan verilir, dosya okumaz."""
from datetime import date

from core.calendar_tr import day_type
from core.constants import LOCATIONS  # noqa: F401  (ileride konum kuralı için)
from core.hours import day_hours, monthly_hours

MAX_WEEK_SHIFTS = 3
MONTH_CAP_HOURS = 72
TOP_N = 4
IZINCI = "İzinci"


def _d(s: str) -> date:
    return date.fromisoformat(s)


def _week(d: date) -> tuple:
    y, w, _ = d.isocalendar()
    return (y, w)


def on_leave(pid: str, d: date, leaves: list) -> bool:
    return any(l["person_id"] == pid and _d(l["start"]) <= d <= _d(l["end"]) for l in leaves)


def week_shift_count(pid: str, d: date, assignments: list) -> int:
    return sum(
        1 for a in assignments
        if a["person_id"] == pid and a["kind"] == "calisti" and _week(_d(a["date"])) == _week(d)
    )


def has_history(person: dict, vessel: dict) -> int:
    """2: geminin kendisinde çalışmış. 1: aynı makine tipini kullanan gemide. 0: ilişki yok."""
    if vessel["id"] in person.get("past_vessel_ids", []):
        return 2
    if set(vessel.get("machine_type_ids", [])) & set(person.get("past_machine_type_ids", [])):
        return 1
    return 0


def is_vetoed(pid: str, vid: str, opinions: list) -> bool:
    return any(o["person_id"] == pid and o["vessel_id"] == vid and o.get("veto") for o in opinions)


def person_score(pid: str, vid: str, opinions: list):
    """Çarkçı ve kaptan puanlarının ortalaması. Puan yoksa None."""
    scores = [o["score"] for o in opinions
              if o["person_id"] == pid and o["vessel_id"] == vid and o.get("score") is not None]
    return sum(scores) / len(scores) if scores else None


def ineligible_reason(person: dict, vessel: dict, d: date, ctx: dict):
    """Uygun değilse neden metni, uygunsa None döner."""
    wd = d.weekday()
    pid = person["id"]
    if person["role"] != "Yağcı":
        return "yağcı değil"
    # İzinci personelin sabit vardiya günü yoktur; izinden dönen kişinin yerine her gün gidebilir.
    if person["status"] != IZINCI and wd not in person.get("shift_days", []):
        return "vardiya günü değil"
    if person.get("off_day") == wd:
        return "haftalık izin günü"
    if person["status"] == "Sabit":
        return "sabit vardiyası var"
    if person["status"] in ("Tersane 8-5", "Tersane Nöbet") and wd in person.get("status_days", []):
        return "tersane vardiyası"
    if on_leave(pid, d, ctx["leaves"]):
        return "izinli"
    if any(a["person_id"] == pid and _d(a["date"]) == d for a in ctx["assignments"]):
        return "o gün kayıtlı (vardiya veya çıkış)"
    if is_vetoed(pid, vessel["id"], ctx["opinions"]):
        return "veto"
    if has_history(person, vessel) == 0:
        return "geçmiş görev ilişkisi yok"
    if week_shift_count(pid, d, ctx["assignments"]) >= MAX_WEEK_SHIFTS:
        return "haftalık 3 vardiya dolu"
    added = day_hours(day_type(d, ctx["calendar"]), "calisti")
    current = monthly_hours(pid, d.year, d.month, ctx["assignments"], ctx["calendar"])["hours"]
    if current + added > MONTH_CAP_HOURS:
        return "aylık saat kapasitesi aşılır"
    return None


def suggest(vessel: dict, d: date, ctx: dict, excluded_ids=frozenset()) -> list:
    """En fazla 4 aday. Sıra: puan (yüksek önce), puansızlar sonda, sonra izinci, sonra geçmiş ilişki."""
    rows = []
    for p in ctx["personnel"]:
        if p["id"] in excluded_ids:
            continue
        if ineligible_reason(p, vessel, d, ctx):
            continue
        rows.append({
            "person": p,
            "score": person_score(p["id"], vessel["id"], ctx["opinions"]),
            "relation": has_history(p, vessel),
        })
    rows.sort(key=lambda r: (
        r["score"] is None,
        -(r["score"] or 0),
        r["person"]["status"] != IZINCI,
        -r["relation"],
        r["person"]["name"],
    ))
    return rows[:TOP_N]


def explain(vessel: dict, d: date, ctx: dict) -> list:
    """Her yağcı için uygun/elenme nedenini döner. Tanılama için kullanılır."""
    out = []
    for p in ctx["personnel"]:
        reason = ineligible_reason(p, vessel, d, ctx)
        out.append({"Personel": p["name"], "Durum": p["status"],
                    "Sonuç": "Uygun" if reason is None else f"Elendi: {reason}"})
    return out
