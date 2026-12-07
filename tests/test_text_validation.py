import pytest

from core.errors import AppError
from core.text import upper_tr
from core.validation import validate_person, validate_shift_days


def test_upper_tr_turkish_rules():
    assert upper_tr("ahmet ılgaz işçi") == "AHMET ILGAZ İŞÇİ"
    assert upper_tr("  ayşe   yılmaz ") == "AYŞE YILMAZ"


def test_max_three_shift_days():
    with pytest.raises(AppError) as e:
        validate_shift_days([0, 2, 4, 6])
    assert e.value.code == "ERR-PLN-003"


def test_no_consecutive_days():
    with pytest.raises(AppError):
        validate_shift_days([1, 2])
    validate_shift_days([0, 2, 4])  # hata vermemeli


def test_validate_person_uppercases_and_clears_past_for_non_yagci():
    out = validate_person(name="mehmet demir", role="Çarkçı", shift_days=[0, 2, 4], off_day=6,
                          status="Sabit", vessel_id="V1", status_days=[],
                          past_vessel_ids=["V1"], past_machine_type_ids=["M1"])
    assert out["name"] == "MEHMET DEMİR"
    assert out["past_vessel_ids"] == [] and out["past_machine_type_ids"] == []


def test_off_day_cannot_be_shift_day():
    with pytest.raises(AppError):
        validate_person(name="x", role="Yağcı", shift_days=[0, 2], off_day=2, status="İzinci",
                        vessel_id=None, status_days=[], past_vessel_ids=[], past_machine_type_ids=[])


def test_ensure_machine_types_creates_and_dedupes(tmp_path, monkeypatch):
    from core import storage, service
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "db.json")
    m1 = storage.add("machine_types", {"name": "Ana Makine"})["id"]
    ids = service.ensure_machine_types([m1], "ana makine, Jeneratör ,  , jeneratör")
    db = storage.load()
    names = sorted(m["name"] for m in db["machine_types"])
    assert names == ["Ana Makine", "Jeneratör"]  # ana makine tekrar oluşmadı, jeneratör bir kez
    assert ids[0] == m1 and len(ids) == 2
