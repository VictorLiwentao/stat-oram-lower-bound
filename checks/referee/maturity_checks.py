"""Checks for the maturity step of Appendix B.

(1) Per-view inequality.  m candidates, sub-probability vectors mu_s over cells
    and 'hand', with q_s = total mass, sum_s mu_s(x) <= 1 per cell,
    sum_s mu_s(hand) <= c, pi(x) >= max_s mu_s(x), tbar = sum_x pi(x).
    Claim:  sum_s q_s H(mu_s/q_s) >= Q log2(Q/(tbar+c)) - K*m,  K = 1.07.
    We take pi = max_s mu_s (the least allowed) and search for the worst K.
(2) Final inequality after averaging over v, with theta = E Q / m in [1-eps, 1]:
    theta*log2(theta*m/a) - 1.07 >= log2(m/a) - eps*log2(2m) - 1.6  for a >= 1.
(3) Joint convexity of (Q,a) -> Q log2(Q/a), spot check.
(4) The remark W = n/(8 log2 n): eps*log2 W + 1.6 <= 2.1.
"""
import math, random
def H(p):
    return -sum(v*math.log2(v) for v in p if v > 0)
def worst_K(rng, trials):
    worst = -1e9
    for _ in range(trials):
        m = rng.randint(1, 6); ncell = rng.randint(1, 8); c = rng.randint(1, 3)
        mode = rng.randrange(4)
        mu = []
        for s in range(m):
            q = rng.random() if mode != 1 else rng.choice([0.2, 0.37, 0.5, 1.0])
            if mode == 2:
                k = rng.randint(1, ncell); cells = rng.sample(range(ncell), k)
                p = [0.0]*(ncell+1)
                for x in cells: p[x] = 1.0/k
            elif mode == 3:
                p = [rng.random()**4 for _ in range(ncell+1)]
            else:
                p = [rng.random() for _ in range(ncell+1)]
            if rng.random() < 0.5: p[ncell] = 0.0
            t = sum(p)
            if t == 0: p[0] = 1.0; t = 1.0
            mu.append([q*v/t for v in p])
        # enforce sum_s mu_s(x) <= 1 and hand mass <= c by scaling everything down
        scale = 1.0
        for x in range(ncell):
            scale = max(scale, sum(mu[s][x] for s in range(m)))
        scale = max(scale, sum(mu[s][ncell] for s in range(m))/c)
        mu = [[v/scale for v in row] for row in mu]
        qs = [sum(row) for row in mu]
        Q = sum(qs)
        if Q <= 0: continue
        tbar = sum(max(mu[s][x] for s in range(m)) for x in range(ncell))
        lhs = sum(qs[s]*H([v/qs[s] for v in mu[s]]) for s in range(m) if qs[s] > 0)
        rhs0 = Q*math.log2(Q/(tbar+c))
        K = (rhs0 - lhs)/m          # need K <= 1.07
        worst = max(worst, K)
    return worst
def final_ineq():
    bad = 0; margin = 1e9
    for eps_i in range(0, 501):
        eps = eps_i/1000
        for th_i in range(0, 51):
            theta = (1-eps) + eps*th_i/50
            for lm in [0, 0.5, 1, 2, 3, 5, 8, 12, 20, 40]:
                m = 2**lm
                for la in [0, 0.01, 0.5, 1, 2, 3, 5, 8, 12, 20, 40, 60]:
                    a = 2**la
                    lhs = theta*math.log2(theta*m/a) - 1.07
                    rhs = math.log2(m/a) - eps*math.log2(2*m) - 1.6
                    margin = min(margin, lhs-rhs)
                    if lhs < rhs - 1e-12: bad += 1
    return bad, margin
def convexity(rng, trials):
    f = lambda Q, a: Q*math.log2(Q/a) if Q > 0 else 0.0
    bad = 0
    for _ in range(trials):
        Q1, Q2 = rng.random()*10, rng.random()*10
        a1, a2 = 1+rng.random()*50, 1+rng.random()*50
        t = rng.random()
        if f(t*Q1+(1-t)*Q2, t*a1+(1-t)*a2) > t*f(Q1, a1)+(1-t)*f(Q2, a2)+1e-9: bad += 1
    return bad
if __name__ == "__main__":
    rng = random.Random(7)
    print("worst K found (claim K <= 1.07):", round(worst_K(rng, 400000), 4))
    print("final inequality: violations, min margin:", final_ineq())
    print("joint convexity violations:", convexity(rng, 200000))
    w = 0
    for e in range(7, 200):
        n = 2.0**e
        W = n/(8*math.log2(n)); eps = 4*W/n
        w = max(w, eps*math.log2(W)+1.6)
    print("max correction with W = n/(8 log2 n), n = 2^7..2^199:", round(w, 4))
    print("max x log2(1/x):", round(1/(math.e*math.log(2)), 4))
