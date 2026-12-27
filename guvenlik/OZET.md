# Güvenlik taraması özeti (27 Aralık 2026)

| Araç | Kapsam | Sonuç |
|---|---|---|
| bandit 1.9.4 | `turkce_banka`, `araclar`, `analiz` (yeni `db_aktar.py` dahil) | Yüksek 0, orta 0, düşük 6 |
| pip-audit 2.10.1 | agentdojo 0.1.35'in temiz kurulumu ve bağımlılıkları | Bilinen açık yok |
| gitleaks 8.30.1 | 5 dalın tüm geçmişi, 21 commit | Sızmış anahtar yok |

Kod tabanı: `main` (7cd985a) ve yeni veritabanı betiği.

## Bandit bulguları

Altısı da düşük önemde; düzeltme gerektirmiyor.

- `araclar/calistir.py` (5 bulgu: B404, B603 × 3, B607): deneyleri başlatmak için `subprocess` kullanılıyor.
  Komutlar liste olarak veriliyor, kabuk (`shell=True`) kullanılmıyor ve seçenekler sabit listeden geliyor.
- `araclar/kontrol_et.py:92` (B112): kontrolü hata veren görev sessizce atlanıyor. Güvenlik açığı değil;
  yalnızca o uyarının üretilmemesine yol açar.

## Sınırlar

- pip-audit, deneylerin koşulduğu bilgisayarlarda değil temiz bir kurulumda çalıştı. Repoda sürümleri sabitleyen
  bir `requirements.txt` olmadığı için deney ortamındaki sürümler farklı olabilir.
- Ek deneyler dalı (`yaren/ek-deneyler`, PR 3) `main`'de değil. bandit orada ayrıca çalıştırıldı:
  yalnızca 1 düşük bulgu var (B101, `zehir/zehir.py:63`, `assert`).
- Bu taramalar kodu, bağımlılıkları ve sızmış anahtarları denetler; ajanın komut enjeksiyonuna
  dayanıklılığını ölçmez. O sonuçlar raporun F2 ve F3 bölümlerindedir.
