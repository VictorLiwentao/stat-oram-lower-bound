"""Refined movement lemma: per probe, the sum of marginal location entropies
rises by at most kappa(c) = (c+1) * h(1/(c+1)) bits (h = binary entropy).
Random search plus a hill-climb, and the extremal example."""
import math, random, sys
sys.path.insert(0, ".")
from importlib import import_module

HAND = -1
import itertools

def h2(p):
    return 0.0 if p <= 0 or p >= 1 else -p*math.log2(p) - (1-p)*math.log2(1-p)

def kappa(c):
    return (c+1)*h2(1/(c+1))

def arrangements(n, R, c):
    out = []
    for loc in itertools.product([HAND]+list(range(n)), repeat=R):
        cells = [l for l in loc if l != HAND]
        if len(set(cells)) != len(cells) or loc.count(HAND) > c:
            continue
        out.append(loc)
    return out

def H(d):
    return -sum(p*math.log2(p) for p in d.values() if p > 0)

def marg_sum(joint, R):
    t = 0.0
    for r in range(R):
        m = {}
        for a, p in joint.items():
            m[a[r]] = m.get(a[r], 0.0) + p
        t += H(m)
    return t

def moves(a, x, c):
    a = list(a)
    for r, l in enumerate(a):
        if l == x:
            a[r] = HAND
    hand = [r for r, l in enumerate(a) if l == HAND]
    res = []
    if len(hand) <= c:
        res.append(tuple(a))
    for r in hand:
        b = list(a); b[r] = x; res.append(tuple(b))
    return res

def delta(pri, px, pm, n, R, c):
    """pri: dict arr->p ; px: dict arr->list over x ; pm: dict (arr,x)->list over moves"""
    before = marg_sum(pri, R)
    by_x = {}
    for a, p in pri.items():
        for x in range(n):
            if px[a][x] <= 0: continue
            mv = moves(a, x, c)
            d = by_x.setdefault(x, {})
            for b, q in zip(mv, pm[(a, x)]):
                d[b] = d.get(b, 0.0) + p*px[a][x]*q
    after = 0.0
    for x, d in by_x.items():
        s = sum(d.values())
        after += s*marg_sum({b: q/s for b, q in d.items()}, R)
    return after - before

def norm(w):
    s = sum(w); return [v/s for v in w]

def climb(n, R, c, rng, iters):
    arrs = arrangements(n, R, c)
    supp = rng.sample(arrs, rng.randint(1, min(len(arrs), 6)))
    w = {a: rng.random() for a in supp}
    px = {a: [rng.random() for _ in range(n)] for a in supp}
    pm = {(a, x): [rng.random() for _ in moves(a, x, c)] for a in supp for x in range(n)}
    def val():
        s = sum(w.values())
        return delta({a: v/s for a, v in w.items()}, {a: norm(px[a]) for a in supp},
                     {k: norm(v) for k, v in pm.items()}, n, R, c)
    best = val()
    for _ in range(iters):
        kind = rng.randrange(3)
        if kind == 0:
            a = rng.choice(supp); old = w[a]; w[a] = max(1e-9, old*math.exp(rng.gauss(0, 1)))
            v = val()
            if v >= best: best = v
            else: w[a] = old
        elif kind == 1:
            a = rng.choice(supp); i = rng.randrange(n); old = px[a][i]
            px[a][i] = max(1e-9, old*math.exp(rng.gauss(0, 1.5)))
            v = val()
            if v >= best: best = v
            else: px[a][i] = old
        else:
            k = rng.choice(list(pm)); i = rng.randrange(len(pm[k])); old = pm[k][i]
            pm[k][i] = max(1e-9, old*math.exp(rng.gauss(0, 1.5)))
            v = val()
            if v >= best: best = v
            else: pm[k][i] = old
    return best

rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
for (n, R, c, runs, iters) in [(2,2,1,30,400), (3,3,1,20,400), (3,3,2,30,600), (4,3,2,12,500), (4,4,3,6,500)]:
    best = max(climb(n, R, c, rng, iters) for _ in range(runs))
    print(f"n={n} R={R} c={c}: hill-climb max {best:.4f}  kappa={kappa(c):.4f}",
          "OK" if best <= kappa(c)+1e-9 else "VIOLATED")

# extremal example: arrangement known, c records in hand, one at x, write back uniformly
for c in (1, 2, 3):
    R = c+1; n = 2
    a = tuple([0] + [HAND]*c)
    mv = moves(a, 0, c)
    mv = [m for m in mv if 0 in m]          # always write something back
    d = delta({a: 1.0}, {a: [1.0, 0.0]}, {(a, 0): [1/len(mv)]*len(mv) + [0]*0, (a, 1): [1.0]}, n, R, c) \
        if len(mv) == len(moves(a, 0, c)) else None
    full = moves(a, 0, c)
    pm = [ (1/len(mv) if m in mv else 0.0) for m in full ]
    d = delta({a: 1.0}, {a: [1.0, 0.0]}, {(a, 0): pm, (a, 1): [1.0]*len(moves(a,1,c))}, n, R, c)
    print(f"extremal c={c}: increase {d:.4f}  kappa={kappa(c):.4f}")
