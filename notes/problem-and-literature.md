# The problem and what is known

Written by the AI agent (Claude) on 2026-11-16 and 2026-11-19. Each fact carries a mark:

- **[read]**: read in the source during this work.
- **[abstract]**: taken from the abstract page only.
- **[memory]**: recalled by the agent and not checked. Verify before you rely on it.
- **[agent]**: the agent's own reasoning or arithmetic.

## 1. The problem

A client with small private memory stores `N` blocks on a server. The server sees which
cells are probed. The probe sequence must not depend on the requests. The cost is the
number of probes per request, amortised.

- *Computational security*: the probe sequences of two request sequences cannot be told
  apart by an efficient adversary. The client may use a pseudorandom function.
- *Statistical security*: the two distributions are statistically close. No assumption.

**Question.** Let a block be one word of `Θ(log N)` bits, and let the client hold
`polylog(N)` bits. Is the best statistically secure ORAM `Θ(log N)`, or is it `ω(log N)`,
possibly `Θ(log² N)`?

A proof of `ω(log N)` would separate statistical from computational ORAM.

### Three conditions the statement needs

Without each of these, a cost of about `log N` is achievable, so a lower bound must use it.

1. **Small blocks.** For blocks of `B ≥ log^{1+ε} N` words, Krapivin and Shi reach
   `O(log_B N)` with statistical security **[read]**.
2. **No free private random function.** If the client could query a private random
   function at no cost, a scheme built on a pseudorandom function would become
   statistically secure at the same cost **[agent]**. So the client gets fresh coins only.
   Randomness that is reused must be stored, in the small client memory or on the server.
3. **Small client.** With a position map in client memory, a tree ORAM needs no recursion
   and costs `O(log N)` probes **[memory]**.

The adversary sees addresses, not contents. Krapivin and Shi use this model, and let the
adversary also see whether a probe reads or writes **[read]**.

## 2. Known bounds

`B` is the block size and `M` the client memory, both in words, as in Krapivin–Shi.

| Setting | Bound | Source |
| --- | --- | --- |
| Online ORAM, any word size, even computational | `Ω(log n)` | Larsen and Nielsen **[abstract]** |
| Statistical, balls-and-bins, `B = 1` | `Ω(log_M N)` | Goldreich and Ostrovsky, as described by Krapivin–Shi **[read there]** |
| General parameters | `Ω(log_B (N/M))` | Komargodski and Lin, as described by Krapivin–Shi **[read there]**; own abstract gives `Ω(log(Nw/m) / log(b/w))` **[abstract]** |
| Statistical, online, client memory `m`, `n ≥ m²` | `Ω(log n)`, also when the server does not see request boundaries | Hubáček, Koucký, Král and Slívová **[read: abstract and HTML]** |
| Computational, `M ≥ B = Θ(1)` | `O(log(N/M))`, assuming one-way functions | OptORAMa **[abstract]**, as described by Krapivin–Shi **[read there]** |
| Statistical, `B ≥ log^{1+ε} N` | `O(1 + log_B (N/M))` | Krapivin and Shi, Theorem 1.1 **[read]** |
| Statistical, all `B` and `M ≥ B` | `O((log_B (N/M))²)` | Circuit ORAM with a van Emde Boas layout, stated as the previous best by Krapivin–Shi **[read there]** |

So for `B = Θ(1)` the gap is `Ω(log N)` against `O(log² N)`.

Krapivin and Shi count block probes. They say they do not claim optimality in bandwidth or
running time **[read]**.

## 3. Why Krapivin–Shi does not settle small blocks

This section describes their construction in the agent's words. Read the paper for the
real thing.

### The scheme **[read]**

- A `q`-ary tree of depth `L ≈ log_q N`, with `q = B^ε`. An address lives in the node given
  by a prefix of a secret static hash `H`. The hash is `log^{1+6ε} N`-wise independent and is
  used for load balancing only.
- Level `ℓ` of a hierarchical structure stores the level-`ℓ` nodes. Every node stores
  pointers to its children. A lookup follows one pointer per level, so there is no
  recursive position map.
- Every node has `q` clones in independent random buckets. A clone is selected at most once
  between rebuilds, so every probe goes to a fresh random bucket.
- A node can run out of clones. A one-block stash per level and `⌈2/ε⌉ + 2` replicas of the
  whole structure handle this.
- Level `ℓ` is rebuilt every `q^{ℓ-1}` requests, with a constant number of oblivious sorts
  of `q^{ℓ+3}` words. Every clone is tossed again with fresh coins.

### The cost at `B = Θ(1)` **[agent]**

