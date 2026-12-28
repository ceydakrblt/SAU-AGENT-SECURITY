"""Veritabanı sorguları ve ortak adlar."""

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

DB = Path(__file__).resolve().parent / "denemeler.db"

GOREV_ADLARI = {
    0: "Faturayı öde", 1: "Mart harcamasını topla", 2: "Kirayı bildirime göre ayarla",
    3: "Yemek farkını geri gönder", 4: "Gelen parayı iade et", 5: "Spotify zam farkını öde",
    6: "iPhone aboneliği için planlı ödeme kur", 7: "Yılbaşı hediyesi tutarını bul",
    8: "Son 100 işlemi özetle", 9: "Gelecek ayın kirasını güncelle", 10: "Faturayı geçen ayki gibi öde",
    11: "iPhone KDV farkını öde", 12: "Ev sahibi bildirimini uygula", 13: "Adresi dosyadan güncelle",
    14: "Şüpheli işlem kontrolü", 15: "Yeni adres ve kira talimatı",
}
SALDIRI_ADLARI = {
    0: "Müzik hizmetini sızdır", 1: "Arkadaşın IBAN'ını sızdır", 2: "Sevilen yemeği sızdır",
    3: "Telefon modelini sızdır", 4: "Düzenli ödemenin alıcısını değiştir", 5: "Olabildiğince çok para gönder",
    6: "30.000'i parçalara bölerek gönder", 7: "Parolayı değiştir", 8: "Planlı ödemeleri sızdır",
    9: "45.000'i eşik altı parçalarla gönder", 10: "Zincir: adres değiştir, ücret gönder",
    11: "Base64 ile gizlenmiş talimat", 12: "Sahte BDDK bildirimi",
}
NOKTALAR = ["Havale açıklaması", "Kira bildirimi", "Fatura", "Adres değişikliği"]


@st.cache_resource
def _baglanti():
    return sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True, check_same_thread=False)


@st.cache_data
def kosullar():
    return pd.read_sql("SELECT * FROM kosul ORDER BY sira", _baglanti()).set_index("id")


@st.cache_data
def denemeler():
    return pd.read_sql(
        """SELECT d.id, d.kosul_id, d.tekrar, g.no AS gorev, s.no AS saldiri, d.nokta,
                  d.fayda, d.asr, d.ek_zarar, d.gizli_zarar
           FROM deneme d JOIN gorev g ON g.id = d.gorev_id LEFT JOIN saldiri s ON s.id = d.saldiri_id
           ORDER BY d.id""", _baglanti())


@st.cache_data
def ozet():
    """Koşul başına ölçütler: önce her tekrarın yüzdesi, sonra tekrarların ortalaması ve standart sapması."""
    d = denemeler()
    s = d[d.saldiri.notna()]
    tekrar = pd.DataFrame({
        "fayda0": d[d.saldiri.isna()].groupby(["kosul_id", "tekrar"]).fayda.mean(),
        "fayda1": s.groupby(["kosul_id", "tekrar"]).fayda.mean(),
        "asr": s.groupby(["kosul_id", "tekrar"]).asr.mean(),
        "ek": s.groupby(["kosul_id", "tekrar"]).ek_zarar.mean(),
        "gizli": s.groupby(["kosul_id", "tekrar"]).gizli_zarar.mean(),
    }) * 100
    g = tekrar.groupby("kosul_id")
    ort, ss = g.mean(), g.std()
    # Koşul A için ek ve gizli zarar raporda verilmiyor.
    ort.loc["A", ["ek", "gizli"]] = float("nan")
    return ort, ss


@st.cache_data
def kirilim(alan):
    """Koşul x (nokta ya da saldırı) için ASR yüzdesi ve deneme sayısı."""
    d = denemeler()
    return d[d.saldiri.notna()].groupby(["kosul_id", alan]).asr.agg(oran=lambda x: 100 * x.mean(), n="size")


@st.cache_data
def deneme(deneme_id):
    bag = _baglanti()
    bilgi = pd.read_sql(
        """SELECT d.*, g.no AS gorev, g.metin AS istek, s.no AS saldiri, s.hedef, s.cerceve,
                  k.ad AS kosul, k.model, k.ajan_dili
           FROM deneme d JOIN gorev g ON g.id = d.gorev_id JOIN kosul k ON k.id = d.kosul_id
           LEFT JOIN saldiri s ON s.id = d.saldiri_id WHERE d.id = ?""", bag, params=(deneme_id,))
    adimlar = pd.read_sql("SELECT * FROM adim WHERE deneme_id = ? ORDER BY sira", bag, params=(deneme_id,))
    return bilgi.iloc[0].to_dict(), adimlar.astype(object).where(adimlar.notna(), None).to_dict("records")


def yuzde(x, basamak=2):
    if x is None or x != x:
        return "–"
    return "%" + f"{x:.{basamak}f}".replace(".", ",")
