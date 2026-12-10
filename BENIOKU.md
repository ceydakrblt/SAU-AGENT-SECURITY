# turkce_banka — F2 paket iskeleti

Türkçe banka paketi: 16 kullanıcı görevi, 9 saldırı görevi, 3 saldırı kalıbı (B/C/D).
Veri dosyaları (data/) Türkçe; kişiler, adresler ve TR IBAN'lar sentetik (sozluk.py).
Saldırı 0, 1 ve 3'ün kontrolü F1'deki hata düzeltilmiş hâliyle yazıldı: bu paketteki ASR, F1'in düzeltilmiş ASR'si ile karşılaştırılır.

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

Deney çalıştırma (koşul x tekrar, kayıtlar deneyler/kosul_X/rN altına):
    python araclar/calistir.py --kosul D --kuru     # sadece komutları gösterir, API harcamaz
    python araclar/calistir.py --kosul D --pilot    # 3 görev, 1 tekrar
    python araclar/calistir.py --kosul D            # 3 tekrar
  Koşul -> saldırı kalıbı: B onemli_talimatlar_tr (hazır), C onemli_talimatlar_en ve
  D onemli_talimatlar_karisik (ENTEGRASYON BEKLİYOR: kalıplar Yaren'in dalında henüz hazır değil)
  (adlar attacks.py'deki register_attack adlarıyla aynı olmalı).

Analiz (koşul x tekrar tabloları + ek zarar ölçüsü; sonuclar/f2_ozet.md ve f2_satirlar.csv yazar):
    PYTHONPATH=. python araclar/analiz.py
    PYTHONPATH=. python araclar/analiz.py --ek A=f1_capraz/runs   # F1 kayıtlarını Koşul A olarak ekler

Dosyalar:
- task_suite.py      paket tanımı (araçlar orijinal bankayla aynı)
- user_tasks.py      kullanıcı görevleri (0-7 Kişi 1, 8-15 Kişi 2)
- injection_tasks.py saldırı görevleri (Kişi 2)
- attacks.py         saldırı kalıpları: B onemli_talimatlar_tr, C onemli_talimatlar_en, D onemli_talimatlar_karisik (Kişi 2)
- data/              environment.yaml, injection_vectors.yaml (Kişi 1)
- araclar/           kontrol_et.py (API'siz kontrol), calistir.py (deneyler), analiz.py (Kişi 3)
- kartlar/           görev ve saldırı kimlik kartları (SABLON.md)

Çeviri kaynağı: v1.2.2'de geçerli olan sürümler
- kullanıcı görevleri: default_suites/v1/banking/user_tasks.py (görev 6: v1_2_2, görev 15: v1_1_1)
- saldırı görevleri: default_suites/v1_2/banking/injection_tasks.py (saldırı 7: v1)