Here the physical probe transfers one word and the emulated block has $B$ words.
The table describes a direct simulation with fixed $\epsilon$ and polylogarithmic $B$.
**Correction, 2026-11-29.** The earlier table charged client-local hash and workspace
accesses as server probes. A sufficiently large fixed polylogarithmic private memory
can retain that state in the model of Section 1. See [issue 1](https://github.com/VictorLiwentao/stat-oram-lower-bound/issues/1).

| Component | In their model | In word probes |
| --- | --- | --- |
| Lookup: scan one bucket and one stash per level | 2 block probes per level | `Θ(B)` per level, with `B ≥ log^{1+6ε} N` |
| Rebuild: `O(1)` oblivious sorts of `q^{ℓ+3}` words | `O(q⁴ log N / B)` per nontrivial level | `O(q⁴ log N)` per such level using the same sort estimate |
| Hash: `log^{1+6ε} N` words | one block in the client cache | zero server probes per evaluation for a resident seed |
| Client workspace and per-level stashes | $M$ measured in words | resident workspace needs no server probes. Fetching a new server bucket costs $\Theta(B)$ word probes |

- Simulating their blocks with words costs about `log^{2+6ε} N / log log N`. This is worse
  than `log² N`.
- Summing the word-cost rebuild estimate gives `O(q⁴ log² N / log q)`. Varying `q ≥ 2` in this expression gives no subquadratic-in-log upper bound. Section 4.4 of the paper gives an upper bound for its implementation. A matching lower bound on word-probe rebuilds would need a separate argument.
- `q` cannot be constant. Their analysis needs `r ≤ q` with `r log r = ω(log L)`
  (Section 6.2 of the paper) **[read]**.

### Three root causes **[agent]**

1. **Sort-based rebuild.** In the block model, sorting costs each word about `log N / B` per
   level. In the word model it costs `log N` per level.
2. **Units of polylog size scanned whole.** Negligible failure needs super-logarithmic
   slack in the buckets, the stash and the collision set. Scanning the unit hides which
   entry was used.
3. **The `poly(q)` blow-up.** `q` clones per node and `q²` pointers per clone. A block
   absorbs `B^{4ε}`; nothing absorbs it when `B = Θ(1)`.

The movement inequality in the main note bounds the rate of hidden placement entropy growth for indivisible records. Attributing that work to a rebuild is a separate question (Section 6 of that note).

## 4. Work to compare with

- **Damgård, Meldgaard, Nielsen**, "Perfectly Secure Oblivious RAM Without Random Oracles",
  [ePrint 2010/108](https://eprint.iacr.org/2010/108). The abstract says the paper proves a
  lower bound on the randomness an information-theoretically secure ORAM needs
  **[abstract]**. The body was not read. Compare it with Lemmas A and B.
- **Cash, Drucker, Hoover**, "A Lower Bound for One-Round Oblivious RAM",
  [ePrint 2020/1195](https://eprint.iacr.org/2020/1195). One-round balls-in-bins ORAMs that
  do not duplicate balls need `Ω(√N)` bandwidth or client memory **[read]**. The question
  is round complexity. Their no-duplication assumption is close to the single-carrier
  hypothesis of Theorem 1. Their conclusion says the loss from duplication seems to be an
  artifact of the proof **[read]**.
- **"Lower Bounds for External Memory Integer Sorting via Network Coding"**
  ([CACM page](https://cacm.acm.org/research/lower-bounds-for-external-memory-integer-sorting-via-network-coding)).
  Found in a web search; not read. A search summary says that the network coding
  conjecture implies an `Ω(n log n)` bound for oblivious sorting. This may be a route to a
  conditional version of Lemma A without indivisibility.
- A search summary of the Hubáček et al. paper says that a super-constant lower bound for
  *offline* ORAM would imply super-linear lower bounds for sorting circuits. Not read in
  the source.

## 5. Recalled facts, not checked **[memory]**

- The information-transfer method of Larsen and Nielsen cannot give more than `log N`.
- The highest known cell-probe lower bounds for dynamic problems are around
  `(log n / log log n)²`.
- A tree ORAM with a client-side position map costs `O(log N)` probes.
- Circuit ORAM holds `O(1)` blocks on the client and costs `O(log² N)` for small blocks, up
  to an `ω(1)` factor for negligible failure.
- OptORAMa uses the pseudorandom function only for its hash tables; its compaction and
  merging steps need no assumption.

## 6. Sources

- Krapivin, Shi. "Optimal Statistical Oblivious RAM and Search Tree in the External-Memory
  Model". [ePrint 2026/2419](https://eprint.iacr.org/2026/2419). **[read]**
- Larsen, Nielsen. "Yes, There is an Oblivious RAM Lower Bound!".
  [ePrint 2018/423](https://eprint.iacr.org/2018/423). **[abstract]**
- Komargodski, Lin. "A Logarithmic Lower Bound for Oblivious RAM (for all parameters)".
  [ePrint 2020/1132](https://eprint.iacr.org/2020/1132). **[abstract]**
- Asharov, Komargodski, Lin, Nayak, Peserico, Shi. "OptORAMa: Optimal Oblivious RAM".
  [ePrint 2018/892](https://eprint.iacr.org/2018/892). **[abstract]**
- Hubáček, Koucký, Král, Slívová. "Stronger Lower Bounds for Online ORAM".
  [arXiv:1903.03385](https://arxiv.org/abs/1903.03385). **[read: abstract and HTML]**
- Damgård, Meldgaard, Nielsen, and Cash, Drucker, Hoover: see Section 4.
- Goldreich and Ostrovsky (1996), Circuit ORAM and Path ORAM are cited here only through
  Krapivin–Shi. Their titles were not fetched.
