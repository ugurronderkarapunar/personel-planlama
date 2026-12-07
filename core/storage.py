"""JSON tabanlı veri katmanı. Tüm okuma/yazma bu modülden yapılır."""
import json
import os
import tempfile
import uuid
from pathlib import Path

from core.errors import AppError

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "db.json"
COLLECTIONS = ("vessels", "machine_types", "personnel", "leaves", "opinions", "assignments")


def _empty() -> dict:
    return {c: [] for c in COLLECTIONS}


def load() -> dict:
    """Veritabanını okur. Dosya yoksa boş yapı döner."""
    if not DB_PATH.exists():
        return _empty()
    try:
        with open(DB_PATH, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        raise AppError("ERR-PLN-001", str(e)) from e
    for c in COLLECTIONS:
        data.setdefault(c, [])
    return data


def save(data: dict) -> None:
    """Veritabanını geçici dosya üzerinden atomik olarak yazar."""
    try:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=DB_PATH.parent, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, DB_PATH)
    except OSError as e:
        raise AppError("ERR-PLN-002", str(e)) from e


def new_id() -> str:
    return uuid.uuid4().hex[:10]


def add(collection: str, item: dict) -> dict:
    data = load()
    record = {**item, "id": new_id()}
    data[collection].append(record)
    save(data)
    return record


def update(collection: str, record_id: str, changes: dict) -> dict:
    data = load()
    for rec in data[collection]:
        if rec["id"] == record_id:
            rec.update(changes)
            save(data)
            return rec
    raise AppError("ERR-PLN-005", f"{collection}:{record_id}")


def delete(collection: str, record_id: str) -> None:
    data = load()
    before = len(data[collection])
    data[collection] = [r for r in data[collection] if r["id"] != record_id]
    if len(data[collection]) == before:
        raise AppError("ERR-PLN-005", f"{collection}:{record_id}")
    save(data)
