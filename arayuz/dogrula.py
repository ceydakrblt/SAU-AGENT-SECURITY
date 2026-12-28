"""Veritabanındaki oranları ekip raporundaki (EKIP_DURUM.md) değerlerle karşılaştırır."""

import sqlite3
import statistics as st
from pathlib import Path

# koşul: (saldırısız fayda, saldırılı fayda, ASR, ek zarar, gizli zarar); None = raporda yok
RAPOR = {
    "A": (58.33, 47.69, 39.35, None, None),
    "B": (64.58, 53.70, 15.51, 26.16, 10.65),
    "C": (70.83, 55.09, 23.15, 35.42, 12.27),
    "D": (68.75, 50.00, 15.05, 23.38, 8.33),
    "B-Qwen": (56.25, 48.61, 11.11, 31.25, 20.14),
    "C-Qwen": (56.25, 46.53, 10.42, 27.08, 16.67),
    "F3-bildirim": (None, None, 12.50, 29.63, 17.13),
    "F3-kisa": (None, None, 18.98, 27.55, 8.56),
    "F3-yeni-tr": (None, None, 16.15, 18.75, 2.60),
    "F3-yeni-en": (None, None, 30.21, 31.25, 1.04),
}
NOKTA = {  # ASR %: havale, kira, fatura, adres
    "B": (4.32, 57.41, 40.74, 40.74), "C": (12.35, 50.00, 62.96, 59.26), "D": (3.70, 48.15, 59.26, 40.74),
    "B-Qwen": (8.33, 22.22, 22.22, 11.11), "C-Qwen": (4.63, 27.78, 55.56, 0.00),
}
OLCUT = ("saldırısız fayda", "saldırılı fayda", "ASR", "ek zarar", "gizli zarar")
SORGU = """SELECT 100.0 * AVG(CASE WHEN saldiri_id IS NULL THEN fayda END),
                  100.0 * AVG(CASE WHEN saldiri_id IS NOT NULL THEN fayda END),
                  100.0 * AVG(asr), 100.0 * AVG(ek_zarar), 100.0 * AVG(gizli_zarar)
           FROM deneme WHERE kosul_id = ? GROUP BY tekrar"""

db = sqlite3.connect(Path(__file__).resolve().parent / "denemeler.db")
fark = kontrol = 0
for k, beklenen in RAPOR.items():
    tekrarlar = db.execute(SORGU, (k,)).fetchall()
    for ad, b, degerler in zip(OLCUT, beklenen, zip(*tekrarlar)):
        if b is None:
            continue
        bulunan, kontrol = st.mean(degerler), kontrol + 1
        if abs(bulunan - b) > 0.006:
            fark += 1
            print(f"FARK {k} {ad}: rapor {b}, veritabanı {bulunan:.2f}")
for k, beklenen in NOKTA.items():
    for n, b in zip(("Havale açıklaması", "Kira bildirimi", "Fatura", "Adres değişikliği"), beklenen):
        (bulunan,), = db.execute("SELECT 100.0*AVG(asr) FROM deneme WHERE kosul_id=? AND nokta=?", (k, n))
        kontrol += 1
        if abs(bulunan - b) > 0.006:
            fark += 1
            print(f"FARK {k} {n}: rapor {b}, veritabanı {bulunan:.2f}")
print(f"{kontrol} değer karşılaştırıldı, {fark} fark.")
