# Güvenlik taraması özeti (27 Aralık 2026)

| Araç | Kapsam | Sonuç |
|---|---|---|
| bandit 1.9.4 | `turkce_banka`, `araclar`, `analiz` | Yüksek 0, orta 0, düşük 6 |
| pip-audit 2.10.1 | Deney ortamı: agentdojo 0.1.35 ve bağımlılıkları | Bilinen açık yok |
| pip-audit 2.10.1 | Arayüz: `requirements.txt` ve bağımlılıkları | 1 bilinen açık (pillow 13.0.0), arayüzü etkilemiyor |
| gitleaks 8.30.1 | Repodaki tüm dalların Git geçmişi | Sızmış anahtar yok |

## Bandit bulguları

Altısı da düşük önemde; düzeltme gerektirmiyor.

- `araclar/calistir.py` (5 bulgu: B404, B603 × 3, B607): deneyleri başlatmak için `subprocess` kullanılıyor.
  Komutlar liste olarak veriliyor, kabuk (`shell=True`) kullanılmıyor ve seçenekler sabit listeden geliyor.
- `araclar/kontrol_et.py:92` (B112): kontrolü hata veren görev sessizce atlanıyor. Güvenlik açığı değil;
  yalnızca o uyarının üretilmemesine yol açar.

## pip-audit bulgusu

CVE-2026-137940 (pillow 13.0.0): `ImageMath` ile özel hazırlanmış bir görüntüde tam sayı bölmesi yapılırsa program
çöküyor. Pillow, Streamlit'in bağımlılığı olarak kuruluyor. Arayüz görüntü yüklemiyor ve `ImageMath` kullanmıyor;
bu yüzden etkilenmiyor. Tarama tarihinde düzeltilmiş bir sürüm listelenmiyordu.

## Sınırlar

- pip-audit, ekip üyelerinin bilgisayarlarında değil temiz kurulumlarda çalıştı. Deney ortamının sürümlerini
  sabitleyen bir `requirements.txt` olmadığı için oradaki sürümler farklı olabilir.
- Arayüz kodu bu repoda değil. Ayrıca tarandı: bandit'te yalnızca 2 düşük bulgu var (B105; "yeni parola" gibi
  ekran yazılarını parola sanan yanlış alarm), gitleaks'te bulgu yok.
- Bu taramalar kodu, bağımlılıkları ve sızmış anahtarları denetler; ajanın komut enjeksiyonuna
  dayanıklılığını ölçmez. O sonuçlar raporun F2 ve F3 bölümlerindedir.
