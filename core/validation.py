"""Giriş doğrulama. Hatalar ERR-PLN-003 koduyla yükseltilir."""
from core.constants import ROLES, STATUSES
from core.errors import AppError
from core.text import upper_tr


def validate_shift_days(days: list) -> None:
    if len(days) > 3:
        raise AppError("ERR-PLN-003", "En fazla 3 vardiya günü seçilebilir")
    s = sorted(days)
    if any(b - a == 1 for a, b in zip(s, s[1:])):
        raise AppError("ERR-PLN-003", "Ardışık iki gün vardiya olarak seçilemez")


def validate_person(name, role, shift_days, off_day, status, vessel_id,
                    status_days, past_vessel_ids, past_machine_type_ids) -> dict:
    clean_name = upper_tr(name or "")
    if not clean_name:
        raise AppError("ERR-PLN-003", "Ad soyad boş olamaz")
    if role not in ROLES or status not in STATUSES:
        raise AppError("ERR-PLN-003", "Geçersiz rol veya durum")
    validate_shift_days(shift_days)
    if off_day in shift_days:
        raise AppError("ERR-PLN-003", "Haftalık izin günü vardiya günü olamaz")
    if status == "Sabit" and not vessel_id:
        raise AppError("ERR-PLN-003", "Sabit personel için gemi seçilmeli")
    if status in ("Tersane 8-5", "Tersane Nöbet") and not status_days:
        raise AppError("ERR-PLN-003", "Tersane 8-5 veya Nöbet için gün seçilmeli")
    if role != "Yağcı":
        past_vessel_ids, past_machine_type_ids = [], []
    return {
        "name": clean_name, "role": role, "shift_days": sorted(shift_days),
        "off_day": off_day, "status": status,
        "vessel_id": vessel_id if status in ("Sabit", "Tersane Nöbet") else None,
        "status_days": sorted(status_days) if status in ("Tersane 8-5", "Tersane Nöbet") else [],
        "past_vessel_ids": past_vessel_ids, "past_machine_type_ids": past_machine_type_ids,
    }
