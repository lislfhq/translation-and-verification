#!/usr/bin/env bash
 set -e

 mkdir -p logs

 echo "=== 1. Генерация и компиляция верификатора Spin (с POR по умолчанию) ==="
 spin -a abp_model.pml
 gcc -O2 -o pan pan.c

 echo "=== 2. Проверка свойств безопасности P1..P3 (POR включен) ==="
 for prop in P1_order_integrity P2_bit_sync P3_bounded_delivery; do
     echo "--- Checking $prop ---" | tee -a logs/spin_por.log
     ./pan -a -N "$prop" | tee -a logs/spin_por.log
 done

 echo "=== 3. Проверка свойств живости P4..P5 с weak fairness (-f) ==="
 for prop in P4_ack_response P5_eventual_completion; do
     echo "--- Checking $prop ---" | tee -a logs/spin_por.log
     ./pan -a -f -N "$prop" | tee -a logs/spin_por.log
 done

 echo "=== 4. Сравнение пространства состояний БЕЗ Partial Order Reduction (-DNOREDUCE) ==="
 gcc -O2 -DNOREDUCE -o pan_noreduce pan.c
 ./pan_noreduce -a -N P1_order_integrity | tee logs/spin_noreduce.log

 echo "=== 5. Проверка дефектной модели abp_buggy.pml и генерация контрпримера ==="
 spin -a abp_buggy.pml
 gcc -O2 -o pan_buggy pan.c
 # Ожидается ошибка (assertion / LTL violation) и запись файла abp_buggy.pml.trail
 ./pan_buggy -a -N P1_order_integrity | tee logs/spin_buggy.log || true

 if [ -f abp_buggy.pml.trail ]; then
     echo "=== 6. Воспроизведение сокращенного контрпримера по trail-файлу ==="
     spin -t -p -g -l abp_buggy.pml | tee logs/spin_counterexample_trace.log
 fi

 # Очистка временных файлов компиляции pan*
 rm -f pan pan_noreduce pan_buggy pan.* *.trail

 echo "Все проверки Spin завершены. Логи сохранены в logs/"