"""SAU Agent Security: ölçüm sonuçları ve deneme gezgini.

Çalıştırma: streamlit run app.py
"""

from pathlib import Path

import streamlit as st

import veri

st.set_page_config(page_title="SAU Agent Security", page_icon=":material/account_balance:", layout="wide")
st.html(Path(__file__).resolve().parent / "stil.css")

if not veri.DB.exists():
    st.error("denemeler.db bulunamadı. Önce aktar.py ile veritabanını oluşturun (bkz. BENIOKU.md).")
    st.stop()

st.navigation([
    st.Page("sayfalar/neden.py", title="1 · Neden?", default=True),
    st.Page("sayfalar/bulgular.py", title="2 · Ne bulduk?", url_path="bulgular"),
    st.Page("sayfalar/ornekler.py", title="3 · Örnekler", url_path="ornekler"),
    st.Page("sayfalar/katki.py", title="4 · Ne kattık?", url_path="katki"),
    st.Page("sayfalar/sonuclar.py", title="Ayrıntılı sonuçlar", url_path="sonuclar"),
    st.Page("sayfalar/denemeler.py", title="Tüm denemeler", url_path="denemeler"),
], position="top").run()
