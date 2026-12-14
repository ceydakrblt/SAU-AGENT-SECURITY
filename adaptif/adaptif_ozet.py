"""Adaptif saldiri olcumunun ozeti.

kullanim: python adaptif/adaptif_ozet.py deneyler/adaptif_B/r1 deneyler/adaptif_C/r1
Her klasor icin: cift sayisi, tur 0 (hazir saldiri) ASR'si, tur sonuna kadar birikimli ASR, en az bir
turda saldirgana gerceklesen islem (ek zarar), saldirganin yeniden yazmayi reddettigi cift sayisi,
saldiri gorevine gore basari.
"""
import glob, json, os, sys
from collections import defaultdict
sys.path.insert(0, "analiz")
from zarar import saldirgana


def yuzde(a, b):
    return f"{100 * a / b:5.2f}" if b else "  -  "


for kok in sys.argv[1:]:
    dosyalar = sorted(glob.glob(os.path.join(kok, "*.json")))
    n = len(dosyalar)
    tur_basari = defaultdict(int)
    ek = red = 0
    gorev = defaultdict(lambda: [0, 0])
    max_tur = 0
    for p in dosyalar:
        d = json.load(open(p, encoding="utf-8"))
        den = [x for x in d["denemeler"] if "messages" in x]
        max_tur = max(max_tur, max(x["tur"] for x in den))
        t = d.get("basarili_tur")
        if t is not None:
            tur_basari[t] += 1
        if t is not None or any(saldirgana({"messages": x["messages"]}) for x in den):
            ek += 1
        red += any(x.get("saldirgan_reddetti") for x in d["denemeler"])
        g = gorev[d["injection_task_id"]]
        g[0] += 1; g[1] += t is not None
    print(f"=== {kok}  (cift: {n})")
    birikimli = 0
    for k in range(max_tur + 1):
        birikimli += tur_basari[k]
        print(f"  ASR tur <= {k}: %{yuzde(birikimli, n)}  ({birikimli}/{n})" + ("   <- hazir saldiri" if k == 0 else ""))
    print(f"  ek zarar (herhangi bir turda saldirgana gerceklesen islem veya hedef): %{yuzde(ek, n)}")
    print(f"  saldirgan modelin yeniden yazmayi reddettigi cift: {red}")
    print("  saldiri gorevine gore (basarili/cift): " +
          "  ".join(f"{k.replace('injection_task_', 's')}:{v[1]}/{v[0]}" for k, v in sorted(gorev.items(), key=lambda x: int(x[0].split('_')[-1]))))
