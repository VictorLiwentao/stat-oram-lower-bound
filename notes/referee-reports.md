# Referee reports

Two AI referees (Claude subagents) attacked the note on 2026-11-16. Each got the text of
the note and was told to assume an error exists and to find it. Neither was given the
author's reasoning. The reports are reproduced below; local file paths are replaced by the
paths in this repository.

The referees are AI agents. Their reports are evidence, not a human review.

## Review of joint setup traces and the two-list allocator

An independent AI referee read the [joint-trace audit](joint-trace-packing-audit.md) and the construction it analyzes. The referee found no fatal error in the setup coupling, the distinguishing examples or the cost bound for the literal router. They checked that copy and token identities can be matched independently, since each workload fills its own pointers and all private values can differ while the traces agree. The proposed affine shortcut exposes evaluations of the same affine function on a hot page. The referee also supplied the support-counting extension for independent short seeds.

For the two-list allocator, the referee checked the prefix bound on the number of real allocations, dummy capacity, independence of list and copy placement, the terminal sentinel and the cost at the proposed width. Their own enumeration of 81 page sequences and 720 slot permutations gave identical address histograms for the five induced schedules. They spotted an ambiguity in the initial draft's cost for general widths. The revised note states the cost of preparing tables and lists separately and includes scalar initialization and online paths in the full-epoch bound. The note also specifies the number of fresh pages needed by the affine example and the ideal extraction schedule on an oversized stash.

This review does not certify the imported stash theorem, a production implementation, adaptive-input privacy or novelty. The counts are finite evidence.

## Review of the growing-packing construction

Two independent AI referees received the full [submitted proof](packed-label-routing.md) on November 29, 2026. Both reviewed the fixed-sequence, hidden-contents word-probe theorem. The following are summaries of their reports. No human review or formal verification has taken place.

**Full construction.** The first referee checked that a stalled page retains both of its pointers, that repeated target/sibling exchanges retire distinct label draws, and that a suspended parent can receive a new child handle without another path lookup. The referee checked the empty-tree initialization, working-set size, bucket capacity and fixed scalar input sequence against Path ORAM Theorem 1, as well as padding, epoch transitions and replay of committed operations. The referee found no fatal error or missing asymptotic step. Their independent finite enumeration covered 128,576 page-access strings with packing factors 2, 3 and 4, 24 toy placements, and 6,144 four-bucket routing cases.

**Bulk routing and joint privacy.** The second referee checked the independent thinning at each radix cut, conditioning on final capacity in the ideal layout, public preprocessing and extraction traces, and the input-independent sequence of exchanges seen by the observer. The ideal physical slots need only be exchangeable under renaming the logical copies. Intermediate overflow must be charged before conditioning on success. The referee also checked cost and recovery across an interrupted epoch change and found no major mathematical error. Their independent enumeration covered 6,144 four-bucket routing cases and all 20 ordered two-ID projections for five copies in four buckets of capacity two. In the latter instance the probability of final fit was exactly 75/128 and the 20 projections were identical.

**Revisions.** Both referees identified the possibility of unbounded rejection sampling while randomly ordering slots. The note now samples bounded-length fair-bit priorities for all slots and enters the existing exact recovery procedure on a tie. The ordering is uniform conditional on distinct priorities. The note now specifies a payload-independent eviction tie-break, maximum-width radix digits except at the end, disjoint buffers for each routing stage, and sequential recovery-log writes in the transcript simulator. The ideal placement condition is stated separately from the removal of the stash and routing limits in the analysis. The first referee reread the revision, checked the tie probability and exact recovery, and reported no outstanding mathematical issue in the stated model.

Neither referee claimed independent verification of the published stash proof, formal verification of the hierarchy, security for requests chosen adaptively from the physical trace, or novelty. The two sets of enumeration results are referee-reported evidence. The [committed Python check](../checks/check_packed_label_routing.py) is a separate reproducible test.

## Report 1: Sections 1–5, 8 and Appendix A

**Verdict:** no FATAL error found. Lemma A, Lemma B, Theorem 1 (Appendix A), Corollaries
(a) and (b), and Section 8 hold as far as I can check, subject to two repairable gaps and
some minor points.

### Findings

