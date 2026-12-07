import datetime as dt

import streamlit as st

from core import service, storage
from core.errors import log_error
from core.ui import guarded

st.header("📋 Günlük Öneri")

with guarded():
    db = storage.load()
    vessels = db["vessels"]
    vname = {v["id"]: v["name"] for v in vessels}
    pname = {p["id"]: p["name"] for p in db["personnel"]}

    if not vessels:
        st.info("Önce gemi ekleyin.")
    else:
        day = st.date_input("Tarih", value=dt.date.today())
        vid = st.selectbox("Gemi", list(vname), format_func=lambda i: vname[i])

        crew = [p["id"] for p in db["personnel"] if p["status"] == "Sabit" and p.get("vessel_id") == vid]
        excluded = set()
        if st.checkbox("Bu gemide izinli veya gemiden ayrılan personel var"):
            excluded = set(st.multiselect(
                "Boşalan personel (öneri listesinde yer almaz)", crew,
                format_func=lambda i: pname.get(i, "?"),
            ))

        key = (vid, day.isoformat())
        if st.button("En uygun 4 adayı göster", type="primary"):
            rows = service.suggest_for(vid, day, frozenset(excluded))
            st.session_state["rows"] = rows
            st.session_state["rows_key"] = key
            if not rows:
                log_error("ERR-PLN-004", f"{vname[vid]} {day.isoformat()}")

        if st.session_state.get("rows_key") == key:
            rows = st.session_state.get("rows", [])
            if not rows:
                st.warning("Bu gün için uygun aday bulunamadı. (ERR-PLN-004 kaydedildi.)")
                with st.expander("Neden elendi? (her personel için)", expanded=True):
                    st.dataframe(service.explain_for(vid, day), use_container_width=True, hide_index=True)
            for r in rows:
                p = r["person"]
                score = "puansız" if r["score"] is None else f"puan {r['score']:.1f}"
                rel = "gemide çalıştı" if r["relation"] == 2 else "aynı makine tipi"
                c1, c2 = st.columns([4, 1])
                c1.write(f"**{p['name']}** · {score} · {rel} · {p['status']}")
                if c2.button("Seç", key=f"pick_{p['id']}"):
                    service.confirm(p["id"], vid, day)
                    st.success(f"{p['name']} {day.isoformat()} tarihinde {vname[vid]} gemisine atandı. "
                               f"Ertesi gün ({(day + dt.timedelta(days=1)).isoformat()}) vardiya çıkışı işaretlendi.")
                    st.session_state.pop("rows", None)
                    st.session_state.pop("rows_key", None)
                    break
