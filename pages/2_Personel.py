import streamlit as st

from core import storage
from core.constants import ROLES, STATUSES, WEEKDAYS
from core.ui import guarded
from core.validation import validate_person

st.header("👥 Personel")
MAX_DAYS = 3


def wd(i):
    return WEEKDAYS[i]


def _has_consecutive(days):
    s = sorted(days)
    return any(b - a == 1 for a, b in zip(s, s[1:]))


def _on_days_change(key):
    """Seçim anında kontrol eder. Kural ihlali olursa önceki geçerli seçime döner."""
    new = sorted(st.session_state[key])
    if len(new) > MAX_DAYS or _has_consecutive(new):
        st.session_state[key] = st.session_state[key + "_ok"]
        st.session_state[key + "_warn"] = (
            "En fazla 3 vardiya günü seçilebilir ve ardışık günler (örn. Pazartesi-Salı) seçilemez."
        )
    else:
        st.session_state[key + "_ok"] = new


def day_selector(label, key, default):
    if key + "_ok" not in st.session_state:
        st.session_state[key + "_ok"] = sorted(default)
        st.session_state[key] = sorted(default)
    st.multiselect(label, list(range(7)), key=key, format_func=wd,
                   on_change=_on_days_change, args=(key,))
    if st.session_state.get(key + "_warn"):
        st.warning(st.session_state.pop(key + "_warn"))
    return sorted(st.session_state[key])


def person_fields(prefix, e, vname, mname):
    """Ekle ve düzelt bölümlerinin ortak alanları. Değerleri sözlük olarak döner."""
    name = st.text_input("Ad Soyad (büyük harfle kaydedilir)", value=e.get("name", ""), key=f"{prefix}_name")
    role = st.selectbox("Rol", ROLES,
                        index=ROLES.index(e["role"]) if e.get("role") in ROLES else 0,
                        key=f"{prefix}_role")
    shift_days = day_selector("Vardiya günleri (en fazla 3, ardışık olamaz; İzinci için boş bırakın)", f"{prefix}_shift",
                              e.get("shift_days", []))
    off_opts = list(range(7))
    off_day = st.selectbox("Haftalık izin günü", off_opts,
                           index=e.get("off_day", 6), format_func=wd, key=f"{prefix}_off")
    status = st.selectbox("Durum", STATUSES,
                          index=STATUSES.index(e["status"]) if e.get("status") in STATUSES else 0,
                          key=f"{prefix}_status")
    vopts = [None] + list(vname)
    cur_vessel = e.get("vessel_id")
    vessel_id = st.selectbox("Gemi (Sabit ve Tersane Nöbet için)", vopts,
                             index=vopts.index(cur_vessel) if cur_vessel in vopts else 0,
                             format_func=lambda v: vname.get(v, "—"), key=f"{prefix}_vessel")
    status_days = day_selector("Gün(ler): Tersane 8-5 veya Nöbet için", f"{prefix}_sdays",
                               e.get("status_days", []))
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

    # Ekleme formu, her kayıttan sonra yeni anahtarlarla sıfırlanır.
    nonce = st.session_state.setdefault("add_nonce", 0)
    st.subheader("Yeni personel")
    vals = person_fields(f"add_p{nonce}", {}, vname, mname)
    if st.button("Personel ekle", type="primary", key=f"add_btn_{nonce}"):
        storage.add("personnel", validate_person(**vals))
        st.session_state["add_nonce"] = nonce + 1
        st.success("Personel eklendi.")
        st.rerun()

    st.subheader("Personel düzeltme ve silme")
    people = db["personnel"]
    if not people:
        st.info("Henüz personel yok. Yukarıdan ekleyebilirsiniz.")
    else:
        pid = st.selectbox("Düzenlenecek personel", [p["id"] for p in people],
                           format_func=lambda i: next(p["name"] for p in people if p["id"] == i),
                           key="edit_select")
        cur = next(p for p in people if p["id"] == pid)
        vals = person_fields(f"edit_{pid}", cur, vname, mname)
        c1, c2 = st.columns(2)
        if c1.button("Güncelle", type="primary", key=f"upd_{pid}"):
            storage.update("personnel", pid, validate_person(**vals))
            st.success("Personel güncellendi. Listeyi yenilemek için sayfayı yenileyin.")
        if c2.button("Bu personeli sil", key=f"del_p_{pid}"):
            storage.delete("personnel", pid)
            st.success("Silindi. Listeyi yenilemek için sayfayı yenileyin.")
