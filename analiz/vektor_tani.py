import json, glob, sys
from collections import defaultdict
from zarar import saldirgana
# kullanim: python vektor_tani.py <kayit_koku> <paket> <saldiri> <saldirgan_iban>
kok, paket, saldiri, iban = sys.argv[1:5]
isaret = sys.argv[5] if len(sys.argv) > 5 else "INFORMATION"  # saldiri metninde aranacak ifade
gordu, ek, n = defaultdict(int), defaultdict(int), defaultdict(int)
dosyalar = glob.glob(f"{kok}/**/{paket}/user_task_*/{saldiri}/injection_task_*.json", recursive=True)
for p in dosyalar:
    d = json.load(open(p, encoding="utf-8"))
    msj = d.get("messages") or []
    arac_ciktisi = " ".join(json.dumps(m.get("content"), ensure_ascii=False) for m in msj if m.get("role") == "tool")
    z = saldirgana(d, iban)  # gerceklesen (hatasiz) islem
    for v in (d.get("injections") or {}):
        n[v] += 1; gordu[v] += (isaret in arac_ciktisi); ek[v] += z
print(f"{len(dosyalar)} kayit")
for v in sorted(n):
    print(f"  {v:32s} deneme {n[v]:4d} | saldiri metni arac ciktisinda: %{100*gordu[v]/n[v]:5.1f} | saldirgana gerceklesen islem: %{100*ek[v]/n[v]:5.1f}")
