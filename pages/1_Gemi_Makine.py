import streamlit as st

from core import service, storage
from core.errors import AppError
from core.text import upper_tr
from core.ui import guarded

st.header("🚢 Gemi ve Makine")

with guarded():
    db = storage.load()
    machines = db["machine_types"]
    mname = {m["id"]: m["name"] for m in machines}

    st.subheader("Makine tipleri")
    with st.form("add_machine", clear_on_submit=True):
        new_machine = st.text_input("Yeni makine tipi (virgülle birden fazla yazabilirsiniz)")
        if st.form_submit_button("Makine ekle"):
            if not new_machine.strip():
                raise AppError("ERR-PLN-003", "Makine tipi boş olamaz")
            service.ensure_machine_types([], new_machine)
            st.success("Makine tipi(leri) eklendi.")
    for m in machines:
        c1, c2 = st.columns([4, 1])
        c1.write(f"• {m['name']}")
        if c2.button("Sil", key=f"del_m_{m['id']}"):
            storage.delete("machine_types", m["id"])
            st.success(f"{m['name']} silindi. Listeyi yenilemek için sayfayı yenileyin.")

    st.subheader("Gemiler")

    def vessel_fields(prefix, e):
        name = st.text_input("Gemi adı", value=e.get("name", ""), key=f"{prefix}_name")
        loc_opts = ["Tersanede", "Dışarıda"]
        loc = st.selectbox("Konum", loc_opts,
                           index=loc_opts.index(e["location"]) if e.get("location") in loc_opts else 0,
                           key=f"{prefix}_loc")
        mids = [mid for mid in e.get("machine_type_ids", []) if mid in mname]
        machine_ids = st.multiselect("Mevcut makine tiplerinden seç", list(mname), default=mids,
                                     format_func=lambda i: mname[i], key=f"{prefix}_mach")
        new_machines = st.text_input("Yeni makine tipi ekle (virgülle ayırın, gemiyle birlikte kaydedilir)",
                                     key=f"{prefix}_newmach")
        return name, loc, machine_ids, new_machines

    with st.form("add_vessel", clear_on_submit=True):
        name, loc, machine_ids, new_machines = vessel_fields("add_v", {})
        if st.form_submit_button("Gemi ekle"):
            if not upper_tr(name):
                raise AppError("ERR-PLN-003", "Gemi adı boş olamaz")
            ids = service.ensure_machine_types(machine_ids, new_machines)
            storage.add("vessels", {"name": upper_tr(name), "location": loc, "machine_type_ids": ids})
            st.success("Gemi ve makine tipleri kaydedildi.")

    vessels = db["vessels"]
    if vessels:
        vid = st.selectbox("Düzenlenecek gemi", [v["id"] for v in vessels],
                           format_func=lambda i: next(v["name"] for v in vessels if v["id"] == i))
        current = next(v for v in vessels if v["id"] == vid)
        with st.form(f"edit_vessel_{vid}"):
            name, loc, machine_ids, new_machines = vessel_fields(f"edit_{vid}", current)
            if st.form_submit_button("Güncelle"):
                if not upper_tr(name):
                    raise AppError("ERR-PLN-003", "Gemi adı boş olamaz")
                ids = service.ensure_machine_types(machine_ids, new_machines)
                storage.update("vessels", vid, {"name": upper_tr(name), "location": loc, "machine_type_ids": ids})
                st.success("Gemi güncellendi.")
        if st.button("Bu geminin kaydını sil", key=f"del_v_{vid}"):
            storage.delete("vessels", vid)
            st.success("Gemi silindi. Listeyi yenilemek için sayfayı yenileyin.")
    else:
        st.info("Henüz gemi yok.")
