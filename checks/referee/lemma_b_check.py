"""Check of Lemma B (hiding) by linear programming.

Fix a hidden-state law p over arrangements (this is the law given the view
prefix v). Candidates j = 0..m-1; candidate j must have record j in the hand
or probe its cell. Perfect security (relaxed to: the law of the probe SET is
the same for all j; this relaxation only makes the minimum smaller, so it is
a stronger test). Minimise E|P| by LP. Lemma B claims

    sum_j sum_{x cell} mu_j(x)^2  <=  min E|P|          (cells part)
    sum_j mu_j(hand)^2            <=  c                 (hand part)

Also checks the Section 8 inequality on random data.
"""
import itertools, sys
import numpy as np
from scipy.optimize import linprog

HAND = -1


def states(n, R, c):
    out = []
    for loc in itertools.product([HAND] + list(range(n)), repeat=R):
        cells = [l for l in loc if l != HAND]
        if len(set(cells)) == len(cells) and loc.count(HAND) <= c:
            out.append(loc)
    return out


def min_expected_probes(supp, p, n, m):
    subsets = [frozenset(s) for k in range(n + 1) for s in itertools.combinations(range(n), k)]
    nS, nA = len(subsets), len(supp)
    # variables: w[j][a][P] then q[P]
    nv = m * nA * nS + nS
    def wi(j, a, P): return (j * nA + a) * nS + P
    def qi(P): return m * nA * nS + P
    cost = np.zeros(nv)
    for P, S in enumerate(subsets):
        cost[qi(P)] = len(S)
    Aeq, beq = [], []
    bounds = [(0, None)] * nv
    for j in range(m):
        for a, st in enumerate(supp):
            row = np.zeros(nv)
            for P, S in enumerate(subsets):
                row[wi(j, a, P)] = 1
                if st[j] != HAND and st[j] not in S:
                    bounds[wi(j, a, P)] = (0, 0)
            Aeq.append(row); beq.append(p[a])
        for P in range(nS):
            row = np.zeros(nv)
            for a in range(nA):
                row[wi(j, a, P)] = 1
            row[qi(P)] = -1
            Aeq.append(row); beq.append(0.0)
    res = linprog(cost, A_eq=np.array(Aeq), b_eq=np.array(beq), bounds=bounds, method="highs")
    assert res.status == 0, res.message
    return res.fun


def lhs_parts(supp, p, n, m):
    cells = 0.0; hand = 0.0
    for j in range(m):
        mu = {}
        for a, st in enumerate(supp):
            mu[st[j]] = mu.get(st[j], 0.0) + p[a]
        for loc, v in mu.items():
            if loc == HAND: hand += v * v
            else: cells += v * v
    return cells, hand


def run(n, R, c, m, trials, rng):
    allst = states(n, R, c)
    worst = -1e9
    for t in range(trials):
        mode = t % 3
        if mode == 0:      # sparse random law
            k = rng.integers(1, min(len(allst), 6) + 1)
            idx = rng.choice(len(allst), size=k, replace=False)
            p = rng.dirichlet(np.ones(k) * 0.5)
        elif mode == 1:    # full-support random law
            idx = np.arange(len(allst)); p = rng.dirichlet(np.ones(len(allst)) * 0.3)
        else:              # uniform on a random subset
            k = rng.integers(1, len(allst) + 1)
            idx = rng.choice(len(allst), size=k, replace=False); p = np.ones(k) / k
        supp = [allst[i] for i in idx]
        cells, hand = lhs_parts(supp, p, n, m)
        tmin = min_expected_probes(supp, p, n, m)
        worst = max(worst, cells - tmin)
        assert cells <= tmin + 1e-7, ("cells part violated", supp, p, cells, tmin)
        assert hand <= c + 1e-9, ("hand part violated", supp, p, hand)
    return worst


def section8(rng, trials=20000):
    """sum_j sum_x mu_j pi_j <= sum_x pibar + sum_j max_x |pi_j - pibar|,
    given sum_j mu_j(x) <= 1, sum_x mu_j(x) <= 1, mu_j <= pi_j <= 1."""
    worst = -1e9
    for _ in range(trials):
        m = rng.integers(1, 5); n = rng.integers(1, 6)
        mu = rng.dirichlet(np.ones(n + 1) * rng.uniform(0.2, 2), size=m)[:, :n]   # rows sum <= 1
        col = mu.sum(axis=0)
        mu = mu / max(1.0, col.max())                                             # cols sum <= 1
        pi = mu + (1 - mu) * rng.uniform(0, 1, size=mu.shape) * rng.uniform(0, 1)
        pibar = pi.mean(axis=0)
        left = (mu * pi).sum()
        right = pibar.sum() + np.abs(pi - pibar).max(axis=1).sum()
        worst = max(worst, left - right)
    return worst


if __name__ == "__main__":
    rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
    for (n, R, c, m, trials) in [(2, 2, 1, 2, 60), (3, 3, 1, 3, 60), (3, 3, 2, 3, 60),
                                 (4, 3, 1, 3, 40), (4, 4, 2, 4, 20), (3, 2, 0, 2, 40)]:
        w = run(n, R, c, m, trials, rng)
        print(f"n={n} R={R} c={c} m={m}: max over trials of (cells part - min E|P|) = {w:.6f}  (<= 0 required)")
    # tight example: uniform random permutation of n records over n cells
    for n in (2, 3, 4):
        supp = [st for st in states(n, n, 0)]
        p = np.ones(len(supp)) / len(supp)
        cells, hand = lhs_parts(supp, p, n, n)
        print(f"uniform permutation n={n}: cells part {cells:.4f}, min E|P| {min_expected_probes(supp, p, n, n):.4f}")
    print(f"Section 8 inequality: max(left-right) over random trials = {section8(rng):.6f}  (<= 0 required)")
