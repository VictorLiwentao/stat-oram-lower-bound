"""Corollary (b): request order and arithmetic.

Groups of a recursive position map: g_r(k) = floor(k / chi^r), n_r = N / chi^r.
1. Natural cyclic order k_i = i mod N: is any window of n_r requests
   group-distinct at level r?
2. Digit-reversed order: same question.
3. Arithmetic of sum_r log2(n_r / A) versus log2(N)^2 / (2 log2 chi).
"""
import math


def digit_reverse(i, chi, D):
    k = 0
    for _ in range(D):
        k = k * chi + i % chi
        i //= chi
    return k


def window_distinct(keys, N, chi, r):
    n_r = N // chi ** r
    T = len(keys)
    for start in range(T - n_r + 1):
        groups = {keys[t] // chi ** r for t in range(start, start + n_r)}
        if len(groups) != n_r:
            return False
    return True


for chi, D in [(2, 6), (3, 4), (4, 3)]:
    N = chi ** D
    T = 3 * N
    nat = [i % N for i in range(T)]
    rev = [digit_reverse(i % N, chi, D) for i in range(T)]
    ok_nat = [window_distinct(nat, N, chi, r) for r in range(D)]
    ok_rev = [window_distinct(rev, N, chi, r) for r in range(D)]
    print(f"chi={chi} N={N}: natural order distinct per level {ok_nat}")
    print(f"chi={chi} N={N}: digit-reversed order distinct per level {ok_rev}")

print()
print("arithmetic: S = sum over levels of max(0, log2(n_r) - A), A = log2(2 (t+c)(t+1))")
for logN in (20, 40, 80, 160, 1000, 10000):
    for chi in (2, 16):
        lc = math.log2(chi)
        for (t, c) in [(logN ** 2, 1), (logN ** 2, logN ** 2)]:
            A = math.log2(2 * (t + c) * (t + 1))
            S = sum(max(0.0, logN - r * lc - A) for r in range(0, int(logN / lc) + 1))
            lead = logN ** 2 / (2 * lc)
            print(f"  log2N={logN:6d} chi={chi:2d} t={t:.0f} c={c:.0f}: S={S:12.1f}  log^2N/(2 log chi)={lead:12.1f}  ratio={S / lead:.3f}")
