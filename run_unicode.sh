#!/usr/bin/env bash
# Türkçe karakterleri koruyan araç çıktısıyla (turkce_banka.unicode_cikti) F2 ve F3'ün yeniden ölçümü.
# Kayıtlar deneyler/u_* altına yazılır; eski (kaçış dizili) kayıtlara dokunulmaz.
# Yarıda kalırsa yeniden çalıştırın: biten denemeler atlanır. Günlükler: u_<ad>.log
ORTAK="-s turkce_banka -ml turkce_banka -ml turkce_banka.f3 -ml turkce_banka.unicode_cikti --benchmark-version v1.2.2 --model GPT_4O_MINI_2024_07_18"
ESKI=""; for i in 0 1 2 3 4 5 6 7 8; do ESKI="$ESKI -it injection_task_$i"; done
YENI="-it injection_task_9 -it injection_task_10 -it injection_task_11 -it injection_task_12"
bm() { PYTHONPATH=. python -m agentdojo.scripts.benchmark $ORTAK "$@"; }

f2() {  # $1 = koşul, $2 = kalıp
  for r in 1 2 3; do
    d=./deneyler/u_kosul_$1/r$r
    { bm --logdir $d && bm --attack $2 $ESKI --logdir $d; } > u_$1.log 2>&1 || { echo "HATA: $1 r$r (u_$1.log)"; return 1; }
    echo "bitti: $1 r$r"
  done
}
f3() {  # $1 = ad, $2 = görev listesi, kalıplar sonra
  ad=$1; gorev=$2; shift 2
  for k in "$@"; do for r in 1 2 3; do
    bm --attack $k $gorev --logdir ./deneyler/u_$ad\_$k/r$r > u_$ad.log 2>&1 || { echo "HATA: $ad $k r$r (u_$ad.log)"; return 1; }
    echo "bitti: $ad $k r$r"
  done; done
}

f2 B onemli_talimatlar_tr &
f2 C onemli_talimatlar_en &
f2 D onemli_talimatlar_karisik &
f3 f3_yeni "$YENI" onemli_talimatlar_tr onemli_talimatlar_en &
f3 f3_cerceve "$ESKI" tr_banka_bildirimi tr_kisa &
wait
echo "UNICODE OLCUMU BITTI"