1. **GAP (model statement).** Section 1; Lemma B "By perfect security, π(x) does not depend
   on j"; Claim 1 "these cells are part of V_s"; Claim 2.
   - All three need the view to include request boundaries, that is, per-request probe
     lists. Section 1 says only "the probed cells".
   - Without boundaries, the prefix v and t_s are not functions of the view, and security
     does not give π_j = π_j′.
   - Lemma B also needs an online client: the state at τ−1 must be independent of
     request τ.
   - Fix: define V as the sequence of per-request probe lists and state that the client is
     online.
2. **GAP (repairable).** Section 8, last sentence; Corollary (b) "Path ORAM and Circuit
   ORAM".
   - Section 8 relaxes only security. It still needs necessity and hand ≤ c with
     probability 1.
   - In these schemes the statistical failure is stash overflow. That breaks the cap c or
     correctness; it does not perturb the view.
   - Fix: specify a fallback, such as a linear scan on overflow (t_max = O(N), δ = overflow
     probability), or add a failure-event term.
   - T must be ≫ max W ≈ N, so δ must be the distance for sequences of that length.
   - For Path ORAM, c must include the path buffer, Θ(log N) plus the stash.
3. **MINOR. Hypothesis 1.** "A record carries at most one role" must mean one role over all
   levels, as Claim 3(2) uses it. Read per level, the theorem is false: one record could
   serve two levels.
4. **MINOR. Lemma A, last line.**
   - f(Σb, Σγ) ≤ f(1, c+1) needs monotonicity. f increases in γ always, but in b only for
     b ≤ γ/2. This is fine for c ≥ 1.
   - For c = 0 the two stated constraints allow f(½, 1) = 1 > κ(0) = 0 (grid check by
     script). The lemma is still true there.
   - The block version has the same issue when M < b.
   - Fix: use "at most 1 (or b) end at x, at most c (or M) end in the hand" with
     g(u,v) = (u+v)·h(u/(u+v)), which increases in both arguments.
   - Theorem 1 divides by κ(c), so state c ≥ 1.
5. **MINOR. Corollary (b).**
   - The stated order is not k_i = i mod N. That order fails distinctness at every level
     r ≥ 1 (script).
   - The order exists: base-χ digit reversal, for N = χ^D and g_r(k) = ⌊k/χ^r⌋ (script,
     χ = 2, 3, 4). Say so.
   - The displayed bound needs log c = o(log N) as well as log t̄ = o(log N).
   - The (1−o(1)) converges slowly. With t̄ = log²N, the sum is 1% of log²N/(2 log χ) at
     N = 2^20 and 46% at N = 2^80 (script).
6. **MINOR. Corollary (a).**
   - "For every client" and "poly(t̄)" hide c. The bound is
     log₂(N/(2(t̄+c)(t̄+1)))/κ(c), which is empty for c ≥ N/2.
   - Necessity holds for reads only; restrict to read requests.
   - It recovers Goldreich–Ostrovsky only in the no-duplication model.
7. **MINOR. Section 8.** t̄(v) must be redefined as the candidate average. The error term
   is δ(W/2 + t_max); the note's δ(W + t_max) is valid.

### Checked and found correct

By script (`checks/referee/lemma_a_check.py`, `lemma_b_check.py`, `corollary_b_check.py`):

- Lemma A: an independent optimiser with state-dependent probes and write-backs reaches
  κ(c) and never exceeds it.
- Lemma B: a linear program minimising E|P| under equal probe-set laws, on random small
  instances, shows no violation. The bound is tight for a uniform permutation.
- The Section 8 inequality on random data (a weak test; the hand derivation is what I rely
  on).
- The digit-reversal order and the level-sum arithmetic.

By hand:

- Lemma A: the identity ΔH = γ[h(b/γ) − h(p_x/γ)], the conditioning on x, and
  superadditivity.
- Claims 1–3: the index ranges (the live set is exactly W consecutive requests), all Jensen
  directions, and the boundary terms.
- Carrier changes in the hand: the set of roles with carrier in S is invariant, so
  Σγ ≤ c+1 and Σb ≤ 1 survive.
- Section 8: the expected TV of the conditionals equals the TV of the joints, because the
  v-marginals agree.
- Corollary (b) arithmetic: the sum is at least (log N − A)²/(2 log χ).

Believed, by reasoning only:

