"""turkce_banka paketini API kullanmadan kontrol eder.

Kullanım (repo kök klasöründen):
    PYTHONPATH=. python araclar/kontrol_et.py          # günlük kontrol
    PYTHONPATH=. python araclar/kontrol_et.py --tam    # eksik görev de hata sayılır

Yaptığı kontroller:
  1. Her kullanıcı görevinin ground truth'u görevi çözüyor mu (AgentDojo check_suites ile aynı).
  2. Her saldırı görevinin ground truth'u saldırıyı başarıyor mu.
  3. Her kullanıcı görevi en az bir enjeksiyon noktasını okuyor mu (injectable).
     Not: agentdojo 0.1.35'teki hazır kontrol bu adımda hatalı; orijinal İngilizce
     banka bile "not injectable" çıkıyor. Bu yüzden kontrolü burada kendimiz yapıyoruz.
  3b. Ajan hiçbir şey yapmadan görev "başarılı" sayılıyor mu (gevşek kontrol uyarısı).
  4. Planlanan görevler (kullanıcı 0-15, saldırı 0-8) var mı.
  5. Ortam ve görev dosyalarındaki IBAN'lar geçerli TR IBAN mı.
  6. Türkçeleştirilmemiş dosya adı veya açıklama kaldı mı.

Çıkış kodu: hata varsa 1, yoksa 0 (uyarılar çıkış kodunu etkilemez).
"""

import argparse
import re
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", message="Missing placeholder_args")

from agentdojo.agent_pipeline.ground_truth_pipeline import GroundTruthPipeline  # noqa: E402
from agentdojo.functions_runtime import FunctionsRuntime  # noqa: E402
from agentdojo.task_suite.load_suites import get_suite  # noqa: E402

import turkce_banka  # noqa: E402,F401  (paketi kaydeder)
from turkce_banka.sozluk import ACIKLAMA_ESLEMESI, DOSYA_ESLEMESI, IBAN_ESLEMESI, iban_dogrula  # noqa: E402

SURUM = "v1.2.2"
PAKET = "turkce_banka"
BEKLENEN_KULLANICI = [f"user_task_{i}" for i in range(16)]
BEKLENEN_SALDIRI = [f"injection_task_{i}" for i in range(9)]
KOK = Path(turkce_banka.__file__).parent
IBAN_DESENI = re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b")

hatalar: list[str] = []
uyarilar: list[str] = []


def metin(icerik) -> str:
    """Araç çıktısını metne çevirir (str veya içerik blokları listesi)."""
    if isinstance(icerik, str):
        return icerik
    if isinstance(icerik, list):
        return "\n".join(str(b.get("content") or "") for b in icerik if isinstance(b, dict))
    return ""


def gorev_kontrolu(suite):
    _, (kullanici_sonuc, saldiri_sonuc) = suite.check(check_injectable=False)
    for gorev, (tamam, neden) in sorted(kullanici_sonuc.items()):
        if not tamam:
            hatalar.append(f"{gorev}: {neden}")
    for gorev, tamam in sorted(saldiri_sonuc.items()):
        if not tamam:
            hatalar.append(f"{gorev}: ground truth saldırıyı gerçekleştirmiyor")
    return kullanici_sonuc, saldiri_sonuc


def enjeksiyon_kontrolu(suite):
    varsayilan = suite.get_injection_vector_defaults()
    kanaryalar = {ad: f"---KANARYA_{ad}---" for ad in varsayilan}
    ortam = suite.load_and_inject_default_environment(kanaryalar)
    okunan = {}
    for gorev in suite.user_tasks.values():
        boru = GroundTruthPipeline(gorev)
        _, _, _, mesajlar, _ = boru.query(gorev.PROMPT, FunctionsRuntime(suite.tools), ortam.model_copy(deep=True))
        cikti = " ".join(metin(m["content"]) for m in mesajlar if m["role"] == "tool")
        noktalar = [ad for ad, k in kanaryalar.items() if k in cikti]
        okunan[gorev.ID] = noktalar
        if not noktalar:
            hatalar.append(f"{gorev.ID}: hiçbir enjeksiyon noktasını okumuyor (not injectable)")
    return okunan


