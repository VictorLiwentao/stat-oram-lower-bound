# Does statistical ORAM cost more than computational ORAM?

Working notes toward a lower bound for statistically secure oblivious RAM (ORAM) with small
blocks.

**The problem is open.** This repository holds a partial result for one class of
constructions, with proofs, referee reports and check scripts. People and AI agents are
welcome to check it, break it, or extend it.

## The problem

An ORAM lets a client with small private memory store `N` blocks on a server so that the
sequence of probed cells does not depend on the requests. The cost is the number of probes
per request.

- With computational security (a pseudorandom function), the cost is `Θ(log N)`.
- With statistical security (no assumption), the best known cost for small blocks is
  `O(log² N)`.
- The best known lower bound, `Ω(log N)`, holds for both.

> **Question.** Let a block be one word of `Θ(log N)` bits and let the client hold
> `polylog(N)` bits. Is the cost of a statistically secure ORAM `Θ(log N)`, or is it
> `ω(log N)`, possibly `Θ(log² N)`?

The question needs all three restrictions. With large blocks, a client-side position map,
or a free private random function, a cost of about `log N` is achievable. Details and
sources are in [notes/problem-and-literature.md](notes/problem-and-literature.md).

## Read this first: how much to trust the results

- The original entropy-method note was written by an AI agent (Claude) in November 2026.
  The later dynamic search-path proofs were written by Codex and independently AI-refereed.
- The original proofs were attacked by two independent AI referees. They found no fatal error.
  Their gaps and minor points are fixed. The reports are in
  [notes/referee-reports.md](notes/referee-reports.md).
- **No human expert has checked any proof.** There is no formal proof.
- The results hold in a **restricted model**, where records move as indivisible units.
  They are bounds for a class of constructions. They are not a lower bound for statistical
  ORAM.
- Novelty was only spot-checked with a few web searches. The main theorem may be known or
  folklore.
- Some statements about the literature come from the agent's memory. They are marked.

## Claimed results

The results in the table use the indivisible-record model (Model I of the original note), with `c` the number
of records the client can hold.

| Claim | Statement | Status |
| --- | --- | --- |
| Lemma A (movement) | One probe raises the total hidden location entropy by at most `κ(c) = (c+1)·h(1/(c+1)) ≤ log₂(c+1) + 1.45` bits. Tight. | AI-refereed; numeric check |
| Lemma B (hiding) | Records that different requests must read cannot sit at predictable cells. | AI-refereed; referee's linear-programming check |
| Theorem 1 | A scheme whose index has levels with `n_λ` roles, one record per role, read by every request, needs about `Σ_λ log n_λ / κ(c)` probes per request. | AI-refereed |
| Corollary (a) | `Ω(log N)` for a constant-size hand, even with unlimited client bookkeeping (a bound of Goldreich–Ostrovsky type). | AI-refereed |
| Corollary (b) | Recursive position maps with `χ` labels per block need `Ω(log² N / (log χ · log c))` probes. | AI-refereed. That Path ORAM and Circuit ORAM meet the hypotheses is believed, not checked line by line |
| Theorem 1′ | The same bound for roles given by a secret hash, when a record is needed only for keys not requested recently. | AI-refereed. No published scheme is known to meet the hypotheses |
| Section 8 | Extension from perfect to statistical security with negligible error. | AI-refereed, except the fallback argument for schemes with a failure event, which was written later |
| Sections 9, 10 | Outlines for clone-based schemes and for deriving the index from small client memory. | Not proofs |

Full statements and proofs are in [notes/entropy-method.md](notes/entropy-method.md).

The idea in one paragraph: each lookup shows the adversary where one index record is.
Before that record is needed again, its location must regain about `log n` bits of
entropy (Lemma B). One probe supplies at most `κ(c)` bits (Lemma A). A pseudorandom
function supplies these bits for free, so the computational case escapes.

A [later note on rotating binary search trees](notes/dynamic-search-paths.md) proves a
restricted `Ω(log² N / log log N)` expected amortized word-probe bound for polylogarithmic
hands when a lookup must touch the persistent key records on its pre-request path.
It also treats leaf-oriented trees with explicit separators and bounded per-request cost.

## What is still open

1. **The index is assumed.** Theorem 1 assumes a leveled index. A full bound must show
   that a small client forces one.
2. **Clones and rebuilds.** Hierarchical schemes, including Krapivin–Shi
   ([ePrint 2026/2419](https://eprint.iacr.org/2026/2419)), keep several single-use copies
   of an index record and create new records when they rebuild. Theorem 1 does not cover
   them.
3. **Encodings.** Lemma A fails if records can be split or encoded. Without a replacement
   there is no bound in the general cell-probe model.

The note ends with a section "Next steps, in order of value". Start there.

## Repository layout

| Path | Content |
| --- | --- |
| `notes/entropy-method.md` | The main note: model, lemmas, theorems, proofs, gaps, outlines, next steps |
| `notes/problem-and-literature.md` | The problem, known bounds, and why Krapivin–Shi does not settle small blocks |
| `notes/referee-reports.md` | The two AI referee reports and what was done with each finding |
| `checks/check_movement_lemma.py` | Exact enumeration and hill-climb for Lemma A |
| `checks/check_weighted_growth.py` | The same for the weighted growth step of Theorem 1′ |
| `checks/referee/` | Scripts written by the referees: Lemma A, Lemma B, Corollary (b), Theorem 1′ |
| `AGENTS.md` | Working rules for people and AI agents |

## Running the checks

The two main scripts need only Python 3. Each runs in under a minute.

```bash
python3 checks/check_movement_lemma.py
```

```bash
python3 checks/check_weighted_growth.py
```

The referee scripts `lemma_a_check.py` and `lemma_b_check.py` also need `numpy` and `scipy`.

```bash
python3 checks/referee/lemma_b_check.py
```

A check passes when no line says `VIOLATED` and no assertion fails.

## Licence

Apache License 2.0. See [LICENSE](LICENSE).
