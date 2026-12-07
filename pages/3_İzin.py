import datetime as dt

import streamlit as st

from core import storage
from core.constants import LEAVE_TYPES
from core.errors import AppError
from core.ui import guarded

st.header("🏖️ İzin Kayıtları")

with guarded():
    db = storage.load()
    people = db["personnel"]
    pname = {p["id"]: p["name"] for p in people}

    if not people:
        st.info("Önce personel ekleyin.")
    else:
        st.subheader("Yeni izin")
        pid = st.selectbox("Personel", list(pname), format_func=lambda i: pname[i], key="leave_p")
        ltype = st.selectbox("İzin türü", LEAVE_TYPES, key="leave_t")
        start = st.date_input("Başlangıç", value=dt.date.today(), key="leave_s")
        end = st.date_input("Bitiş", value=dt.date.today(), key="leave_e")
        ret = st.date_input("İş başı tarihi", value=end + dt.timedelta(days=1), key="leave_r")
        if end < start:
            st.warning("Bitiş tarihi başlangıçtan önce olamaz.")
        else:
            st.caption(f"İzin gün sayısı: **{(end - start).days + 1}**")
        if st.button("İzni kaydet", type="primary"):
            if end < start or ret <= end:
                raise AppError("ERR-PLN-003", "Tarihler geçersiz (iş başı, bitişten sonra olmalı)")
            storage.add("leaves", {"person_id": pid, "type": ltype,
                                   "start": start.isoformat(), "end": end.isoformat(),
                                   "return_date": ret.isoformat(),
                                   "days": (end - start).days + 1})
            st.success("İzin kaydedildi.")

        st.subheader("Kayıtlı izinler")
        for l in sorted(db["leaves"], key=lambda x: x["start"], reverse=True):
            c1, c2 = st.columns([5, 1])
            c1.write(f"**{pname.get(l['person_id'], '?')}** · {l['type']} · {l['start']} → {l['end']} "
                     f"({l['days']} gün) · iş başı {l['return_date']}")
            if c2.button("Sil", key=f"del_l_{l['id']}"):
                storage.delete("leaves", l["id"])
                st.success("İzin silindi. Listeyi yenilemek için sayfayı yenileyin.")