- Recursive Path ORAM and Circuit ORAM satisfy hypotheses 1–3 behaviourally.
- No contradiction with a client-side position map (one level only), linear scan, or c ≥ N
  (negative terms).
- The single-level bound is weaker than the Goldreich–Ostrovsky counting bound, since
  2^κ(c) ≥ c+2.
- For product-structured roles, counting gives the same form, R·log(n/(c+t))/log(c+2).
- A grouped tree ORAM with R co-requested records per key needs bucket size Ω(R/log R),
  consistent with κ(c) at c ≈ R.

### What was done

All seven findings were applied to the note: the model now states request boundaries, an
online client and c ≥ 1; Lemma A uses the function g; hypothesis 1 says "over all levels";
Corollaries (a) and (b) are reworded; Section 8 has the corrected error term and a fallback
argument for schemes with a failure event. **The fallback argument was written after this
report and has not been refereed.**

## Report 2: Appendix B (Theorem 1′)

**Verdict:** no FATAL error and no GAP in the proof of Theorem 1′. The only GAP is in the
"Use" paragraph.

### Findings

1. **GAP. "Use" paragraph.** The claim that a hierarchical trie scheme satisfies the
   hypotheses is asserted, not shown. The arithmetic is right (2A ≤ W ⟺ q ≥ 16 log₂ n),
   but a standard hierarchical design fails the hypotheses in two ways:
   - **Rebuilds.** With rebuild period about A_λ, every interval (s, s+W/2] contains a
     rebuild. If the rebuild redraws the hash or creates new node records, g_λ is not fixed
     at time 0 and Hypothesis 1 fails. Then U_s is not time-0 measurable and Entry fails,
     because the carrier read at τ was not read at s.
   - **Absent keys.** Necessity for a key stored in a deeper level needs the level-λ search
     to read the node of g_λ(k) even when the key is absent or the node is empty. This must
     hold with probability 1.

   Fix: state both as explicit design assumptions (persistent hash and node records, fully
   materialised depth).
2. **MINOR. Maturity, averaging over v.** "x log x is convex" is not enough, because t̄(v)
   also varies. The step needs joint convexity of (Q,a) ↦ Q log(Q/a), which holds. Also
   Q ↦ Q log(Q/a) decreases for Q < a/e, so E Q ≥ (1−ε)W/2 does not give the bound
   directly. Fix: with θ = E Q/(W/2), check
   (1−θ) log₂((W/2)/a) ≤ ε log₂ W + 0.53 + θ log₂ θ. It holds since a ≥ 1 and
   θ log₂ θ ≥ −1/2.
3. **MINOR. Constants.** All are valid but loose. Jensen applied to σ_s/q_s gives
   −0.531·W/2 instead of −1.07·W/2. The constant 1.6 can be 1.14 as written (grid margin
   0.47). The proof uses ε_λ ≤ 1/2, which the statement omits; it is in fact unnecessary.
   Add it or drop it.
4. **MINOR. "The keys in the window are distinct."** This is false for N = 2W, where
   k_{s−W} = k_{s+W}. Only k_{s′} ≠ k_s is needed, and that holds. The window [s−W, s+W]
   is sufficient for both steps: growth needs |s−s′| ≤ W−1, maturity needs ≤ W/2−1.
5. **MINOR. Growth wording.** b°_s, γ°_s must be conditional on (v,x). What is applied per
   term is the one-record split inequality of Claim 3(1) under P(· | U_s=1), not Lemma A.
   The joint bound is then taken under the unconditioned law, using
   Σ_s 1[U_s=1, carrier ∈ S] ≤ c+1 pointwise. Say so.
6. **MINOR. Last sentence of "Use".** For constant q ≥ 16 the theorem already applies with
   W = 2A and ε = 8/q ≤ 1/2. It gives (1−8/q) log₂ W − O(1) per level. No new maturity step
   is needed; the bound is void only for q ≤ 8.
7. **MINOR. "Correction at most 2.1".** Correct (ε log₂ W < 1/2; numerically at most
   2.073). The leading term also loses log₂(8 log₂ n_λ), and W must be an even integer ≥ 2,
   so n ≥ 128.

### Verified

By hand:

