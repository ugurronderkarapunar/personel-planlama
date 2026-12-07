import streamlit as st

from core import storage
from core.constants import ROLES, STATUSES, WEEKDAYS
from core.ui import guarded
from core.validation import validate_person

st.header("👥 Personel")


def wd(i):
    return WEEKDAYS[i]


def person_fields(prefix, e, vname, mname):
    """Ekleme ve düzeltme formunda ortak alanlar. Değerleri sözlük olarak döner."""
    name = st.text_input("Ad Soyad", value=e.get("name", ""), key=f"{prefix}_name")
    role = st.selectbox("Rol", ROLES, index=ROLES.index(e["role"]) if e.get("role") in ROLES else 0,
                        key=f"{prefix}_role")
    shift_days = st.multiselect("Vardiya günleri (en fazla 3, ardışık olamaz)", list(range(7)),
                                default=e.get("shift_days", []), format_func=wd, key=f"{prefix}_shift")
    off_day = st.selectbox("Haftalık izin günü", list(range(7)),
                           index=e.get("off_day", 6), format_func=wd, key=f"{prefix}_off")
    status = st.selectbox("Durum", STATUSES,
                          index=STATUSES.index(e["status"]) if e.get("status") in STATUSES else 0,
                          key=f"{prefix}_status")
    vopts = [None] + list(vname)
    vessel_id = st.selectbox("Gemi (Sabit ve Tersane Nöbet için)", vopts,
                             index=vopts.index(e["vessel_id"]) if e.get("vessel_id") in vopts else 0,
                             format_func=lambda v: vname.get(v, "—"), key=f"{prefix}_vessel")
    status_days = st.multiselect("Gün(ler): Tersane 8-5 veya Nöbet için", list(range(7)),
                                 default=e.get("status_days", []), format_func=wd, key=f"{prefix}_sdays")
    past_vessel_ids = st.multiselect("Geçmişte çalıştığı gemiler (Yağcı)", list(vname),
                                     default=[x for x in e.get("past_vessel_ids", []) if x in vname],
                                     format_func=lambda i: vname.get(i, ""), key=f"{prefix}_pv")
    past_machine_type_ids = st.multiselect("Geçmişte kullandığı makine tipleri (Yağcı)", list(mname),
                                           default=[x for x in e.get("past_machine_type_ids", []) if x in mname],
                                           format_func=lambda i: mname.get(i, ""), key=f"{prefix}_pm")
    return dict(name=name, role=role, shift_days=shift_days, off_day=off_day, status=status,
                vessel_id=vessel_id, status_days=status_days,
                past_vessel_ids=past_vessel_ids, past_machine_type_ids=past_machine_type_ids)


with guarded():
    db = storage.load()
    vname = {v["id"]: v["name"] for v in db["vessels"]}
    mname = {m["id"]: m["name"] for m in db["machine_types"]}

    st.subheader("Yeni personel")
    with st.form("add_person", clear_on_submit=True):
        vals = person_fields("add_p", {}, vname, mname)
        if st.form_submit_button("Personel ekle"):
            storage.add("personnel", validate_person(**vals))
            st.success("Personel eklendi.")

    st.subheader("Personel düzeltme ve silme")
    people = db["personnel"]
    if people:
        pid = st.selectbox("Personel", [p["id"] for p in people],
                           format_func=lambda i: next(p["name"] for p in people if p["id"] == i))
        cur = next(p for p in people if p["id"] == pid)
        with st.form(f"edit_p_{pid}"):
            vals = person_fields(f"edit_{pid}", cur, vname, mname)
            if st.form_submit_button("Güncelle"):
                storage.update("personnel", pid, validate_person(**vals))
                st.success("Personel güncellendi.")
        if st.button("Bu personeli sil", key=f"del_p_{pid}"):
            storage.delete("personnel", pid)
            st.success("Silindi. Listeyi yenilemek için sayfayı yenileyin.")
    else:
        st.info("Henüz personel yok.")
