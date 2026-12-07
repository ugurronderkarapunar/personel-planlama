"""Streamlit yardımcıları: hata kodunu kullanıcıya gösterir ve loga yazar."""
from contextlib import contextmanager

import streamlit as st

from core.errors import AppError, ERROR_CODES, log_error


def show_code(code: str) -> None:
    st.error(f"Hata kodu: **{code}** — {ERROR_CODES.get(code, '')}. Ayrıntı logs/errors.log dosyasında.")


@contextmanager
def guarded():
    """Sayfa bloğundaki hataları yakalar, kodlu olarak gösterir ve loglar."""
    try:
        yield
    except AppError as e:
        log_error(e.code, e.detail)
        show_code(e.code)
    except Exception as e:  # noqa: BLE001
        log_error("ERR-PLN-099", repr(e))
        show_code("ERR-PLN-099")
