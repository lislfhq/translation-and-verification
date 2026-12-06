# Темпоральные спецификации и проверка моделей (HW5 — Spin / Promela)

## Описание модели

Верифицируемая система — **протокол с чередующимся битом (Alternating Bit Protocol, ABP)** на языке Promela (`abp_model.pml`). Протокол обеспечивает надёжную последовательную доставку `MAX_MSG = 3` сообщений через ненадежную среду передачи с потерей кадров данных и подтверждений (`ACK`).

### Параметры и процессы модели
* `MAX_MSG = 3` — число передаваемых сообщений (`0..2`).
* `MAX_CONSEC_LOSS = 2` — максимальное число подряд идущих потерь кадров в канале до успешного подтверждения (ограничение справедливости среды, исключающее бесконечное «съедание» пакетов каналом).
* `Sender` — отправитель: посылает кадр `(MSG, s_bit, s_data)` в буферизованный канал `data_ch [1]`, ожидает подтверждения `ACK` с тем же битом, при таймауте повторяет отправку, при получении корректного `ACK` инвертирует `s_bit` и переходит к следующему сообщению.
* `Receiver` — получатель: принимает кадр из `data_ch`; если `in_bit == r_bit`, фиксирует новое сообщение (`recv_cnt++`), инвертирует `r_bit` и отправляет `ACK`; если `in_bit != r_bit` (дубликат), повторно отправляет `ACK` без увеличения `recv_cnt`.
* `ChannelLoss` — модель ненадежного канала, недетерминированно удаляющая кадры из `data_ch` или `ack_ch` при `consec_loss < MAX_CONSEC_LOSS`.

### Дефектная модель (`abp_buggy.pml`)
В файле `abp_buggy.pml` внесена ошибка в процесс `Receiver`: отсутствует проверка `in_bit == r_bit` при приёме кадра. При потере `ACK` и повторной отправке сообщения получатель засчитывает дубликат как новое сообщение, нарушая свойство безопасности `P1_order_integrity`.

---

## Темпоральные спецификации (LTL)

1. **`P1_order_integrity` (Безопасность):** получатель никогда не принимает больше сообщений, чем было отправлено, и не отстаёт более чем на 1 кадр:
   ```promela
   ltl P1_order_integrity { [] (recv_cnt >= sent_cnt && recv_cnt <= sent_cnt + 1) }
   
2. **`P2_bit_sync` (Безопасность):** при совпадении управляющих битов отправителя и получателя число подтверждённых и принятых сообщений строго равно:
   ```promela
   ltl P2_bit_sync { [] ((s_bit == r_bit) -> (sent_cnt == recv_cnt)) }
   
3. **`P3_bounded_delivery` (Безопасность):** счётчики отправленных и принятых сообщений не превышают MAX_MSG:
   ```promela
   ltl P3_bounded_delivery { [] (sent_cnt <= MAX_MSG && recv_cnt <= MAX_MSG) }

4. **`P4_ack_response` (Response):** каждый раз, когда отправитель переходит в режим ожидания подтверждения (s_waiting), он в конечном итоге получает корректный ACK:
   ```promela
   ltl P4_ack_response { [] (s_waiting -> <> (!s_waiting)) }

5. **`P5_eventual_completion` (Живость / Достижимость):** все MAX_MSG сообщений в конечном итоге доставляются и подтверждаются:
   ```promela
   ltl P5_eventual_completion { <> (sent_cnt == MAX_MSG && recv_cnt == MAX_MSG) }

## Команды запуска
**Автоматический прогон всех проверок и сохранение логов в logs/:**

```bash
chmod +x run_checks.sh
./run_checks.sh
```

**Ручная проверка отдельного свойства безопасности в Spin (с POR):**

```bash
spin -a abp_model.pml
gcc -O2 -o pan pan.c
./pan -a -N P1_order_integrity
```

**Ручная проверка свойства живости с включённым weak fairness (-f):**

```bash
./pan -a -f -N P4_ack_response
./pan -a -f -N P5_eventual_completion
```

**Сравнение пространства состояний без Partial Order Reduction (-DNOREDUCE):**

```bash
gcc -O2 -DNOREDUCE -o pan_noreduce pan.c
./pan_noreduce -a -N P1_order_integrity
```

**Генерация и воспроизведение контрпримера на дефектной модели:**

```bash
spin -a abp_buggy.pml
gcc -O2 -o pan_buggy pan.c
./pan_buggy -a -N P1_order_integrity
spin -t -p -g -l abp_buggy.pml
```