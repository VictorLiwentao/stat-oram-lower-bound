"""Independent check of Lemma A (movement).

Model: n cells, R records, hand capacity c. Hidden state = location tuple.
One probe: the cell x may depend on the hidden state (randomised), the
write-back choice may depend on the hidden state. View gains x only.
Quantity: sum_r H(L'(r) | x) averaged over x, minus sum_r H(L(r)).
Claim: <= kappa(c) = (c+1) h(1/(c+1)).

Optimiser: softmax parametrisation + scipy Powell from random starts.
Also: grid check of the final maximisation step f(B, G) <= f(1, c+1).
"""
import itertools, math, sys
import numpy as np
from scipy.optimize import minimize

HAND = -1


def h2(p):
    return 0.0 if p <= 0 or p >= 1 else -p * math.log2(p) - (1 - p) * math.log2(1 - p)


def kappa(c):
    return (c + 1) * h2(1 / (c + 1))


def states(n, R, c):
    out = []
    for loc in itertools.product([HAND] + list(range(n)), repeat=R):
        cells = [l for l in loc if l != HAND]
        if len(set(cells)) == len(cells) and loc.count(HAND) <= c:
            out.append(loc)
    return out


def successors(a, x, c):
    a = list(a)
    for r, l in enumerate(a):
        if l == x:
            a[r] = HAND
    hand = [r for r, l in enumerate(a) if l == HAND]
    res = []
    if len(hand) <= c:
        res.append(tuple(a))
    for r in hand:
        b = list(a)
        b[r] = x
        res.append(tuple(b))
    return res


def ent(d):
    return -sum(p * math.log2(p) for p in d.values() if p > 1e-300)


def marg_sum(joint, R):
    t = 0.0
    for r in range(R):
        m = {}
        for a, p in joint.items():
            m[a[r]] = m.get(a[r], 0.0) + p
        t += ent(m)
    return t


def softmax(v):
    v = np.asarray(v, dtype=float)
    v = v - v.max()
    e = np.exp(v)
    return e / e.sum()


def make_objective(supp, n, R, c):
    succ = {(a, x): successors(a, x, c) for a in supp for x in range(n)}
    sizes = [len(supp)] + [n] * len(supp) + [len(succ[(a, x)]) for a in supp for x in range(n)]
    total = sum(sizes)

    def unpack(theta):
        i = 0
        pri = softmax(theta[i:i + len(supp)]); i += len(supp)
        px = {}
        for a in supp:
            px[a] = softmax(theta[i:i + n]); i += n
        pm = {}
        for a in supp:
            for x in range(n):
                k = len(succ[(a, x)])
                pm[(a, x)] = softmax(theta[i:i + k]); i += k
        return pri, px, pm

    def gain(theta):
        pri, px, pm = unpack(theta)
        prior = {a: pri[i] for i, a in enumerate(supp)}
        before = marg_sum(prior, R)
        after = 0.0
        for x in range(n):
            d = {}
            for i, a in enumerate(supp):
                w = pri[i] * px[a][x]
                if w <= 0:
                    continue
                for b, q in zip(succ[(a, x)], pm[(a, x)]):
                    d[b] = d.get(b, 0.0) + w * q
            s = sum(d.values())
            if s > 0:
                after += s * marg_sum({b: q / s for b, q in d.items()}, R)
        return after - before

    return total, gain


def search(n, R, c, rng, starts, maxsupp):
    allst = states(n, R, c)
    best = -1e9
    for _ in range(starts):
        k = rng.integers(1, min(len(allst), maxsupp) + 1)
        idx = rng.choice(len(allst), size=k, replace=False)
        supp = [allst[i] for i in idx]
        total, gain = make_objective(supp, n, R, c)
        th0 = rng.normal(0, 2.0, size=total)
        res = minimize(lambda t: -gain(t), th0, method="Powell",
                       options={"maxiter": 4000, "xtol": 1e-4, "ftol": 1e-9})
        best = max(best, -res.fun)
    return best


def grid_max(c, steps=400):
    """max of f(B,G)=G h(B/G) on {0<=B<=min(1,G), 0<G<=c+1}."""
    best = 0.0
    for i in range(1, steps + 1):
        G = (c + 1) * i / steps
        for j in range(0, steps + 1):
            B = min(1.0, G) * j / steps
            best = max(best, G * h2(B / G))
    return best


if __name__ == "__main__":
    rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
    print("grid check of final maximisation (constraints sum b<=1, sum gamma<=c+1 only):")
    for c in (0, 1, 2, 3, 5):
        print(f"  c={c}: grid max {grid_max(c):.4f}   kappa(c)={kappa(c):.4f}")
    print("search for violations of Lemma A:")
    for (n, R, c, starts, ms) in [(2, 2, 0, 6, 4), (2, 2, 1, 12, 5), (2, 3, 1, 10, 5),
                                  (3, 3, 1, 8, 5), (3, 3, 2, 8, 5), (2, 3, 2, 10, 5),
                                  (3, 4, 2, 5, 5), (3, 4, 3, 5, 5)]:
        b = search(n, R, c, rng, starts, ms)
        flag = "OK" if b <= kappa(c) + 1e-7 else "VIOLATED"
        print(f"  n={n} R={R} c={c}: best gain {b:.4f}   kappa={kappa(c):.4f}   {flag}")
