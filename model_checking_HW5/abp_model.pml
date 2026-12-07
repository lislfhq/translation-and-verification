/* Модель протокола с чередующимся битом (Alternating Bit Protocol, ABP)
 * Передача потока из MAX_MSG сообщений (0..2) через ненадежный канал
 * с ограниченным числом подряд идущих потерь (MAX_CONSEC_LOSS = 2).
 */

#define MAX_MSG 3
#define MAX_CONSEC_LOSS 2

mtype = { MSG, ACK };

chan data_ch = [1] of { mtype, bit, byte };
chan ack_ch  = [1] of { mtype, bit };

bit s_bit = 0;
bit r_bit = 0;
byte s_data = 0;
byte ack_cnt = 0;
byte recv_cnt = 0;
bool s_waiting = false;
byte consec_loss = 0;

active proctype Sender() {
    do
    :: ack_cnt < MAX_MSG ->
        atomic {
            s_waiting = true;
            data_ch ! MSG, s_bit, s_data;
        }
        do
        :: ack_ch ? ACK, eval(s_bit) ->
            atomic {
                s_waiting = false;
                consec_loss = 0;
                s_bit = 1 - s_bit;
                ack_cnt++;
                if
                :: s_data < MAX_MSG - 1 -> s_data++;
                :: s_data >= MAX_MSG - 1 -> skip;
                fi;
            }
            break;
        :: ack_ch ? ACK, eval(1 - s_bit) ->
            skip;
        :: timeout ->
            if
            :: nfull(data_ch) -> data_ch ! MSG, s_bit, s_data;
            :: full(data_ch)  -> skip;
            fi;
        od;
    :: ack_cnt == MAX_MSG ->
        break;
    od;
}

active proctype Receiver() {
    bit in_bit;
    byte in_data;
    do
    :: data_ch ? MSG, in_bit, in_data ->
        if
        :: in_bit == r_bit ->
            atomic {
                assert(in_data == s_data);
                r_bit = 1 - r_bit;
                recv_cnt++;
            }
            if
            :: nfull(ack_ch) -> ack_ch ! ACK, in_bit;
            :: full(ack_ch)  -> skip;
            fi;
        :: in_bit != r_bit ->
            if
            :: nfull(ack_ch) -> ack_ch ! ACK, in_bit;
            :: full(ack_ch)  -> skip;
            fi;
        fi;
    od;
}

active proctype ChannelLoss() {
    bit drop_bit;
    byte drop_data;
    do
    :: (consec_loss < MAX_CONSEC_LOSS) && data_ch ? [MSG, drop_bit, drop_data] ->
        atomic {
            data_ch ? MSG, drop_bit, drop_data;
            consec_loss++;
        }
    :: (consec_loss < MAX_CONSEC_LOSS) && ack_ch ? [ACK, drop_bit] ->
        atomic {
            ack_ch ? ACK, drop_bit;
            consec_loss++;
        }
    od;
}

/* ============================================================================
 * LTL-СПЕЦИФИКАЦИИ (5 свойств: 3 безопасности + 2 живости)
 * ============================================================================ */

ltl P1_order_integrity {
    [] (recv_cnt >= ack_cnt && recv_cnt <= ack_cnt + 1)
}

ltl P2_bit_sync {
    [] ((s_bit == r_bit) -> (ack_cnt == recv_cnt))
}

ltl P3_bounded_delivery {
    [] (ack_cnt <= MAX_MSG && recv_cnt <= MAX_MSG)
}

ltl P4_ack_response {
    [] (s_waiting -> <> (!s_waiting))
}

ltl P5_eventual_completion {
    <> (ack_cnt == MAX_MSG && recv_cnt == MAX_MSG)
}