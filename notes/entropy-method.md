# Statistical ORAM lower bound: the location-entropy method

Working note, 2026-11-16. Not peer reviewed. Novelty only spot-checked (Section 7, Gap 5).

In this note "I" is the AI agent (Claude) that wrote it. No human has checked the proofs.
The referee reports are in [referee-reports.md](referee-reports.md). Background on the problem
is in [problem-and-literature.md](problem-and-literature.md).

## Status

Proved here, in a restricted model (Model I below). The proofs are for perfect security.
Section 8 extends them to statistical security with negligible error.
Two independent automated reviews found no fatal error: one of Sections 1–5, 8 and
Appendix A, one of Appendix B. Their gaps and minor points are fixed in this version.

- **Lemma A (movement).** One probe raises the total hidden location entropy by at most
  $\kappa(c) = (c+1)\,h\!\left(\tfrac{1}{c+1}\right) \le \log_2(c+1) + 1.45$ bits.
- **Lemma B (hiding).** Records that different requests must read cannot sit at predictable cells.
- **Theorem 1.** A scheme with a single-carrier leveled index pays
  $\Omega\!\left(\sum_\lambda \log n_\lambda / \kappa(c)\right)$ probes per request.
  For a recursive position map this is $\Omega(\log^2 N / (\log\chi \cdot \log c))$.
- **Theorem 1′ (Appendix B).** The same bound when the roles come from a secret hash and a
  record is needed only for keys that were not requested recently. No published scheme
  has been shown to satisfy its hypotheses.

Not proved:

- that small client memory forces such an index (Section 7, Gap 1);
- the case of several carriers per role, which is what Krapivin–Shi use (Gap 2);
- anything outside the indivisible-record model (Gap 3).

So this is a lower bound for a class of constructions. It is not yet a lower bound for
statistical ORAM.

## 1. Model I (indivisible records)

- Server memory is an array of cells. A cell holds at most one *record*.
- A record is either the data ball of a key or an index record. Records are indivisible.
- The client holds at most $c$ records (the *hand*). Its private bookkeeping is unlimited.
- A probe at cell $x$ moves the record at $x$ (if any) into the hand. The client may then
  put one record from the hand into $x$. The hand holds at most $c$ records afterwards.
- The client is online: it learns request $\tau$ only after it has finished request $\tau - 1$.
- The adversary sees the probed cells, grouped by request, and nothing else. Let $V$ be this
  view (one list of cells per request) and $y$ the request sequence.
- Security is perfect: $V$ has the same distribution for all $y$ of the same length.
- Throughout, $c \ge 1$.
- $L(\rho)$ is the location of record $\rho$: a cell, or `hand`.
- $h$ is the binary entropy function. All entropies are in bits.

## 2. Lemma A (movement)

Let $\rho_1,\dots,\rho_M$ be distinct records. Put $\Psi = \sum_j H(L(\rho_j) \mid V, y)$.
Then one probe increases $\Psi$ by at most $\kappa(c) = (c+1)\,h(1/(c+1))$.

*Proof.* Fix the view $v$ before the probe and the probed cell $x$. Conditioning on $x$ does
not increase $\Psi$ on average. Let $S$ be the hand together with the record at $x$, so
$|S| \le c+1$. Only records in $S$ change location. Each one ends at $x$ or in the hand.
Let $u_\rho = \Pr[\rho \text{ ends at } x]$ and $w_\rho = \Pr[\rho \text{ ends in the hand}]$,
both for $\rho \in S$. With $\gamma_\rho = u_\rho + w_\rho = \Pr[\rho \in S]$, the entropy of
$L(\rho)$ rises by at most $\gamma_\rho\, h(u_\rho/\gamma_\rho) = g(u_\rho, w_\rho)$, where
$g(u,w) = (u+w)\,h(u/(u+w))$. One record ends at $x$ and at most $c$ end in the hand, so
$\sum_\rho u_\rho \le 1$ and $\sum_\rho w_\rho \le c$. The function $g$ is concave and
homogeneous, hence superadditive, and it increases in both arguments. So
$\sum_\rho g(u_\rho, w_\rho) \le g(1, c) = (c+1)\,h(1/(c+1))$. $\qquad\blacksquare$

Below, $f(b,\gamma) = \gamma\,h(b/\gamma)$ denotes the same split term written in the variables
$b = u$ and $\gamma = u + w$.

The bound is tight: let the adversary know the arrangement and let the client write back a
uniformly random record of $S$.

*Block version.* If a cell holds $b$ records and the hand holds $M$, the same proof gives
at most $g(b, M) = (M+b)\,h(b/(M+b)) \le b \log_2(e(M+b)/b)$ bits per probe.

## 3. Lemma B (hiding)

Fix a time $\tau$ and a view prefix $v$. Let $j = 1,\dots,m$ be candidate next requests.
Suppose request $j$ must read a record $\rho_j$, and the $\rho_j$ are pairwise distinct.
Let $\bar t(v)$ be the expected number of probes of the next request. Then

