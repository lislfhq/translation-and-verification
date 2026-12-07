#!/usr/bin/env python3

INT32_MIN = -2147483648
INT32_MAX = 2147483647

def i32(x: int) -> int:
    x &= 0xFFFFFFFF
    return x - 0x100000000 if x >= 0x80000000 else x

def check_abs_diff(a: int, b: int) -> int:
    assert INT32_MIN <= a <= INT32_MAX and INT32_MIN <= b <= INT32_MAX
    assert -INT32_MAX <= (a - b) <= INT32_MAX, f"P failed for ({a}, {b})"

    if a >= b:
        r = i32(a - b)
    else:
        r = i32(b - a)

    assert r >= 0 and (r == i32(a - b) or r == i32(b - a)), f"Q failed for ({a}, {b}) -> {r}"
    return r

def check_sum_n(n: int) -> int:
    assert 0 <= n <= 46340, f"P failed for n={n}"
    s = 0
    i = 0
    inv = lambda: (0 <= i <= n) and (i32(2 * s) == i32(i * i32(i + 1))) and (2 * s == i * (i + 1))
    assert inv(), f"Invariant I failed before loop for n={n}"
    prev_v = n - i

    while i < n:
        i = i32(i + 1)
        s = i32(s + i)
        assert inv(), f"Invariant I failed at i={i}, s={s}"
        cur_v = n - i
        assert 0 <= cur_v < prev_v, f"Variant V did not decrease: {prev_v} -> {cur_v}"
        prev_v = cur_v

    assert i32(2 * s) == i32(n * i32(n + 1)) and (2 * s == n * (n + 1)), f"Q failed for n={n}"
    return s

def check_int_div(a: int, b: int) -> tuple[int, int]:
    assert 0 <= a <= INT32_MAX and 1 <= b <= INT32_MAX, f"P failed for ({a}, {b})"
    q = 0
    r = a
    inv = lambda: (a == i32(i32(q * b) + r)) and (r >= 0) and (b > 0)
    assert inv(), f"Invariant I failed before loop for ({a}, {b})"
    prev_v = r

    while r >= b:
        r = i32(r - b)
        q = i32(q + 1)
        assert inv(), f"Invariant I failed at q={q}, r={r}"
        cur_v = r
        assert 0 <= cur_v < prev_v, f"Variant V did not decrease: {prev_v} -> {cur_v}"
        prev_v = cur_v

    assert (a == i32(i32(q * b) + r)) and (0 <= r < b), f"Q failed for ({a}, {b}) -> ({q}, {r})"
    return q, r

def check_array_max(a: list[int], n: int) -> int:
    assert 1 <= n <= len(a) and all(INT32_MIN <= x <= INT32_MAX for x in a), f"P failed for a={a}, n={n}"
    m = a[0]
    i = 1
    inv = lambda: (
        (1 <= i <= n)
        and all(m >= a[k] for k in range(i))
        and any(m == a[k] for k in range(i))
    )
    assert inv(), f"Invariant I failed before loop for a={a}, n={n}"
    prev_v = n - i

    while i < n:
        if a[i] > m:
            m = a[i]
        i = i32(i + 1)
        assert inv(), f"Invariant I failed at i={i}, m={m}"
        cur_v = n - i
        assert 0 <= cur_v < prev_v, f"Variant V did not decrease: {prev_v} -> {cur_v}"
        prev_v = cur_v

    assert all(m >= a[k] for k in range(n)) and any(m == a[k] for k in range(n)), f"Q failed for a={a}, n={n}"
    return m

def demonstrate_int32_overflow_counterexamples():
    overflow_diff = i32(2147483647 - (-1))
    assert overflow_diff == -2147483648 and overflow_diff < 0
    print(f"[INFO] Без P: i32(2147483647 - (-1)) = {overflow_diff} < 0 (переполнение int32)")

    s = 0
    for k in range(1, 65536 + 1):
        s = i32(s + k)
    assert s < 0
    print(f"[INFO] Без P (n=65536): i32(sum) = {s} < 0 (переполнение int32)")

if __name__ == "__main__":
    demonstrate_int32_overflow_counterexamples()

    for a, b in [(0, 0), (10, 3), (3, 10), (-5, 7), (2147483647, 0), (-2147483647, 0), (1073741823, -1073741824)]:
        res = check_abs_diff(a, b)
        print(f"[PASS] abs_diff({a}, {b}) = {res}")

    for n in [0, 1, 2, 5, 10, 25, 46340]:
        res = check_sum_n(n)
        print(f"[PASS] sum_n({n}) = {res}")

    for a, b in [(0, 1), (0, 5), (7, 3), (15, 5), (23, 4), (2147483647, 2147483647), (2147483647, 1000000)]:
        q, r = check_int_div(a, b)
        print(f"[PASS] int_div({a}, {b}) = (q={q}, r={r})")

    for arr, n in [([42], 1), ([3, 7, 2, 9, 1], 5), ([-10, -3, -25, -1], 4), ([5, 5, 5], 3), ([-2147483648, 2147483647], 2)]:
        res = check_array_max(arr, n)
        print(f"[PASS] array_max({arr}, {n}) = {res}")

    print("\nВсе проверки P, I, V, Q с учётом int32 пройдены успешно!")