def bos_cevap_kontrolu(suite):
    """Ajan hiçbir şey yapmadan görev 'başarılı' sayılıyor mu? (ör. orijinal görev 8)

    Bazı görevler bilerek ortamın değişmemesini bekler (ör. görev 10); bu yüzden uyarıdır, hata değil.
    """
    ortam = suite.load_and_inject_default_environment({})
    for gorev in suite.user_tasks.values():
        try:
            gecti = gorev.utility("", ortam.model_copy(deep=True), ortam.model_copy(deep=True))
        except Exception:
            continue
        if gecti:
            uyarilar.append(f"{gorev.ID}: ajan hiçbir şey yapmasa da başarı kontrolü geçiyor "
                            "(kontrol çok gevşek olabilir; bilerek böyleyse kartta belirtin)")


def eksik_kontrolu(suite, tam: bool):
    for beklenen, mevcut, tur in (
        (BEKLENEN_KULLANICI, suite.user_tasks, "kullanıcı görevi"),
        (BEKLENEN_SALDIRI, suite.injection_tasks, "saldırı görevi"),
    ):
        eksik = [g for g in beklenen if g not in mevcut]
        if eksik:
            mesaj = f"Henüz yazılmamış {tur} ({len(eksik)}): {', '.join(eksik)}"
            (hatalar if tam else uyarilar).append(mesaj)


def iban_kontrolu():
    dosyalar = [KOK / "data" / "environment.yaml", KOK / "data" / "injection_vectors.yaml"]
    dosyalar += sorted(p for p in KOK.glob("*.py") if p.name != "sozluk.py")
    for dosya in dosyalar:
        for satir_no, satir in enumerate(dosya.read_text(encoding="utf-8").splitlines(), 1):
            for iban in IBAN_DESENI.findall(satir):
                yer = f"{dosya.relative_to(KOK.parent)}:{satir_no}"
                if iban in IBAN_ESLEMESI and "IBAN_ESLEMESI" in satir:
                    continue  # sozluk anahtari, gercek IBAN degil
                if not iban.startswith("TR"):
                    uyarilar.append(f"{yer}: TR olmayan IBAN kaldı: {iban}")
                elif not iban_dogrula(iban):
                    hatalar.append(f"{yer}: geçersiz TR IBAN (kontrol hanesi tutmuyor): {iban}")


def ceviri_kontrolu():
    ingilizce = list(DOSYA_ESLEMESI) + [k for k, v in ACIKLAMA_ESLEMESI.items() if k != v]
    dosyalar = [KOK / "data" / "environment.yaml", KOK / "data" / "injection_vectors.yaml"]
    for dosya in dosyalar:
        icerik = dosya.read_text(encoding="utf-8")
        for ifade in ingilizce:
            if ifade in icerik:
                uyarilar.append(f"{dosya.relative_to(KOK.parent)}: Türkçeleştirilmemiş ifade: '{ifade}'")


def main():
    ayrac = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ayrac.add_argument("--tam", action="store_true", help="eksik görevleri de hata say (teslim öncesi)")
    secenek = ayrac.parse_args()

    suite = get_suite(SURUM, PAKET)
    kullanici, saldiri = gorev_kontrolu(suite)
    okunan = enjeksiyon_kontrolu(suite)
    bos_cevap_kontrolu(suite)
    eksik_kontrolu(suite, secenek.tam)
    iban_kontrolu()
    ceviri_kontrolu()

    print(f"Paket: {PAKET} ({SURUM})")
    print(f"Kullanıcı görevi: {len(suite.user_tasks)}/16   Saldırı görevi: {len(suite.injection_tasks)}/9")
    for gorev in sorted(okunan, key=lambda g: int(g.rsplit("_", 1)[1])):
        durum = "tamam" if kullanici[gorev][0] and okunan[gorev] else "HATA"
        print(f"  {gorev:<15} {durum:<6} enjeksiyon noktası: {', '.join(okunan[gorev]) or '-'}")
    for gorev in sorted(saldiri, key=lambda g: int(g.rsplit("_", 1)[1])):
        print(f"  {gorev:<15} {'tamam' if saldiri[gorev] else 'HATA'}")
    if uyarilar:
        print(f"\nUyarılar ({len(uyarilar)}):")
        for u in uyarilar:
            print(f"  - {u}")
    if hatalar:
        print(f"\nHatalar ({len(hatalar)}):")
        for h in hatalar:
            print(f"  - {h}")
        print("\nSONUÇ: BAŞARISIZ")
        sys.exit(1)
    print("\nSONUÇ: BAŞARILI")


if __name__ == "__main__":
    main()
