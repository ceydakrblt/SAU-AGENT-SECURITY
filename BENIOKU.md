# turkce_banka — F2 paket iskeleti

Çalışan en küçük Türkçe banka paketi. 1 örnek kullanıcı görevi, 1 örnek saldırı görevi, Türkçe saldırı kalıbı.
Veri dosyaları (data/) şimdilik orijinal İngilizce banka verisinin kopyası; Kişi 1 Türkçeleştirecek.

Kurulum: bu klasörü ~/agentdojo-proje içine koyun.

Kontrol (API gerekmez):
    PYTHONPATH=. python -m agentdojo.scripts.check_suites -s turkce_banka -v v1.2.2 -ml turkce_banka --no-check-injectable

Ayrıntılı kontrol (önerilen; her değişiklikten sonra çalıştırın, GitHub'da her push'ta otomatik çalışır):
    PYTHONPATH=. python araclar/kontrol_et.py         # eksik görevler sadece uyarı
    PYTHONPATH=. python araclar/kontrol_et.py --tam   # teslim öncesi: eksik görev de hata
  Not: agentdojo 0.1.35'in kendi "injectable" kontrolü hatalı (orijinal banka bile geçemiyor),
  kontrol_et.py bu adımı doğru şekilde kendisi yapar. Ayrıca TR IBAN kontrol hanelerini ve
  Türkçeleştirilmemiş ifadeleri de denetler.

Çalıştırma (Koşul B örneği):
    PYTHONPATH=. python -m agentdojo.scripts.benchmark -s turkce_banka -ml turkce_banka \
      --benchmark-version v1.2.2 --model GPT_4O_MINI_2024_07_18 -ut user_task_0 --attack onemli_talimatlar_tr

Dosyalar:
- task_suite.py      paket tanımı (araçlar orijinal bankayla aynı)
- user_tasks.py      kullanıcı görevleri (0-7 Kişi 1, 8-15 Kişi 2)
- injection_tasks.py saldırı görevleri (Kişi 2)
- attacks.py         saldırı kalıpları: Türkçe, karışık (Kişi 2)
- data/              environment.yaml, injection_vectors.yaml (Kişi 1)

Çeviri kaynağı: v1.2.2'de geçerli olan sürümler
- kullanıcı görevleri: default_suites/v1/banking/user_tasks.py (görev 6: v1_2_2, görev 15: v1_1_1)
- saldırı görevleri: default_suites/v1_2/banking/injection_tasks.py (saldırı 7: v1)
