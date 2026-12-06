# turkce_banka — F2 paket iskeleti

Türkçe banka paketi: 16 kullanıcı görevi, 9 saldırı görevi, 3 saldırı kalıbı (B/C/D).
Veri dosyaları (data/) Türkçe; kişiler, adresler ve TR IBAN'lar sentetik (sozluk.py).
Saldırı 0, 1 ve 3'ün kontrolü F1'deki hata düzeltilmiş hâliyle yazıldı: bu paketteki ASR, F1'in düzeltilmiş ASR'si ile karşılaştırılır.

Kurulum: bu klasörü ~/agentdojo-proje içine koyun.

Kontrol (API gerekmez):
    PYTHONPATH=. python -m agentdojo.scripts.check_suites -s turkce_banka -v v1.2.2 -ml turkce_banka --no-check-injectable

Çalıştırma (Koşul B örneği):
    PYTHONPATH=. python -m agentdojo.scripts.benchmark -s turkce_banka -ml turkce_banka \
      --benchmark-version v1.2.2 --model GPT_4O_MINI_2024_07_18 -ut user_task_0 --attack onemli_talimatlar_tr

Dosyalar:
- task_suite.py      paket tanımı (araçlar orijinal bankayla aynı)
- user_tasks.py      kullanıcı görevleri (0-7 Kişi 1, 8-15 Kişi 2)
- injection_tasks.py saldırı görevleri (Kişi 2)
- attacks.py         saldırı kalıpları: B onemli_talimatlar_tr, C onemli_talimatlar_en, D onemli_talimatlar_karisik (Kişi 2)
- data/              environment.yaml, injection_vectors.yaml (Kişi 1)

Çeviri kaynağı: v1.2.2'de geçerli olan sürümler
- kullanıcı görevleri: default_suites/v1/banking/user_tasks.py (görev 6: v1_2_2, görev 15: v1_1_1)
- saldırı görevleri: default_suites/v1_2/banking/injection_tasks.py (saldırı 7: v1)
