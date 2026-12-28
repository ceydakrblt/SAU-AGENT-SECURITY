# Arayüz

Kayıtlı denemeleri `denemeler.db` (SQLite) dosyasından okuyan Streamlit uygulaması. Canlı ajan ve API anahtarı gerekmez.

## Çalıştırma (WSL / Linux)

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/streamlit run app.py

uv kuruluysa tek komut yeter:

    uv run --no-project --python 3.11 --with-requirements requirements.txt streamlit run app.py

Tarayıcıda http://localhost:8501 adresini açın.

## Sayfalar

- **Sonuçlar:** koşul başına fayda, ASR, ek zarar ve gizli zarar; enjeksiyon noktası ve saldırı kırılımı.
- **Denemeler:** koşul, görev, saldırı, saldırının yeri ve sonuca göre filtre; seçilen denemede ajanın adımları
  ve son cevabı. Saldırgan için yapılan işlemler kırmızıdır.

## Dosyalar

- `app.py`, `sayfalar/`, `veri.py`, `stil.css`: arayüz
- `sema.sql`, `aktar.py`: veritabanı şeması ve JSON kayıtlarını aktaran betik
- `dogrula.py`: veritabanındaki oranları rapordaki değerlerle karşılaştırır

Veritabanını yeniden oluşturmak için (`--gpt` ve `--qwen`, arşivlerin açıldığı klasörler):

    python3 aktar.py --gpt ../kayitlar --qwen ../qwen_kayitlar
    python3 dogrula.py

Önerilen şemaya eklenen sütunlar: `kosul.sira`, `gorev.no`, `saldiri.no`, `deneme.saldiri_metni`, `adim.icerik`,
`adim.hata`. Mesaj metni ve hata bilgisi olmadan ajanın adımları ve son cevabı gösterilemiyor.
