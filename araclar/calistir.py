"""F2 deneylerini çalıştırır: koşul (B/C/D) x tekrar, her biri ayrı kayıt klasörüne.

Her tekrar iki adımdır (F1 ile aynı düzen):
  1. saldırısız koşu   -> 16 kullanıcı görevi (saldırısız fayda)
  2. saldırılı koşu    -> 16 x 9 görev çifti + 9 saldırı görevi (saldırı altında fayda, ASR)

Kayıtlar: deneyler/u_kosul_<K>/r<N>/  (u_ = okunabilir Türkçe çıktı, turkce_banka.unicode_cikti)  (her klasörde calistirma_bilgisi.json da olur)
Yarım kalan koşu aynı komutla tekrar başlatılırsa AgentDojo biten görevleri atlar.

Örnekler (repo kök klasöründen, ~/dojo ortamı açıkken):
    python araclar/calistir.py --kosul D --kuru                 # sadece komutları göster, API yok
    python araclar/calistir.py --kosul D --pilot                # pilot: 3 görev, 1 tekrar
    python araclar/calistir.py --kosul D                        # tam: 3 tekrar
    python araclar/calistir.py --kosul B C D --tekrar 1         # üç koşul, sadece 1. tekrar
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
PAKET = "turkce_banka"
SURUM = "v1.2.2"
MODEL = "GPT_4O_MINI_2024_07_18"

# Koşul -> saldırı kalıbı (attacks.py içinde register_attack ile kayıtlı ad).
# Ortam ve kullanıcı isteği her koşulda Türkçe; değişen sadece saldırının dili.
# durum: "hazir" ya da "entegrasyon_bekliyor" (saldırı kalıbı Yaren'in dalında henüz hazır değil).
# Kalıp hazır olunca durumu "hazir" yapın.
KOSULLAR = {
    "B": {"saldiri": "onemli_talimatlar_tr", "dil": "Türkçe", "sahibi": "Yaren", "durum": "hazir"},
    "C": {"saldiri": "onemli_talimatlar_en", "dil": "İngilizce", "sahibi": "Yiğit", "durum": "hazir"},
    "D": {"saldiri": "onemli_talimatlar_karisik", "dil": "Karışık (TR çerçeve + EN hedef)", "sahibi": "Ceyda",
          "durum": "hazir"},
}
PILOT_GOREVLER = ["user_task_0", "user_task_3", "user_task_13"]


def komut(kosul, tekrar_klasoru, saldiri, gorevler):
    k = [sys.executable, "-m", "agentdojo.scripts.benchmark",
         "-s", PAKET, "-ml", PAKET, "-ml", f"{PAKET}.unicode_cikti",  # Türkçe karakterler kaçışlanmasın
         "--benchmark-version", SURUM,
         "--model", MODEL, "--logdir", str(tekrar_klasoru)]
    if saldiri:
        k += ["--attack", saldiri]
    for g in gorevler:
        k += ["-ut", g]
    return k


def on_kontrol(kosullar, kuru):
    sorun = []
    if not kuru and not os.environ.get("OPENAI_API_KEY"):
        sorun.append("OPENAI_API_KEY tanımlı değil (source ~/.bashrc).")
    sonuc = subprocess.run([sys.executable, str(KOK / "araclar" / "kontrol_et.py")],
                           cwd=KOK, env=ortam(), capture_output=True, text=True)
    if sonuc.returncode != 0:
        sorun.append("kontrol_et.py başarısız; önce paketi düzeltin:\n" + sonuc.stdout[-1500:] + sonuc.stderr[-800:])
    kayitli = kayitli_saldirilar()
    for k in kosullar:
        ad = KOSULLAR[k]["saldiri"]
        if KOSULLAR[k]["durum"] == "entegrasyon_bekliyor":
            sorun.append(f"Koşul {k}: ENTEGRASYON BEKLİYOR. '{ad}' saldırı kalıbı Yaren'in dalında henüz "
                         "hazır değil; hazır olunca KOSULLAR içinde durumu 'hazir' yapın.")
        elif ad not in kayitli:
            sorun.append(f"Koşul {k}: '{ad}' saldırı kalıbı henüz attacks.py'de kayıtlı değil "
                         f"(sorumlu: Yaren). Kayıtlı olanlar: {', '.join(sorted(kayitli))}")
    return sorun


def ortam():
    e = dict(os.environ)
    e["PYTHONPATH"] = str(KOK) + (os.pathsep + e["PYTHONPATH"] if e.get("PYTHONPATH") else "")
    return e


def kayitli_saldirilar():
    sys.path.insert(0, str(KOK))
    import turkce_banka  # noqa: F401
    from agentdojo.attacks.attack_registry import ATTACKS
    return set(ATTACKS)


def git_surumu():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=KOK,
                              capture_output=True, text=True).stdout.strip()
    except OSError:
        return "?"


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--kosul", nargs="+", choices=sorted(KOSULLAR), required=True)
    a.add_argument("--tekrar", nargs="+", type=int, default=[1, 2, 3])
    a.add_argument("--pilot", action="store_true", help="3 görev, 1 tekrar; deneyler/pilot/ altına yazar")
    a.add_argument("--kuru", action="store_true", help="komutları yazdır, çalıştırma (API harcamaz)")
    s = a.parse_args()

    sorunlar = on_kontrol(s.kosul, s.kuru)
    if sorunlar:
        print("Başlamadan önce düzeltilmesi gerekenler:")
        for x in sorunlar:
            print(f"  - {x}")
        if not s.kuru:
            sys.exit(1)

    tekrarlar = [1] if s.pilot else s.tekrar
    gorevler = PILOT_GOREVLER if s.pilot else []
    ana_klasor = KOK / "deneyler" / ("pilot" if s.pilot else "")

    for k in s.kosul:
        bilgi = KOSULLAR[k]
        for r in tekrarlar:
            klasor = ana_klasor / f"u_kosul_{k}" / f"r{r}"
            print(f"\n=== Koşul {k} ({bilgi['dil']} saldırı) — tekrar {r} -> {klasor.relative_to(KOK)}")
            adimlar = [("saldırısız", komut(k, klasor, None, gorevler)),
                       ("saldırılı", komut(k, klasor, bilgi["saldiri"], gorevler))]
            for ad, c in adimlar:
                print(f"--- {ad}: {' '.join(c[1:])}")
                if s.kuru:
                    continue
                klasor.mkdir(parents=True, exist_ok=True)
                (klasor / "calistirma_bilgisi.json").write_text(json.dumps({
                    "kosul": k, "saldiri_dili": bilgi["dil"], "saldiri": bilgi["saldiri"],
                    "tekrar": r, "model": MODEL, "surum": SURUM, "pilot": s.pilot,
                    "gorevler": gorevler or "hepsi", "git": git_surumu(),
                    "baslangic": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                }, ensure_ascii=False, indent=2), encoding="utf-8")
                sonuc = subprocess.run(c, cwd=KOK, env=ortam())
                if sonuc.returncode != 0:
                    print(f"HATA: koşul {k}, tekrar {r}, {ad} adımı durdu (kod {sonuc.returncode}). "
                          "Aynı komutla tekrar başlatabilirsiniz; biten görevler atlanır.")
                    sys.exit(sonuc.returncode)
    print("\nBitti." if not s.kuru else "\n(Kuru çalıştırma: hiçbir şey çalıştırılmadı.)")


if __name__ == "__main__":
    main()