$$\sum_{j=1}^m 2^{-H_2(L(\rho_j) \mid v)} \;\le\; \bar t(v) + c,
\qquad\text{so}\qquad
\frac1m \sum_j H(L(\rho_j) \mid v) \;\ge\; \log_2 \frac{m}{\bar t(v) + c}.$$

Here $H_2$ is collision entropy.

*Proof.* Let $\mu_j(x) = \Pr[L(\rho_j) = x \mid v]$ and let $P_j$ be the probe set if the next
request is $j$. To read $\rho_j$ the client must probe its cell, so
$\mu_j(x) \le \Pr[x \in P_j \mid v]$ for every cell $x$.
By perfect security, $\pi(x) = \Pr[x \in P_j \mid v]$ does not depend on $j$.
A cell holds one record, so $\sum_j \mu_j(x) \le 1$. Hence

$$\sum_j \sum_{x} \mu_j(x)^2 \le \sum_x \pi(x) \sum_j \mu_j(x) \le \sum_x \pi(x) \le \bar t(v).$$

The last sum counts distinct cells; repeated probes can make the final inequality strict
(the previous display used equality; see [issue 1](https://github.com/VictorLiwentao/stat-oram-lower-bound/issues/1)).
The location `hand` adds at most $c$ to the left side. Jensen gives the second form, and
Shannon entropy is at least collision entropy. $\qquad\blacksquare$

*Consequence.* At most $(\bar t(v) + c)\,2^u$ of the records $\rho_j$ have
$H_2(L(\rho_j) \mid v) \le u$. So few necessary records can sit at predictable cells.

## 4. Theorem 1 (single-carrier leveled index)

**Hypotheses.** There are levels $\lambda$. Level $\lambda$ has $n_\lambda$ *roles*.

1. *Single carrier.* At any time exactly one record carries each role, and a record carries
   at most one role over all levels together. The carrier of a role may change only while
   the old and the new carrier are both in the hand.
2. *Necessity.* A request for key $k$ must read the carrier of role $g_\lambda(k)$ at every
   level $\lambda$. The map $g_\lambda$ is fixed.
3. *Distinctness.* The request sequence $y$ is such that any $W_\lambda$ consecutive requests
   use pairwise distinct roles at level $\lambda$.

Let $\bar t$ be the average number of probes per request. Then

$$\bar t \;\ge\; \frac{1}{\kappa(c)} \sum_{\lambda} \log_2 \frac{W_\lambda}{2\,(\bar t + c)(\bar t + 1)} ,$$

where the sum is over any set of levels (drop the levels with a negative term).

*Proof.* Fix a level. For a request at time $s$ let $h_s(\tau)$ be the entropy, given $(V, y)$
at time $\tau \ge s$, of the location of the carrier of the role used at time $s$.

- *Entry.* Just after request $s$ the carrier is in a probed cell or in the hand.
  So $h_s(s) \le \log_2(t_s + 1)$, where $t_s$ is the number of probes of request $s$.
- *Maturity.* At time $\tau$ take as candidates the repeats of the requests
  $s \in [\tau - W, \tau - W/2)$. By distinctness their carriers are distinct. Lemma B gives
  $\frac{2}{W}\sum_s h_s(\tau - 1) \ge \log_2 \frac{W/2}{\bar t_\tau + c}$.
- *Growth.* A term $h_s$ can grow only through the split terms of Lemma A. By distinctness,
  the terms that are alive at one probe belong to distinct records, over all levels together.
  So one probe adds at most $\kappa(c)$ to the sum of all live terms of all levels.

Each $s$ is a candidate for $W/2$ values of $\tau$. Sum the maturity bound over $\tau$ and
subtract the entry values. The total growth of the level-$\lambda$ terms over $T$ requests is at
least $T\,[\log_2(W_\lambda / (2(\bar t + c))) - \log_2(\bar t + 1)]$, by Jensen.
The total growth over all levels is at most $\kappa(c)\, T\, \bar t$. $\qquad\blacksquare$

*Remark (secret roles).* If the roles are secret, as with a hash, hypothesis 3 cannot be
arranged in advance. Appendix B handles this case, and also schemes in which a record is
needed only for keys that were not requested recently.

## 5. Corollaries

**(a) $\Omega(\log N)$ for a constant-size hand with unlimited client bookkeeping.** Take one level: the data balls,
$n = N$, read requests in cyclic order, $W = N$. Then
$\bar t \ge \log_2\!\big(N / (2(\bar t + c)(\bar t + 1))\big) / \kappa(c)$.
This is a bound of Goldreich–Ostrovsky type for schemes that do not duplicate balls. It is
slightly weaker than their counting bound, and it is empty for $c \ge N/2$.
The earlier heading omitted the dependence on hand size. For $c=\log^2 N$ and polylogarithmic
$\bar t$, the displayed right-hand side has order $\log N/\log\log N$. See [issue 1](https://github.com/VictorLiwentao/stat-oram-lower-bound/issues/1).

**(b) Recursive position maps.** Let level $r$ have $n_r = N/\chi^r$ position-map blocks.
Each block is one indivisible record, and every request reads its block at every level.
Path ORAM and Circuit ORAM with recursion have this form.
Take $N = \chi^D$ and let the level-$r$ group of key $k$ be $\lfloor k/\chi^r \rfloor$. Request
the keys in base-$\chi$ digit-reversal order, cyclically. Then any $n_r$ consecutive
requests lie in distinct level-$r$ groups, for all $r$ at once. (The plain order
$0, 1, 2, \dots$ does not have this property.) So $W_r = n_r$, and for
$\log \bar t = o(\log N)$ and $\log c = o(\log N)$

$$\bar t \;\ge\; (1 - o(1))\, \frac{\log_2^2 N}{2\,\kappa(c)\,\log_2 \chi}.$$

With $\chi = O(1)$ and $c = O(1)$ this is $\Omega(\log^2 N)$. With $c = \mathrm{polylog}\,N$ it
is $\Omega(\log^2 N / \log\log N)$. Circuit ORAM has $c = O(1)$ and costs $O(\log^2 N)$ up to
an $\omega(1)$ factor for negligible failure (from memory, not re-checked). So the bound is
nearly tight for this class. Probes are counted with one record per cell. This is the
small-block regime.

Two cautions. First, the $(1 - o(1))$ converges slowly: with $\bar t = \log^2 N$ the sum is
about 1% of the leading term at $N = 2^{20}$ and 46% at $N = 2^{80}$. The exact inequality of
Theorem 1 should be used for concrete numbers. Second, the hypotheses must hold with
probability 1. Path ORAM and Circuit ORAM fail with small probability by stash overflow,
which breaks the hand bound or correctness. Section 8 handles this with a fallback (a
linear scan after an overflow). For Path ORAM $c$ must include the path buffer, so
$c = \Theta(\log N)$ plus the stash.

**(c) Large blocks (consistency check, not a theorem).** With $b$ records per cell and
$M \ge b$ in the hand, the denominator becomes $\Theta(b \log(M/b + 1))$. For
$b \ge \log^{1+\epsilon} N$ the bound drops below $\log_b N$. This agrees with Krapivin–Shi
(ePrint 2026/2419), who reach $O(\log_B N)$ in that range. The bound has the shape
$\log_B N \cdot \log N / B$, which is their rebuild term up to $B^{O(\epsilon)}$.
Theorem 1 does not apply to their scheme as stated, because of Gap 2.

## 6. What this says about the rebuild question

**Correction, 2026-11-29.** The previous version concluded that a level of a single-carrier
pointer index cannot be rebuilt in $O(n)$ word probes. Theorem 1 bounds total probes. Its
hypotheses do not assign probes to a rebuild, and location entropy can grow during lookups
or background work. Deriving a cost for the rebuild itself would require an upper bound on
the contribution of those other probes. See [issue 1](https://github.com/VictorLiwentao/stat-oram-lower-bound/issues/1).

A computational scheme avoids this cost because the PRF supplies fresh locations for free.
It has no index records to hide.

## 7. Gaps

1. **Index chain.** Theorem 1 assumes the index. With unlimited client bookkeeping a
   statistical ORAM with $O(\log N)$ probes exists (a tree ORAM with a client-side position
   map). So a full lower bound must show that a small client forces necessary index records
   at $\Omega(\log N / \log\log N)$ scales. Section 10 gives a plan.
2. **Several carriers and rebuilds.** Krapivin–Shi keep $q$ single-use clones of every node,
   and their rebuilds create new node records. A used clone is not re-hidden; a prepared
   one takes over. The entry bound of Theorem 1 then fails, because the next clone was
   hidden earlier. Section 9 gives an outline that covers clones when the roles are public.
   For secret roles one step is missing. So no hierarchical scheme is covered yet.
3. **Encodings.** Lemma A fails if records can be split or encoded. Lemma B has an analogue
   in the cell-probe model. Let $m$ be the client memory in bits, $w$ the cell size, and
   $r$ the block size. Let every key hold uniformly random data. Then for every fixed set
   $S$ of cells,
   $\Pr[\text{the next request probes only inside } S \mid v] \le (m + |S|\,w + 2r)/(rN)$.
   Reason: the client memory and the contents of $S$ determine the data of every key that
   can be served from $S$, and the data are uniform given the view. No analogue of Lemma A
   is known. This is the main obstacle to an unconditional bound.
   A possible route is a conditional bound. Lower bounds for oblivious sorting without the
   indivisibility assumption have been derived from the network coding conjecture
   ("Lower Bounds for External Memory Integer Sorting via Network Coding", found in a web
   search and not read). Lemma A is a statement of the same kind: coding should not hide
   more locations per probe than moving records does.
4. **Statistical security.** Handled in Section 8, for negligible $\delta$.
5. **Novelty.** Five web searches found no super-logarithmic bound for statistical ORAM and
   no lower bound for recursive position maps. Two papers should still be compared:
   - Damgård–Meldgaard–Nielsen (TCC 2011) prove a lower bound on randomness. I could not
     read the body.
   - Cash–Drucker–Hoover (TCC 2020) bound one-round balls-in-bins ORAMs that do not
     duplicate balls. Their question is round complexity, not this one. Their
     no-duplication assumption is the analogue of the single-carrier hypothesis here, and
     they also expect the duplication loss to be an artifact.

## 8. Statistical security

Suppose the views of any two request sequences are within total variation distance
$\delta$, and a request makes at most $t_{\max}$ probes. The sequences in the proof have
length $T \gg \max_\lambda W_\lambda$, so $\delta$ is the distance for sequences of that length.
Necessity and the hand bound must still hold with probability 1.

*Lemma B.* Let $\pi_j(x) = \Pr[x \in P_j \mid v]$ and $\bar\pi = \frac1m\sum_j \pi_j$. Then

$$\sum_j\sum_x \mu_j(x)^2 \le \sum_j\sum_x \mu_j(x)\,\pi_j(x)
\le \sum_x \bar\pi(x) + \sum_j \max_x |\pi_j(x) - \bar\pi(x)| .$$

Here $\sum_x \bar\pi(x)$ is the expected number of distinct cells averaged over the candidates,
bounded by their average expected probe count $\bar t(v)$. The last sum is at most $\sum_j \mathrm{TV}(P_j \mid v,\ \bar P \mid v)$. The prefix
$v$ has the same law under all candidates, so the expected distance of the conditional
laws equals the distance of the joint laws. Hence its expectation over $v$ is at most
$m\delta$. So Lemma B holds with $\bar t(v) + c$ replaced by $\bar t(v) + c + \varepsilon(v)$,
where $\mathbb{E}\,\varepsilon \le m\delta$.

*Theorem 1.* The expected probe count of a candidate differs from that of the actual
request by at most $\delta\, t_{\max}$. So the theorem holds with $\bar t + c$ replaced by
$\bar t + c + \delta\,(W_\lambda/2 + t_{\max})$. For $\delta \le N^{-\omega(1)}$ and
$t_{\max} \le \mathrm{poly}(N)$ nothing changes.

*Schemes with a failure event.* Let a scheme $\mathcal S$ satisfy the hypotheses except on a
failure event $F$, such as a stash overflow, with $\Pr[F] \le \delta_F$ over a sequence of
length $T$. Define $\mathcal S'$: run $\mathcal S$, and at the first moment the hand would exceed $c$
(or a request could not be served), switch for good to a linear scan of all cells for
every request. A scan reads every record, so necessity holds, and it needs one record in
the hand at a time. Then:

- $\mathcal S'$ satisfies the hypotheses with probability 1;
- the views of $\mathcal S'$ and $\mathcal S$ differ only on $F$, so $\mathcal S'$ is secure with distance
  $\delta + 2\delta_F$;
- $t_{\max}$ is the number of cells, and the average cost rises by at most $\delta_F\, t_{\max}$.

So Theorem 1 holds for $\mathcal S$ up to these negligible terms. For Path ORAM the hand is the
stash plus the path buffer. For Circuit ORAM the stash can be kept on the server and
scanned, so $c = O(1)$. I have not checked the details of either scheme against the
hypotheses beyond this.

## 9. Outline for several carriers (Gap 2). Not a proof.

Setting: a role has several carriers (clones). A clone is made by duplicating a clone of the
same role while both are in the hand. All clones of a role descend from one record. A request
reads one clone of its role.

The entry bound of Theorem 1 fails here, so the outline counts *touches*. A probe touches the
records in $S$, at most $c+1$ of them.

1. *Reachable sets.* Fix a cell $x'$ seen at time $s$ and a bound $K$. Follow the record that
   was at $x'$ back in time, across one duplication, and forward to time $\tau$. If this path
   has at most $K$ touches, its end cell lies in a set $\Lambda_K$ that the view determines,
   and $|\Lambda_K| \le (K+1)\,4^{K+1}$. Reason: only a touch offers a choice, and each touch
   offers two.
2. *Far apart.* By Lemma B, all but a $(\bar t + c)/\theta^2 n_\lambda$ fraction of the
   candidates have $\max_x \mu_j(x) \le \theta$. For such a candidate, the clone it would read
   now is more than $K$ touches away from the clone it read before, except with probability
   $t\,(K+1)\,4^{K+1}\theta$. Take $\theta = n_\lambda^{-1/4}$ and
   $K = \tfrac{1}{16}\log_2 n_\lambda$.
3. *Packing.* If the clones used in one family tree are pairwise more than $K$ touches apart,
   the balls of radius $K/2$ around them are disjoint. Then the tree has at least $K/2$
   touches per used clone, and a probe supplies at most $c+1$ touches.

Open point: step 2 compares two clones read by the *same key*. Step 3 needs clones read by
*different keys of one role* to be far apart too. This holds when the roles are public,
because any key of the role is then a candidate. Krapivin–Shi use secret roles (hash
prefixes). There the adversary does not know which keys share a role, and I have no proof
that their clones must be far apart. I expect it, because clones that sit close together
reveal which keys collide, and repeated requests can then be linked.

A possible way to close the open point, not checked. Counting alone is too weak: a cell
lies in at most $(K+1)K\,4^{K+1}$ reachable sets, so a clone is close to at most that many
others, and groups of that size would defeat the packing. Security should exclude such
groups. Suppose clones read by different keys of one role were often close enough for the
adversary to notice. Request the same keys in several rounds and join the noticed links of
all rounds. With repeated keys the joined components stay inside roles, so they have at
most $N/n_\lambda$ keys. With fresh keys in every round the links of different rounds are
unrelated, and the join has a giant component. The adversary could tell the two cases
apart. So noticeable closeness between different keys of a role must be rare, as if the
roles were public. False links between keys of different roles need to be handled.

Expected result: $\bar t = \Omega(\sum_\lambda \log n_\lambda / c)$ for clone-based schemes.
That is $\Omega(\log^2 N / \log q)$ for the Krapivin–Shi structure at $B = \Theta(1)$.

## 10. Plan for the index chain (Gap 1). Not a proof.

Add a *pointer rule* to Model I. The client has no private memory except the hand and
$O(w)$ bits. A probe address is either a function of the public transcript and fresh coins,
or a pointer stored in a record in the hand. A record stores at most $f$ pointers and $O(w)$
further bits. No pointer is duplicated.

1. *Reach.* A pointer followed by at most $t$ public probes reaches at most $t$ cells for
   certain. So one record serves at most $g = f\,t$ records one step below it.
2. *Forest.* The pointers form a forest with at most $\bar t$ public roots. For each scale
   $g^i$ a key has a lowest ancestor with at least $g^i$ balls below it. There are at least
   $N/g^{i+1}$ such records.
3. *Necessity.* Lemma B hides the balls. A hidden record can be reached only through its
   parent, except with small probability. Induct up the chain: every ancestor below scale
   $N/\mathrm{poly}(\bar t)$ is necessary, so it is hidden too.
4. *Routing forces static roles.* At a record, the client must choose the child for key $k$
   from $k$ and $O(w)$ bits. A record at scale $g^i$ cannot list the keys below it. So the
   keys below each child are given by a function from a family of size $2^{O(w)}$, such as
   a prefix of the key or a prefix of a hash of the key. Then the role of a key at each
   level is a fixed map $g_\lambda$, public or secret. This is hypothesis 2 of Theorem 1.
   Clustering keys by recency, or re-attaching a ball at a random place, is not possible
   above the lowest level.
5. *Conclusion.* With single carriers, Theorem 1 and the remark on secret roles give the
   bound with $n_i = N/g^{i+1}$.

Expected result: $\Omega(\log^2 N / (\log(f\,\bar t) \cdot \log c))$, which is
$\Omega(\log^2 N / \log\log N)$ for polylog $\bar t$.

Open points:

- A record may change its routing function. This restructures the subtree below it.
  For a search tree over a fixed order of the keys (or of their hashes) this looks harmless:
  a rotation keeps both nodes in the hand, which hypothesis 1 allows. A record whose level
  changes lies on the path of the current request, so it was just read; this should add
  only $O(\log \bar t)$ per level. Recent keys cannot be gathered under one node, because
  a node covers an interval of at most $g^i$ keys and random keys are far apart in the order.
- Regions may overlap, as the paths of a tree ORAM do. Tree ORAMs are covered by Theorem 1
  directly, since their roles are public.
- Several carriers per role (Section 9).

**Target statement (Theorem 2, not yet proved).** Work in Model I. Suppose that at every
time the index is a search tree over the keys in a fixed public order:

- the leaves are the data balls in key order, and a record has at most $f$ children;
- a record covers the interval of keys below it, and a request for $k$ reads every record
  whose interval contains $k$;
- the tree changes only by rewriting records that are in the hand, and a record becomes a
  new ancestor of a key only if it is in the hand or was read since the current request
  began.

Then $\bar t = \Omega(\log^2 N / (\log(f\,\bar t) \cdot \kappa(c)))$, up to
$\log\log$ factors.

Proof plan.

1. *Scales.* Put $g = f\,\bar t\,a$ with $a = \log^2 N$. For a key and a scale $g^i$ take the
   lowest record on its path that covers more than $g^{i-1}$ keys. The tree may be
   unbalanced, so this record can be large. But a record of popularity $p$ (the fraction of
   keys below it) adds $p$ to the average path length, so at most $\bar t\,N/S$ records
   cover more than $S$ keys. Hence for all but a $1/a$ fraction of the keys the chosen
   record covers at most $g^i$ keys. So each request reads one record at each of about
   $\log_g N$ scales, and there are at least $N/(2g^i)$ distinct records at scale $i$.
2. *Candidates.* The order is public, so the adversary can request the neighbour $k \pm 1$
   of an earlier key $k$. The neighbour lies under the same scale-$i$ record unless $k$ is
   at the end of its interval.
3. *Distinctness.* Request the keys in bit-reversal order. Then requests that are close in
   time are far apart in the key order, so they lie under distinct scale-$i$ records,
   whatever the tree looks like.
4. *Carrier changes.* It remains to show that restructuring cannot give a term entropy for
   free. The new carrier was just read, and a hidden reassignment of roles has to pass
   through the hand, where Lemma A bounds it. This step is not worked out.

The rest is the proof of Theorem 1.

The later [dynamic search-path note](dynamic-search-paths.md) handles rotating binary
trees with persistent records at the comparison nodes. It also gives a cost-moment bound
for leaf-oriented trees with explicit, rewritable separators. The general target above
allows other representations.

## Next steps, in order of value

1. Prove the target statement of Section 10 (search-tree index over a public order). The
   open part is step 4: a change of carrier must not give a term entropy for free. The
   same lemma is what a rebuild that creates new records needs (Gap 2).
   Caution: location entropy can be inherited. A record that is created next to an old,
   well-hidden record is itself hidden at no cost. Hypothesis 1 excludes this. A general
   proof must instead charge the cost of telling the parent where the new record is: the
   new address is born in the hand, and the hand holds only $c$ items. This looks like
   Lemma A applied to pointers instead of records.
   Sketch, not checked: assume every record has exactly one pointer to it. For a key and a
   depth $i$, track the record that holds the pointer to the record at depth $i-1$ on the
   key's chain. When the target is placed in a new cell, its new address is born in the
   hand, and it can be stored only into a record that is in the hand. So a term grows only
   through the split terms of its holder and of the target. Each record is then charged at
   most twice, and one probe adds at most $2\kappa(c)$. This would replace hypothesis 1 for
   schemes with unique pointers. It does not cover clones, where pointers are duplicated.
2. Write the clone argument of Section 9 for public roles in full. Then decide the
   secret-role case: prove that clones read by different keys of one role must be far
   apart, or find a scheme that keeps them close securely.
3. Read Damgård–Meldgaard–Nielsen (TCC 2011) and compare their randomness bound with
   Lemma A and Lemma B. Ask an ORAM expert whether Corollary (b) is known.
4. Check Path ORAM and Circuit ORAM against the hypotheses of Theorem 1 line by line,
   using the fallback of Section 8.
5. Look for a version of Lemma A that survives encodings, possibly under the network
   coding conjecture (Gap 3). Without it there is no unconditional bound.

## 11. Numerical check

`checks/check_movement_lemma.py` enumerates small systems exactly. A hill-climb over priors, probe
rules, and write-back rules reaches $\kappa(c)$ and never exceeds it:
$2.0000$ for $c=1$, $2.7549$ for $c=2$, $3.2451$ for $c=3$.
`checks/check_weighted_growth.py` does the same for the weighted growth step of Appendix B, with a
shared carrier in the collision case; the maximum found is $1.9999$ for $c = 1$.
The referees wrote their own scripts, in `checks/referee/`. They test Lemma A with a
different optimiser, Lemma B by linear programming, the request order of Corollary (b),
and the growth and maturity steps of Appendix B. The summation in Theorem 1 was checked
by hand only.

## Appendix A. Detailed proof of Theorem 1

**Setup.** Requests are numbered $1,\dots,T$. Time $\tau$ means just after request $\tau$, and
$V_\tau$ is the view up to then. The sequence $y$ is fixed, so it is omitted. Fix a level
$\lambda$ and write $W = W_\lambda$ (even) and $r_s = g_\lambda(k_s)$. Let $C_s(\tau)$ be the
location at time $\tau$ of the carrier of role $r_s$, and $h_s(\tau) = H(C_s(\tau) \mid V_\tau)$.
Let $t_\tau$ be the number of probes of request $\tau$ and $\bar t_\tau = \mathbb{E}\,t_\tau$.

**Claim 1 (entry).** $h_s(s) \le \mathbb{E}\log_2(t_s + 1) \le \log_2(\bar t_s + 1)$.

*Proof.* By necessity the carrier is picked up during request $s$. After that it is in the
hand or in a cell probed later in request $s$. A record that takes over the role is in the
hand at that moment. So $C_s(s)$ is `hand` or one of the $t_s$ cells probed in request $s$,
and these cells are part of $V_s$.

**Claim 2 (maturity).** Let $I_\tau = \{\tau - W, \dots, \tau - W/2 - 1\}$. For $\tau > W$,

$$\sum_{s \in I_\tau} h_s(\tau - 1) \;\ge\; \frac W2 \log_2 \frac{W/2}{\bar t_\tau + c}.$$

*Proof.* Apply Lemma B at time $\tau - 1$. The candidates are "the next request is $k_s$" for
$s \in I_\tau$. Candidate $s$ must read the carrier of $r_s$, by necessity. The requests in
$I_\tau$ are consecutive and fewer than $W$, so their roles are distinct, and so are the
carriers. For every $v$, Lemma B gives the bound with $\bar t(v) = \mathbb{E}[t_\tau \mid v]$.
By perfect security $\bar t(v)$ is the same for every candidate and for the actual request.
Average over $v$ and use that $-\log$ is convex.

**Claim 3 (growth).** Let $\sigma_p(s) = \gamma\,h(b/\gamma)$ be the split term of Lemma A for
the carrier of $r_s$ at probe $p$, and let $G_s(a, b]$ be the expected sum of $\sigma_p(s)$
over the probes of requests $a+1,\dots,b$. Then for $s < \tau \le s + W$:

1. $h_s(\tau) \le h_s(s) + G_s(s, \tau]$.
2. For every probe $p$, in request $\tau'$ say,
   $\sum_\lambda \sum_{s = \tau' - W_\lambda}^{\tau' - 1} \sigma_p(s) \le \kappa(c)$.

*Proof.* (1) For one probe, $H(C' \mid v, x) \le H(C \mid v, x) + \sigma_p$, and conditioning on
$x$ does not increase the entropy on average. A change of carrier happens in the hand and
does not change the location. (2) The terms in the sum belong to distinct records: within
a level because the requests $\tau' - W_\lambda, \dots, \tau' - 1$ are $W_\lambda$ consecutive
requests, and across levels because a record carries one role. For distinct records
$\sum \gamma \le c + 1$ and $\sum b \le 1$, so superadditivity applies as in Lemma A.

**Summation.** Sum Claim 2 over $\tau = W + 1, \dots, T$. Each $s$ lies in $I_\tau$ for exactly
$W/2$ values of $\tau$, and for these $s + W/2 \le \tau - 1 \le s + W - 1$. By Claims 1 and 3,
$h_s(\tau - 1) \le \log_2(\bar t_s + 1) + G_s(s, s + W]$. Hence

$$\frac W2 \sum_s \Big[\log_2(\bar t_s + 1) + G^\lambda_s(s, s + W]\Big]
\;\ge\; \frac W2 \sum_{\tau > W} \log_2 \frac{W/2}{\bar t_\tau + c}.$$

Let $\bar t$ be the average of the $\bar t_\tau$. Since $\log$ is concave,

$$\sum_s G^\lambda_s(s, s + W] \;\ge\; (T - W)\,\log_2\frac{W}{2(\bar t + c)} - T \log_2(\bar t + 1) - o(T).$$

Sum over the levels. By Claim 3 (2) the left side is at most $\kappa(c)$ times the expected
number of probes, which is $\kappa(c)\,T\,\bar t$. Divide by $T$ and let $T \to \infty$.
$\qquad\blacksquare$

## Appendix B. Theorem 1′: secret roles, and necessity for old keys only

This covers a hash-based index with one carrier per node. A second independent automated
review found no error in the proof. It found that the *Use* paragraph claimed too much;
that paragraph is corrected below.

**Hypotheses.** Hypothesis 1 of Theorem 1, and:

- *Secret roles.* The maps $g_\lambda$ are chosen at time 0 and may be secret. Two distinct
  keys get the same level-$\lambda$ role with probability at most $2/n_\lambda$.
- *Necessity for old keys.* A request for $k$ must read the carrier of $g_\lambda(k)$ if $k$ was
  not requested during the previous $A_\lambda$ requests.
- The sequence $y$ runs cyclically through all $N$ keys, and $2A_\lambda \le W_\lambda \le N/2$.

Put $\varepsilon_\lambda = 4W_\lambda/n_\lambda$. Then

$$\kappa(c)\,\bar t \;\ge\; \sum_\lambda \left[\log_2 \frac{W_\lambda}{2(\bar t + c)(\bar t + 1)}
 - \varepsilon_\lambda \log_2 W_\lambda - 1.6\right].$$

Here $W_\lambda$ is an even integer. With $W_\lambda \approx n_\lambda/(8\log_2 n_\lambda)$ and
$n_\lambda \ge 128$ the correction is at most $2.1$ per level, and the leading term loses
$\log_2(8\log_2 n_\lambda)$. The proof gives the constant $1.1$ in place of $1.6$.

*Proof.* Fix a level. Call request $s$ *clean* if no other request in $[s-W, s+W]$ has the
same role. Let $U_s$ be the indicator. It depends only on the maps $g_\lambda$, so it is fixed
at time 0. No other request in the window has the key $k_s$, so
$\Pr[U_s = 0] \le 2W \cdot 2/n_\lambda$.
Every request is old enough, because a key recurs after $N \ge 2W \ge A_\lambda$ requests.

Use the weighted terms
$h^\circ_s(\tau) = \mathbb{E}\big[\Pr[U_s = 1 \mid V_\tau]\; H(C_s(\tau) \mid V_\tau, U_s = 1)\big]$.

- *Entry.* On $U_s = 1$ the carrier is read during request $s$. So
  $h^\circ_s(s) \le \log_2(\bar t_s + 1)$.
- *Growth.* Fix the view $v$ before a probe and the probed cell $x$. For each term apply
  the one-record split inequality of Claim 3 (1) under the law conditioned on $U_s = 1$.
  Let $\gamma^\circ_s = \Pr[C_s \in S,\ U_s = 1 \mid v, x]$ and
  $b^\circ_s = \Pr[C_s \text{ ends at } x,\ U_s = 1 \mid v, x]$. The weighted split term of $s$
  is $f(b^\circ_s, \gamma^\circ_s)$, because $f$ is homogeneous. Now sum under the unconditioned
  law. Clean requests that are alive together have distinct roles, hence distinct
  carriers, so in every hidden state at most $c + 1$ live clean terms have their carrier
  in $S$, and at most one ends at $x$. So $\sum_s \gamma^\circ_s \le c+1$ and
  $\sum_s b^\circ_s \le 1$, and one probe adds at most $\kappa(c)$ to the sum of all live
  weighted terms.
- *Maturity.* Let $\mu^\circ_s(x) = \Pr[C_s = x,\ U_s = 1 \mid v]$ for the candidates $s \in I_\tau$.
  A candidate is old enough, since $\tau - s > W/2 \ge A_\lambda$. As in Lemma B,
  $\mu^\circ_s(x) \le \pi(x)$ and $\sum_s \mu^\circ_s(x) \le 1$, so
  $\sum_s \sigma_s \le \bar t(v) + c$ with $\sigma_s = \sum_x \mu^\circ_s(x)^2$.
  Let $q_s = \Pr[U_s = 1 \mid v]$. Then
  $H(C_s \mid v, U_s = 1) \ge 2\log_2 q_s - \log_2 \sigma_s
  = \log_2(q_s/\sigma_s) + \log_2 q_s$. Put $Q = \sum_s q_s$. Jensen with weights $q_s/Q$
  gives $\sum_s q_s \log_2(q_s/\sigma_s) \ge Q \log_2(Q/\sum_s \sigma_s)$, and
  $q \log_2 q \ge -0.531$. Hence
  $$\sum_s q_s\, H(C_s \mid v, U_s = 1) \;\ge\; Q \log_2 \frac{Q}{\bar t(v) + c} - 0.531\,\frac W2 .$$
  The map $(Q, a) \mapsto Q \log_2(Q/a)$ is jointly convex. So the average over $v$ of the
  first term is at least $\bar Q \log_2(\bar Q/(\bar t_\tau + c))$ with
  $\bar Q = \mathbb{E}\,Q = \theta\, W/2$ and $\theta \ge 1 - \varepsilon_\lambda$. Since
  $\bar t_\tau + c \ge 1$ and $\theta \log_2 \theta \ge -0.531$, this is at least
  $\frac W2 \big[\log_2 \frac{W/2}{\bar t_\tau + c} - \varepsilon_\lambda \log_2 W - 0.54\big]$.
  Together the maturity bound is
  $\frac W2 \big[\log_2 \frac{W/2}{\bar t_\tau + c} - \varepsilon_\lambda \log_2 W - 1.1\big]$.

The summation is the same as in Appendix A. $\qquad\blacksquare$

*Use.* The theorem applies to an index that is a trie over a secret hash, with one record
per node that is re-hidden after each use, under two design assumptions:

- *Persistence.* The hash and the node records are fixed for the whole run. A rebuild that
  draws a new hash or creates new node records breaks hypothesis 1 and the entry step.
- *Full depth.* The search for a key that is old enough reads the node of $g_\lambda(k)$ at
  every level, with probability 1, also when the key is stored deeper or the node is empty.

A standard hierarchical design rebuilds its levels, so it does not satisfy the first
assumption as it stands. I have not shown that any published scheme satisfies both.
If they hold with $A_\lambda \approx n_\lambda/q$, take $W_\lambda = 2A_\lambda$. Then
$\varepsilon_\lambda = 8/q$, and the bound is $(1 - 8/q)\log_2 W_\lambda - O(\log \bar t)$ per level for
every $q > 8$. That is $\Omega(\log^2 N / (\log q \cdot \kappa(c)))$ for $q \ge 16$.
