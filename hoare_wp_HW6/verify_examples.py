#!/usr/bin/env python3

def check_abs_diff(a: int, b: int):
    # Precondition P: True
    assert True, "Precondition P failed"
    if a >= b:
        r = a - b
    else:
        r = b - a
    assert r >= 0 and (r == a - b or r == b - a), f"Q failed for ({a}, {b}) -> {r}"
    return r

def check_sum_n(n: int):
    assert n >= 0, f"P failed for n={n}"
    s = 0
    i = 0
    inv = lambda: (0 <= i <= n) and (2 * s == i * (i + 1))
    assert inv(), f"Invariant I failed before loop for n={n}"
    prev_v = n - i
    assert prev_v >= 0

    while i < n:
        i = i + 1
        s = s + i
        assert inv(), f"Invariant I failed at i={i}, s={s}"
        cur_v = n - i
        assert 0 <= cur_v < prev_v, f"Variant V did not decrease: {prev_v} -> {cur_v}"
        prev_v = cur_v

    assert 2 * s == n * (n + 1), f"Q failed for n={n} -> s={s}"
    return s

def check_int_div(a: int, b: int):
    assert a >= 0 and b > 0, f"P failed for ({a}, {b})"
    q = 0
    r = a
    inv = lambda: (a == q * b + r) and (r >= 0) and (b > 0)
    assert inv(), f"Invariant I failed before loop for ({a}, {b})"
    prev_v = r

    while r >= b:
        r = r - b
        q = q + 1
        assert inv(), f"Invariant I failed at q={q}, r={r}"
        cur_v = r
        assert 0 <= cur_v < prev_v, f"Variant V did not decrease: {prev_v} -> {cur_v}"
        prev_v = cur_v

    assert (a == q * b + r) and (0 <= r < b), f"Q failed for ({a}, {b}) -> ({q}, {r})"
    return q, r

def check_array_max(a: list[int], n: int):
    assert n >= 1 and len(a) >= n, f"P failed for a={a}, n={n}"
    m = a[0]
    i = 1
    inv = lambda: (1 <= i <= n) and all(m >= a[k] for k in range(i)) and any(m == a[k] for k in range(i))
    assert inv(), f"Invariant I failed before loop for a={a}, n={n}"
    prev_v = n - i

    while i < n:
        if a[i] > m:
            m = a[i]
        i = i + 1
        assert inv(), f"Invariant I failed at i={i}, m={m}"
        cur_v = n - i
        assert 0 <= cur_v < prev_v, f"Variant V did not decrease: {prev_v} -> {cur_v}"
        prev_v = cur_v

    assert all(m >= a[k] for k in range(n)) and any(m == a[k] for k in range(n)), f"Q failed for a={a}, n={n} -> {m}"
    return m

if __name__ == "__main__":
    for a, b in [(0, 0), (10, 3), (3, 10), (-5, 7), (-2, -9)]:
        res = check_abs_diff(a, b)
        print(f"[PASS] abs_diff({a}, {b}) = {res}")

    for n in [0, 1, 2, 5, 10, 25]:
        res = check_sum_n(n)
        print(f"[PASS] sum_n({n}) = {res}")

    for a, b in [(0, 1), (0, 5), (7, 3), (15, 5), (23, 4)]:
        q, r = check_int_div(a, b)
        print(f"[PASS] int_div({a}, {b}) = (q={q}, r={r})")

    for arr, n in [([42], 1), ([3, 7, 2, 9, 1], 5), ([-10, -3, -25, -1], 4), ([5, 5, 5], 3)]:
        res = check_array_max(arr, n)
        print(f"[PASS] array_max({arr}, {n}) = {res}")

    print("\nВсе проверки P, I, V, Q пройдены успешно!")