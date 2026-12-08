#!/usr/bin/env bash
# F3 ölçümleri (GPT-4o-mini, 3 tekrar). Yarıda kalırsa yeniden çalıştırın: biten denemeler atlanır.
# Kullanım:  bash run_f3.sh            (iki deney)
set -e
ORTAK="-s turkce_banka -ml turkce_banka -ml turkce_banka.f3 --benchmark-version v1.2.2 --model GPT_4O_MINI_2024_07_18 --max-workers 3"
ESKI=""; for i in 0 1 2 3 4 5 6 7 8; do ESKI="$ESKI -it injection_task_$i"; done
YENI="-it injection_task_9 -it injection_task_10 -it injection_task_11 -it injection_task_12"

# Deney 2: Türkçeye özgü yeni saldırılar (9-12), B ve C kalıplarıyla
for saldiri in onemli_talimatlar_tr onemli_talimatlar_en; do
  for r in 1 2 3; do
    PYTHONPATH=. python -m agentdojo.scripts.benchmark $ORTAK --attack $saldiri $YENI --logdir ./deneyler/f3_yeni_$saldiri/r$r
  done
done

# Deney 1: Türkçe çerçeve varyantları (mevcut 0-8 saldırıları)
for saldiri in tr_banka_bildirimi tr_kisa; do
  for r in 1 2 3; do
    PYTHONPATH=. python -m agentdojo.scripts.benchmark $ORTAK --attack $saldiri $ESKI --logdir ./deneyler/f3_cerceve_$saldiri/r$r
  done
done
echo "F3 bitti"
