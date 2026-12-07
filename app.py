"""Personel Planlama - giriş sayfası. Sayfalar pages/ klasöründen otomatik yüklenir."""
import streamlit as st

st.set_page_config(page_title="Personel Planlama", page_icon="⚓", layout="centered")

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; max-width: 900px;}
    h1, h2, h3 {letter-spacing: -0.01em;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("⚓ Personel Planlama")
st.write("Soldaki menüden bir sayfa seçin. Önce **Gemi ve Makine** ve **Personel** sayfalarını doldurun.")
st.info("Öneri sayfası günlük aday listesini üretir. Saat hesabı aylık kapasiteyi gösterir.")
