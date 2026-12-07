from datetime import date

from core.rules import ineligible_reason, suggest

VESSEL = {"id": "V1", "name": "GEMI A", "machine_type_ids": ["M1"]}
MON = date(2026, 12, 7)  # Pazartesi


def person(pid, **kw):
    base = {"id": pid, "name": pid.upper(), "role": "Yağcı", "shift_days": [0, 1, 2, 3, 4, 5, 6],
            "off_day": 6, "status": "İzinci", "past_vessel_ids": ["V1"], "past_machine_type_ids": [],
            "status_days": [], "vessel_id": None}
    base.update(kw)
    return base


def ctx(personnel=(), leaves=(), assignments=(), opinions=(), calendar=None):
    return {"personnel": list(personnel), "leaves": list(leaves), "assignments": list(assignments),
            "opinions": list(opinions), "calendar": calendar or {}}


def test_basic_eligible():
    p = person("p1")
    assert ineligible_reason(p, VESSEL, MON, ctx([p])) is None


def test_off_day_blocks():
    p = person("p1", off_day=0)
    assert ineligible_reason(p, VESSEL, MON, ctx([p])) == "haftalık izin günü"


def test_not_shift_day_blocks():
    # Vardiya günü kuralı İzinci dışındaki (sabit vardiya günü olan) personel için geçerlidir.
    p = person("p1", status="Tersane Nöbet", status_days=[], shift_days=[1, 2, 3])
    assert ineligible_reason(p, VESSEL, MON, ctx([p])) == "vardiya günü değil"


def test_leave_blocks():
    p = person("p1")
    leaves = [{"person_id": "p1", "start": "2026-12-06", "end": "2026-12-08"}]
    assert ineligible_reason(p, VESSEL, MON, ctx([p], leaves=leaves)) == "izinli"


def test_exit_day_blocks_other_vessel():
    p = person("p1")
    assignments = [{"person_id": "p1", "vessel_id": "V9", "date": "2026-12-07", "kind": "cikis"}]
    assert ineligible_reason(p, VESSEL, MON, ctx([p], assignments=assignments)) == "o gün kayıtlı (vardiya veya çıkış)"


def test_fixed_vessel_blocks():
    p = person("p1", status="Sabit", vessel_id="V9")
    assert ineligible_reason(p, VESSEL, MON, ctx([p])) == "sabit vardiyası var"


def test_nobet_on_day_blocks_but_other_day_ok():
    p = person("p1", status="Tersane Nöbet", status_days=[0])
    assert ineligible_reason(p, VESSEL, MON, ctx([p])) == "tersane vardiyası"
    assert ineligible_reason(p, VESSEL, date(2026, 12, 8), ctx([p])) is None


def test_veto_blocks():
    p = person("p1")
    opinions = [{"vessel_id": "V1", "person_id": "p1", "rater_role": "Kaptan", "score": None, "veto": True}]
    assert ineligible_reason(p, VESSEL, MON, ctx([p], opinions=opinions)) == "veto"


def test_no_history_blocks_and_machine_link_allows():
    p = person("p1", past_vessel_ids=[])
    assert ineligible_reason(p, VESSEL, MON, ctx([p])) == "geçmiş görev ilişkisi yok"
    p2 = person("p2", past_vessel_ids=[], past_machine_type_ids=["M1"])
    assert ineligible_reason(p2, VESSEL, MON, ctx([p2])) is None


def test_weekly_three_shift_limit():
    p = person("p1")
    # Aynı ISO haftasında (7-13 Aralık) 3 vardiya var; dördüncü gün reddedilmeli.
    assignments = [{"person_id": "p1", "vessel_id": "V1", "date": d, "kind": "calisti"}
                   for d in ("2026-12-08", "2026-12-09", "2026-12-10")]
    assert ineligible_reason(p, VESSEL, date(2026, 12, 11), ctx([p], assignments=assignments)) == "haftalık 3 vardiya dolu"


def test_monthly_capacity_72_blocks():
    p = person("p1")
    # Her biri bayram vardiyası (14 saat): 5 × 14 = 70, Pazartesi 6 saat ekleyince 76 > 72.
    cal = {d: "bayram" for d in ("2026-12-01", "2026-12-08", "2026-12-15", "2026-12-22", "2026-12-29")}
    assignments = [{"person_id": "p1", "vessel_id": "V1", "date": d, "kind": "calisti"} for d in cal]
    assert ineligible_reason(p, VESSEL, MON, ctx([p], assignments=assignments, calendar=cal)) == "aylık saat kapasitesi aşılır"


def test_suggest_sorted_by_score_and_max_four():
    people = [person(f"p{i}") for i in range(1, 7)]
    scores = {"p1": 5, "p2": 3, "p4": 4, "p5": 2, "p6": 1}  # p3 puansız
    opinions = [{"vessel_id": "V1", "person_id": k, "rater_role": "Kaptan", "score": v, "veto": False}
                for k, v in scores.items()]
    rows = suggest(VESSEL, MON, ctx(people, opinions=opinions))
    assert [r["person"]["id"] for r in rows] == ["p1", "p4", "p2", "p5"]


def test_score_is_average_of_raters():
    people = [person("p1"), person("p2")]
    opinions = [
        {"vessel_id": "V1", "person_id": "p1", "rater_role": "Çarkçı", "score": 5, "veto": False},
        {"vessel_id": "V1", "person_id": "p1", "rater_role": "Kaptan", "score": 3, "veto": False},
        {"vessel_id": "V1", "person_id": "p2", "rater_role": "Kaptan", "score": 4, "veto": False},
    ]
    rows = suggest(VESSEL, MON, ctx(people, opinions=opinions))
    # p1 ortalaması (5+3)/2 = 4, p2 puanı 4: eşit puan, sıra izinci/ilişki/isme göre
    assert rows[0]["score"] == 4 and rows[1]["score"] == 4
    # Ortalama kullanıldığı için p1'in tek puanı (5) değil, ortalama (4) görünmeli
    p1 = next(r for r in rows if r["person"]["id"] == "p1")
    assert p1["score"] == 4


def test_tie_prefers_izinci():
    a = person("pa", status="Tersane Nöbet", status_days=[1])
    b = person("pb", status="İzinci")
    rows = suggest(VESSEL, MON, ctx([a, b]))
    assert rows[0]["person"]["id"] == "pb"


def test_empty_returns_empty_list():
    assert suggest(VESSEL, MON, ctx([])) == []


def test_excluded_ids_are_skipped():
    p = person("p1")
    assert suggest(VESSEL, MON, ctx([p]), excluded_ids={"p1"}) == []


def test_explain_reports_reason_per_person():
    from core.rules import explain
    p = person("p1", off_day=0)
    out = explain(VESSEL, MON, ctx([p]))
    assert out[0]["Sonuç"] == "Elendi: haftalık izin günü"


def test_izinci_can_work_any_day_without_shift_days():
    # İzinci personelin sabit vardiya günü yok; izne çıkanın yerine her gün gidebilir.
    p = person("p1", status="İzinci", shift_days=[])
    assert ineligible_reason(p, VESSEL, MON, ctx([p])) is None


def test_izinci_still_blocked_by_off_day_and_leave():
    p = person("p1", status="İzinci", shift_days=[], off_day=0)
    assert ineligible_reason(p, VESSEL, MON, ctx([p])) == "haftalık izin günü"
    q = person("p2", status="İzinci", shift_days=[])
    leaves = [{"person_id": "p2", "start": "2026-12-07", "end": "2026-12-07"}]
    assert ineligible_reason(q, VESSEL, MON, ctx([q], leaves=leaves)) == "izinli"