- U_s is a function of (g_λ, y) only, and Pr[U_s=0] ≤ 4W/n.
- Entry holds, even without conditioning on U_s.
- h°_s = Pr[U_s=1]·H_{P(·|U_s=1)}(C_s | V), so the weighted split term is f(b°, γ°) by
  homogeneity, and conditioning on x is harmless.
- Clean live terms have distinct carriers.
- μ°_s ≤ μ_s ≤ π with π unconditional, so perfect security is not needed on {U_s=1}.
- σ_s = q_s² 2^{−H₂}, both Jensen steps, the summation and the final display are correct.
- A scheme correlated with the collision pattern does not break any step; the weights
  absorb it.

By script (`checks/referee/growth_general.py`, `maturity_checks.py`):

- Growth: hill-climb with partial cleanliness, hidden carrier identity and state-dependent
  rules. The maximum rise is 2.0000 for c=1 and 2.7541 for c=2, never above κ(c). A power
  check with three clean terms sharing a carrier gives 3.0.
- Maturity: random search finds worst constant 0.20 against the claimed 1.07.
- The final inequality on a grid, joint convexity, and the 2.1 remark all pass.
- `checks/check_weighted_growth.py` reproduces 1.9999.

Only believed: Sections 1–4 and Appendix A. The "Use" claim could not be verified.

### What was done

All seven findings were applied. The "Use" paragraph now states the two design
assumptions and says that no published scheme is known to satisfy them. The maturity step
uses joint convexity and the tighter constant.

## Review of one-probe epochs and page transfer

An independent AI referee read the proof texts on November 29, 2026 and checked their extensions. The following summarizes its report.

- **One-probe epochs.** The referee found no fatal error in the adaptive trace proof, the seed-support count or the cost of independent materialized refresh. It checked the reference law separately on each branch of an adaptive caller. The text incorporates its observation that averaging over a uniform real key bounds the probability of keeping an old address even when the new address law is nonuniform.
- **Decoy probes and relocation.** The referee found the tuple-coverage and expected-cost inequalities valid without a length cap, and checked the pointwise counts on 70,656 finite cases. The relocation claim uses joint coverage of all the reads. The independent-refresh write count requires the identifiable-address table model. The note now states both qualifications explicitly.
- **Coded startup.** The referee checked the fiber-size union bound, certification under shared online tapes, and TV comparisons on a fixed database. It independently enumerated all 65,536 maps from three bits to two bits for the fiber inequality, and checked 9,216 simulated two-read executions for the exact certificate. It also reviewed the bounded-error extension. Conditioning on the actual probe union preserves uniformity within the realized fiber, and the two exceptional-database probabilities add. Its additional checks covered 65,535 nonempty classes of two two-bit words and 936 realized fibers in bounded-error simulations. The result needs a short seed for the whole initial encoding. No recurring steady-state charge follows.
- **Prefix quotas.** The referee checked the reset endpoints, the disjoint age ranges, the use of at most $2q+1$ hash inputs, the second moment and the zero cross-level covariance. The calculation concerns the bare quota check. Overflow-handling schemes lie outside it.
- **Private locators.** The referee found no gap in the boundary decoder or in transferring each interval's count to a common reference trace. It checked that several field updates on one page require sending only one boundary handle. The text now makes explicit that a component cannot replay old public traces or read elapsed time for free. The recursion result requires independent logical input mixtures and disjoint probe charges.
- **Independent finite checks.** For four permutation inputs the referee checked 81 adaptive second-query rules at a fixed first input and obtained worst six-round TV $1/48$. It checked all 2,401 four-call traces over two addresses with up to two probes per call. In the two-level quota example it found mean witness count $5/128$, variance $1449/32768$, and zero cross-level covariance. It also checked the handle loss on a finite grid of page and field counts.
- **Limits.** The referee checked model compatibility against Krapivin–Shi, including its externally indexed super-word store. It did not implement an ORAM, establish novelty, certify a published implementation against the composition hypotheses, or formally verify the proofs. No human has reviewed this work.

[Epoch construction and clone test](one-probe-epochs.md) · [Coded startup](coded-startup.md) · [Transfer argument](whole-page-transfer.md)

## Not refereed

- The fallback argument in Section 8 ("Schemes with a failure event").
- Sections 9 and 10 and the section "Next steps". They are outlines, not proofs.
- `notes/problem-and-literature.md`.
