"""Independent test of the weighted growth step of Appendix B.

Hidden state = (arrangement of R records, pattern z).
A pattern z gives, for each term s, either None (request s not clean, weight 0)
or the record that carries its role.  Clean terms of one pattern have distinct
carriers (that is the only structural fact the proof uses).  The probe rule and
the write-back rule may depend on the whole hidden state, including z.

Potential:  Phi = sum_s Pr[U_s=1 | view] * H(L(carrier_s) | view, U_s=1).
Claim: one probe raises E Phi by at most kappa(c).

Mode "bad" drops the distinctness (three clean terms share a carrier) to show
the search has power: the rise should then exceed kappa(1) = 2.
"""
import itertools, math, random, sys
HAND = -1
def h2(p): return 0.0 if p <= 0 or p >= 1 else -p*math.log2(p)-(1-p)*math.log2(1-p)
def kappa(c): return (c+1)*h2(1/(c+1))
def arrangements(n, R, c):
    out = []
    for loc in itertools.product([HAND]+list(range(n)), repeat=R):
        cells = [l for l in loc if l != HAND]
        if len(set(cells)) != len(cells) or loc.count(HAND) > c: continue
        out.append(loc)
    return out
def Hm(d):
    s = sum(d.values())
    return -sum(p/s*math.log2(p/s) for p in d.values() if p > 0)
def moves(a, x, c):
    a = list(a)
    for r, l in enumerate(a):
        if l == x: a[r] = HAND
    hand = [r for r, l in enumerate(a) if l == HAND]
    res = [tuple(a)] if len(hand) <= c else []
    for r in hand:
        b = list(a); b[r] = x; res.append(tuple(b))
    return res
def phi(joint, patterns, m):
    val = 0.0
    for s in range(m):
        d = {}
        q = 0.0
        for (a, z), p in joint.items():
            rec = patterns[z][s]
            if rec is None: continue
            q += p
            d[a[rec]] = d.get(a[rec], 0.0) + p
        if q > 0: val += q * Hm(d)
    return val
def random_patterns(rng, R, m, npat, bad=False):
    pats = []
    for _ in range(npat):
        if bad:
            r = rng.randrange(R); pats.append(tuple([r]*m)); continue
        k = rng.randint(0, min(m, R))
        clean = rng.sample(range(m), k)
        recs = rng.sample(range(R), k)
        p = [None]*m
        for s, r in zip(clean, recs): p[s] = r
        pats.append(tuple(p))
    return pats
def run(n, R, c, m, npat, rng, iters, bad=False):
    arrs = arrangements(n, R, c)
    patterns = random_patterns(rng, R, m, npat, bad)
    states = [(a, z) for a in arrs for z in range(npat)]
    supp = rng.sample(states, rng.randint(2, min(len(states), 9)))
    w = {k: rng.random() for k in supp}
    px = {k: [rng.random() for _ in range(n)] for k in supp}
    pm = {(k, x): [rng.random() for _ in moves(k[0], x, c)] for k in supp for x in range(n)}
    def norm(v):
        s = sum(v); return [t/s for t in v]
    def val():
        s = sum(w.values())
        pri = {k: v/s for k, v in w.items()}
        before = phi(pri, patterns, m)
        by_x = {}
        for k, p in pri.items():
            pxx = norm(px[k])
            for x in range(n):
                mv = moves(k[0], x, c); pmm = norm(pm[(k, x)])
                d = by_x.setdefault(x, {})
                for b, qv in zip(mv, pmm):
                    d[(b, k[1])] = d.get((b, k[1]), 0.0) + p*pxx[x]*qv
        return sum(phi(d, patterns, m) for d in by_x.values()) - before
    best = val()
    for _ in range(iters):
        kind = rng.randrange(3)
        if kind == 0:
            k = rng.choice(supp); old = w[k]; w[k] = max(1e-9, old*math.exp(rng.gauss(0, 1)))
            v = val()
            if v >= best: best = v
            else: w[k] = old
        elif kind == 1:
            k = rng.choice(supp); i = rng.randrange(n); old = px[k][i]
            px[k][i] = max(1e-9, old*math.exp(rng.gauss(0, 1.5)))
            v = val()
            if v >= best: best = v
            else: px[k][i] = old
        else:
            k = rng.choice(list(pm)); i = rng.randrange(len(pm[k])); old = pm[k][i]
            pm[k][i] = max(1e-9, old*math.exp(rng.gauss(0, 1.5)))
            v = val()
            if v >= best: best = v
            else: pm[k][i] = old
    return best
if __name__ == "__main__":
    rng = random.Random(2026)
    cfgs = [(2, 2, 1, 2, 4, 60, 400), (3, 3, 1, 3, 5, 60, 400), (3, 3, 2, 3, 5, 40, 500),
            (3, 4, 2, 4, 6, 25, 500), (2, 3, 2, 3, 6, 40, 500)]
    for (n, R, c, m, npat, runs, iters) in cfgs:
        b = max(run(n, R, c, m, npat, rng, iters) for _ in range(runs))
        print(f"n={n} R={R} c={c} terms={m} patterns={npat}: max rise {b:.4f} kappa={kappa(c):.4f}",
              "OK" if b <= kappa(c)+1e-9 else "VIOLATED")
    b = max(run(2, 2, 1, 3, 3, rng, 400, bad=True) for _ in range(40))
    print(f"power check (3 clean terms share a carrier, c=1): max rise {b:.4f} kappa={kappa(1):.4f}",
          "exceeds kappa as expected" if b > kappa(1) else "no violation found")
