#!/usr/bin/env bash
set -euo pipefail

rm -rf logs
mkdir -p logs

echo "=== 1. Компиляция верификатора Spin для корректной модели (POR включён) ==="
spin -a abp_model.pml
gcc -O2 -o pan pan.c

echo "=== 2. Проверка свойств безопасности P1..P3 (отдельные логи) ==="
./pan -a -N P1_order_integrity   > logs/01_p1_order_integrity.log
./pan -a -N P2_bit_sync          > logs/02_p2_bit_sync.log
./pan -a -N P3_bounded_delivery  > logs/03_p3_bounded_delivery.log
grep -E "ltl |State-vector|errors:" logs/01_p1_order_integrity.log logs/02_p2_bit_sync.log logs/03_p3_bounded_delivery.log

echo "=== 3. Проверка свойств живости P4..P5 с weak fairness (-f) ==="
./pan -a -f -N P4_ack_response        > logs/04_p4_ack_response.log
./pan -a -f -N P5_eventual_completion > logs/05_p5_eventual_completion.log
grep -E "ltl |State-vector|errors:" logs/04_p4_ack_response.log logs/05_p5_eventual_completion.log

echo "=== 4. Сравнение пространства состояний БЕЗ Partial Order Reduction (-DNOREDUCE) ==="
gcc -O2 -DNOREDUCE -o pan_noreduce pan.c
./pan_noreduce -a -N P1_order_integrity > logs/06_noreduce_p1.log
grep -E "ltl |State-vector|errors:" logs/06_noreduce_p1.log

echo "=== 5. Проверка дефектной модели abp_buggy.pml и воспроизведение трассы ==="
spin -a abp_buggy.pml
gcc -O2 -o pan_buggy pan.c
./pan_buggy -a -N P1_order_integrity > logs/07_buggy_p1.log || true
grep -E "assertion violated|State-vector|errors:" logs/07_buggy_p1.log

if [ -f abp_buggy.pml.trail ]; then
    spin -t -p -g -l abp_buggy.pml > logs/08_buggy_counterexample_trace.log
    tail -n 15 logs/08_buggy_counterexample_trace.log
fi

rm -f pan pan_noreduce pan_buggy pan.* _spin_nvr.tmp *.trail

echo "Все проверки Spin завершены. Отдельные логи сохранены в logs/"