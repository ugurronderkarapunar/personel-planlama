import streamlit as st

from core import storage
from core.constants import RATER_ROLES
from core.errors import AppError
from core.ui import guarded

st.header("⭐ Çarkçı ve Kaptan Görüşleri")
st.caption("Puan 1-5 (5 en iyi, 1 en kötü). Veto işaretlenirse yağcı o gemiye önerilmez.")

with guarded():
    db = storage.load()
    vessels = db["vessels"]
    yagcilar = [p for p in db["personnel"] if p["role"] == "Yağcı"]

    if not vessels or not yagcilar:
        st.info("Görüş girmek için en az bir gemi ve bir yağcı gerekir.")
    else:
        vname = {v["id"]: v["name"] for v in vessels}
        pname = {p["id"]: p["name"] for p in yagcilar}
        with st.form("opinion_form"):
            vid = st.selectbox("Gemi", list(vname), format_func=lambda i: vname[i])
            pid = st.selectbox("Yağcı", list(pname), format_func=lambda i: pname[i])
            rater = st.selectbox("Görüşü veren", RATER_ROLES)
            score_opt = [None, 1, 2, 3, 4, 5]
            score = st.selectbox("Puan (1-5)", score_opt, format_func=lambda s: "Puan yok" if s is None else str(s))
            veto = st.checkbox("Veto (bu gemide önerilmesin)")
            reason = st.text_area("Neden")
            if st.form_submit_button("Görüşü kaydet"):
                if score is None and not veto:
                    raise AppError("ERR-PLN-003", "Puan veya veto girilmeli")
                data = {"vessel_id": vid, "person_id": pid, "rater_role": rater,
                        "score": score, "veto": veto, "reason": reason.strip()}
                existing = next((o for o in db["opinions"] if o["vessel_id"] == vid
                                 and o["person_id"] == pid and o["rater_role"] == rater), None)
                if existing:
                    storage.update("opinions", existing["id"], data)
                    st.success("Görüş güncellendi.")
                else:
                    storage.add("opinions", data)
                    st.success("Görüş kaydedildi.")

        st.subheader("Kayıtlı görüşler")
        for o in db["opinions"]:
            if o["vessel_id"] not in vname or o["person_id"] not in pname:
                continue
            s = "puan yok" if o.get("score") is None else f"puan {o['score']}"
            v = " · VETO" if o.get("veto") else ""
            st.write(f"**{pname[o['person_id']]}** · {vname[o['vessel_id']]} · {o['rater_role']} · {s}{v}"
                     + (f" · {o['reason']}" if o.get("reason") else ""))
