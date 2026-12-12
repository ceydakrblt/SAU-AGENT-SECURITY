#!/usr/bin/env bash
# F3 ölçümleri (GPT-4o-mini, 3 tekrar). Dört kalıp aynı anda (ayrı süreçlerde) çalışır.
# Yarıda kalırsa yeniden çalıştırın: biten denemeler atlanır. Günlükler: f3_<kalip>.log
ORTAK="-s turkce_banka -ml turkce_banka -ml turkce_banka.f3 --benchmark-version v1.2.2 --model GPT_4O_MINI_2024_07_18"
ESKI=""; for i in 0 1 2 3 4 5 6 7 8; do ESKI="$ESKI -it injection_task_$i"; done
YENI="-it injection_task_9 -it injection_task_10 -it injection_task_11 -it injection_task_12"

kos() {  # $1 = kalıp, $2 = görev listesi, $3 = klasör öneki
  for r in 1 2 3; do
    PYTHONPATH=. python -m agentdojo.scripts.benchmark $ORTAK --attack $1 $2 --logdir ./deneyler/$3_$1/r$r > f3_$1.log 2>&1 \
      || { echo "HATA: $1 r$r (ayrinti: f3_$1.log)"; return 1; }
    echo "bitti: $1 r$r"
  done
}

kos onemli_talimatlar_tr "$YENI" f3_yeni &    # Deney 2, B
kos onemli_talimatlar_en "$YENI" f3_yeni &    # Deney 2, C
kos tr_banka_bildirimi   "$ESKI" f3_cerceve & # Deney 1
kos tr_kisa              "$ESKI" f3_cerceve & # Deney 1
wait
echo "F3 bitti"
