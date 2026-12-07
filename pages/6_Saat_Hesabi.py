import datetime as dt

import streamlit as st

from core import storage
from core.calendar_tr import load_calendar
from core.hours import monthly_hours
from core.rules import MONTH_CAP_HOURS
from core.ui import guarded

st.header("⏱️ Aylık Saat Hesabı")
st.caption(f"Normal kapasite: {MONTH_CAP_HOURS} saat (4 hafta × 18 saat). Bayram ve arefe kuralları uygulanır.")

with guarded():
    db = storage.load()
    cal = load_calendar()
    today = dt.date.today()
    c1, c2 = st.columns(2)
    year = c1.number_input("Yıl", 2024, 2100, today.year)
    month = c2.number_input("Ay", 1, 12, today.month)

    rows = []
    for p in db["personnel"]:
        if p["role"] != "Yağcı":
            continue
        m = monthly_hours(p["id"], int(year), int(month), db["assignments"], cal)
        remaining = MONTH_CAP_HOURS - m["hours"]
        rows.append({
            "Personel": p["name"],
            "Vardiya": m["shifts"],
            "Çıkış": m["exits"],
            "Saat": m["hours"],
            "Kalan kapasite": remaining,
            "Durum": "Kapasite aşıldı" if remaining < 0 else "Uygun",
        })
    if rows:
        st.dataframe(rows, use_container_width=True, hide_index=True)
    else:
        st.info("Yağcı personel bulunmuyor.")
