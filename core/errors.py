"""Hata kodları ve log yazımı. Her hata benzersiz kod alır ve logs/errors.log dosyasına yazılır."""
import datetime
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_FILE = LOG_DIR / "errors.log"

ERROR_CODES = {
    "ERR-PLN-001": "Veri dosyası okunamadı",
    "ERR-PLN-002": "Veri dosyası yazılamadı",
    "ERR-PLN-003": "Geçersiz giriş",
    "ERR-PLN-004": "Uygun aday bulunamadı",
    "ERR-PLN-005": "Kayıt bulunamadı",
    "ERR-PLN-006": "Vardiya kuralı ihlali",
    "ERR-PLN-007": "Takvim verisi okunamadı",
    "ERR-PLN-099": "Beklenmeyen hata",
}


class AppError(Exception):
    """Kodlu uygulama hatası."""

    def __init__(self, code: str, detail: str = ""):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


def log_error(code: str, detail: str = "") -> None:
    """Hata kodunu, zamanı ve detayı log dosyasına yazar. Log yazılamazsa sessizce geçer."""
    try:
        LOG_DIR.mkdir(exist_ok=True)
        ts = datetime.datetime.now().isoformat(timespec="seconds")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{ts} | {code} | {ERROR_CODES.get(code, '')} | {detail}\n")
    except OSError:
        pass
