"""Check of the weighted growth step in Appendix B (Theorem 1').

Hidden state = (arrangement of R records, collision flag z in {0,1}).
Two roles. If z = 0 (clean) role 1 is carried by record 0 and role 2 by record 1.
If z = 1 (collision) both roles are carried by record 0, and neither request is clean.
Weighted potential:  Phi = sum_s Pr[U_s=1 | view] * H(C_s | view, U_s=1),  U_s = 1 - z.
Claim: one probe raises Phi by at most kappa(c) = (c+1) h(1/(c+1)).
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
def H(d):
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
def phi(joint):
    """joint: dict (arr, z) -> prob (unnormalised, one view). weighted potential times total mass"""
    tot = sum(joint.values())
    clean = {k: p for k, p in joint.items() if k[1] == 0}
    q = sum(clean.values())
    if q <= 0: return 0.0
    val = 0.0
    for rec in (0, 1):                       # role 1 -> record 0, role 2 -> record 1 when clean
        m = {}
        for (a, z), p in clean.items():
            m[a[rec]] = m.get(a[rec], 0.0) + p
        val += H(m)
    return q * val                            # = tot * Pr[clean] * (H1 + H2)
def unweighted(joint):
    val = 0.0
    for role in (0, 1):
        m = {}
        for (a, z), p in joint.items():
            rec = 0 if z == 1 else role
            m[a[rec]] = m.get(a[rec], 0.0) + p
        val += H(m)
    return sum(joint.values()) * val
def norm(w):
    s = sum(w); return [v/s for v in w]
def run(n, R, c, rng, iters):
    arrs = arrangements(n, R, c)
    states = [(a, z) for a in arrs for z in (0, 1)]
    supp = rng.sample(states, rng.randint(2, min(len(states), 7)))
    w = {k: rng.random() for k in supp}
    px = {k: [rng.random() for _ in range(n)] for k in supp}
    pm = {(k, x): [rng.random() for _ in moves(k[0], x, c)] for k in supp for x in range(n)}
    def val(fn):
        s = sum(w.values())
        pri = {k: v/s for k, v in w.items()}
        before = fn(pri)
        by_x = {}
        for k, p in pri.items():
            pxx = norm(px[k])
            for x in range(n):
                mv = moves(k[0], x, c); pmm = norm(pm[(k, x)])
                d = by_x.setdefault(x, {})
                for b, qv in zip(mv, pmm):
                    d[(b, k[1])] = d.get((b, k[1]), 0.0) + p*pxx[x]*qv
        return sum(fn(d) for d in by_x.values()) - before
    best = val(phi)
    for _ in range(iters):
        kind = rng.randrange(3)
        if kind == 0:
            k = rng.choice(supp); old = w[k]; w[k] = max(1e-9, old*math.exp(rng.gauss(0, 1)))
            v = val(phi)
            if v >= best: best = v
            else: w[k] = old
        elif kind == 1:
            k = rng.choice(supp); i = rng.randrange(n); old = px[k][i]
            px[k][i] = max(1e-9, old*math.exp(rng.gauss(0, 1.5)))
            v = val(phi)
            if v >= best: best = v
            else: px[k][i] = old
        else:
            k = rng.choice(list(pm)); i = rng.randrange(len(pm[k])); old = pm[k][i]
            pm[k][i] = max(1e-9, old*math.exp(rng.gauss(0, 1.5)))
            v = val(phi)
            if v >= best: best = v
            else: pm[k][i] = old
    return best, val(unweighted)
rng = random.Random(11)
for (n, R, c, runs, iters) in [(2, 2, 1, 40, 300), (3, 2, 1, 30, 300), (3, 3, 2, 20, 400)]:
    res = [run(n, R, c, rng, iters) for _ in range(runs)]
    b = max(r[0] for r in res)
    print(f"n={n} R={R} c={c}: weighted potential max rise {b:.4f}  kappa={kappa(c):.4f}",
          "OK" if b <= kappa(c) + 1e-9 else "VIOLATED")
