# How long can a one-probe shuffled table last?

**Status.** AI-written construction and proofs, independently AI-refereed. No human or formal verification. This is an upper-bound attempt for online statistical ORAM with small blocks. It gives one word probe per read or write *between refreshes*. In the polylogarithmic-private-memory regime independent refresh costs $\Omega(N)$ per $k$ requests, so the long-run cost is at least $\Omega(N/k)$ per request. A [separate note](whole-page-transfer.md) investigates a way one might try to avoid this refresh using other storage components.

## Model and the fast part

Let $N$ arbitrary initialized words have $w=\Theta(\log N)$ bits, with enough bits to address $O(N)$ server cells. The passive observer sees every probed address, the read/write flags and the request boundaries, including the initialization and refresh traces. Contents and the client's computation are private. Requests arrive online. Count initialization separately and charge all subsequent refreshes. There is no secret random oracle. Use $k\ge2$ for the number of requests between refreshes, and take $k=\mathrm{polylog}(N)$.

Pad the table to $D=Q^2$, where $Q$ is the smallest power of two with $Q^2\ge N+k$. Public labels $0,\dots,N-1$ name real keys, and $N,\dots,N+k-1$ are reserved for dummies. Store the word for label $x$ at physical index $P(x)$ for a secret permutation. The client keeps its seed and a dictionary of at most $k$ pairs (key, latest value). Initialize the dictionary empty.

On request $j$ in the epoch, numbered from zero, read **exactly one** server cell. For a first request to $x$ read $P(x)$, otherwise read $P(N+j)$ and use the value in the dictionary. Return the old value if requested, apply any write locally and retain the latest value for $x$. Thus every queried permutation input is distinct, even for all writes to one key. The dictionary can be searched by private scans. Correctness is exact for every permutation and for every input. The provision of arbitrary initial data matters since a polylogarithmic number of writes to an initially zero array would itself fit in the client.

### Generating the permutation in polylogarithmic private space

Here is an explicit choice with a convenient fixed-trace implementation. It uses the classical limited-independence Feistel construction and independent composition. Kaplan, Naor and Reingold discuss this approach and stronger bounds on description length. The details below specify the error and the address trace used here. [Derandomized Constructions of k-Wise (Almost) Independent Permutations](https://www.wisdom.weizmann.ac.il/~naor/PAPERS/kwise.pdf)

Represent a table index as a pair in $\mathbb F_Q^2$. A round maps $(L,R)$ to $(R,L+F(R))$. For each round choose $F$ independently as a uniform polynomial of degree less than $k$ (for large $N$, $k\le Q$). Its evaluations at up to $k$ distinct inputs are independent uniform field elements by interpolation. A group of three rounds induces a transition $K$ on ordered $k$-tuples of distinct indices. The uniform law $u$ on such tuples is stationary, since every possible round is a permutation.

Fix the input tuple $(L_i,R_i)$. The first new half $S_i=L_i+F(R_i)$ has collision probability at most $C/Q$ over all pairs, where $C=\binom{k}{2}$. Equal $R_i$ cannot collide and unequal ones collide with probability $1/Q$. If these halves are distinct, the next halves $T_i=R_i+G(S_i)$ are iid uniform, independent of the first round. Unless two $T_i$ coincide, the last halves $S_i+H(T_i)$ are also iid uniform conditional on the past. This couples the result to $k$ iid uniform *pairs* with failure probability at most $2C/Q$ (draw the ideal first coordinates as the $T_i$ on the first good event). Conditioning the ideal pairs to be distinct costs at most $C/D$ in total variation. Thus $\sup_x\|K(x,\cdot)-u\|_{\rm TV}\le e_0=2C/Q+C/D$.

Let $s=\lceil\log_2\log_2 D\rceil$ for sufficiently large $D$. Two rows of $K$ are within $2e_0$, so applying $K$ contracts TV distance by at most $2e_0$. First maximally couple the input laws, then couple the two transition rows whenever their starting states differ. Consequently each row of $K^s$ is within $\epsilon=(2e_0)^s$ of $u$. The inverse of a round is the same round conjugated by the public half-swap. Reversing the independent round functions and conjugating thus gives the same bound on rows of the reverse kernel. For polylogarithmic $k$, $2e_0=D^{-1/2+o(1)}$ and $\epsilon$ is negligible.

Use **$2s$ three-round groups**. The extra groups give a pointwise bound that handles adaptive queries. For any start and end tuples $x,y$, let $f(z)=K^s(x,z)/u(z)$ and let $g(z)=(K^s)^{\rm rev}(y,z)/u(z)$. Each density has $u$-mean deficit below one at most $\epsilon$. Since $fg\ge1-(1-f)_+-(1-g)_+$,

$$
 K^{2s}(x,y)/u(y)=\mathbb E_{z\sim u}[f(z)g(z)]\ge1-2\epsilon .
$$

Fix an adaptive caller's coins and the initial logical data. For any possible ordered tuple of observed addresses, the caller's successive logical choices, hence the distinct permutation inputs on that branch, are determined by the past addresses and correct logical answers. The probability of this branch is the probability that $P$ takes that fixed input tuple to that output tuple. The pointwise bound implies that the real trace law dominates $(1-2\epsilon)$ times sampling without replacement. Hence its TV distance to that simulator is at most $2\epsilon$. Short epochs follow by extending to $k$ requests and taking a prefix. Fresh seeds and a fixed refresh schedule give distance at most $2J\epsilon$ from the simulation over $J$ epochs, also for adaptive callers. Two fixed equal-length workloads have distance at most $4J\epsilon$. Outputs are supplied by the logical memory in the simulation.

### Paying for refresh

Use $M\ge2$ additional private words for a work buffer. Split the bit positions of $L$ into digits of at most $\lfloor\log_2 M\rfloor$ bits. For fixed $R$, adding $F(R)$ is bitwise XOR. To apply one digit, hold all other digits fixed, read the entire group of at most $M$ cells in public order, permute them privately, and write all cells back in public order. Visit all groups. This takes $O(D)$ probes per digit. The coordinate swap is a public permutation, which can be copied to a second array in $O(D)$ fixed probes. Inverse rounds use the same operations in reverse order. Field computations and their scratch fit in $O(1)$ words beyond the stored polynomials using a public binary basis and streamed arithmetic.

Initialize from the padded table in label order with a forward permutation. At refresh invert the old permutation, scan labels in order to apply the cached writes, then apply an independent new permutation and empty the dictionary. Every address and flag in these transformations is fixed by public parameters. The cache lookup in the scan is entirely client-local. Server space is $O(D)$ words, and private space is $O(M+ks)$ words including the seeds. For $k,M=\mathrm{polylog}(N)$ this is polylogarithmic even measured in bits. The initialization and each refresh cost
$R=O(sD(1+\log D/\log M))$ word probes. The cost over $T$ requests with refreshes performed just before they are needed is at most $T+\lfloor(T-1)/k\rfloor R$ after initialization, for $T\ge1$.

## Why increasing the lifetime fails for this representation

Suppose an epoch has a seed held in a fixed $b$-bit private register (including all secret layout information used in address evaluation). For distinct queried keys its visible data-probe addresses are exactly their images under a deterministic injection selected by this seed. The target address space can exceed $N$. Suppose the trace laws for any two ordered $k$-tuples of distinct real keys are within $\delta<1$. Then

$$
 b\ \ge\ \log_2 (N)_k+\log_2(1-\delta),\qquad (N)_k=N(N-1)\cdots(N-k+1).
$$

Indeed, average the trace law over a uniform ordered tuple of distinct real keys, independent of the seed. For every fixed seed, each trace atom has probability at most $1/(N)_k$, hence so does the mixture. For any particular input tuple, its trace is supported on at most $2^b$ atoms. The mixture puts mass at least $1-\delta$ on that support by convexity of TV. This proves the inequality, also if the addresses are a publicly identifiable projection of a longer trace. For $k\le N/2$ the seed needs $\Omega(k\log N)$ bits for negligible $\delta$.

### Adding fresh decoy probes

The true data probe need not be identifiable. Fix $1\le k\le N$ and a family of at most $2^b$ possible initial injections $P_s$. Assume that for every fixed ordered tuple $x$ of $k$ distinct keys, with probability at least $1-\eta$ each request $j$ probes its designated cell $P_s(x_j)$ during that request, with the same initial $s$ throughout. Other probes may use fresh randomness, arbitrary server metadata or results of earlier probes. Full $k$-request trace laws have pairwise TV distance at most $\delta$. For any fixed reference workload covered by this privacy condition its mean expected probes per request satisfy

$$
\bar t \ge (1-\eta-\delta)\,2^{-b/k}(N)_k^{1/k}. \tag{1}
$$

For each fixed $x$ consider the observable event $A_x$ that *some* seed explains the trace by placing $P_s(x_j)$ in the $j$th probe set for every $j$. The input-$x$ law gives this event probability at least $1-\eta$, so the reference law gives it at least $1-\eta-\delta$. Average over a uniform distinct tuple independent of the reference trace. For any trace with list lengths $t_j$, each seed can explain at most $\prod_j t_j$ tuples by injectivity. A union bound over seeds shows that the conditional fraction explained is at most $\min(1,2^b\prod_j t_j/(N)_k)$. The elementary inequality $\min(1,u^k)\le u$ for $u\ge0$ followed by AM–GM bounds that fraction by $2^{b/k}(\sum_j t_j/k)/(N)_k^{1/k}$. Averaging proves (1) without any worst-case length assumption. For $k\le N/2$ and negligible errors, polylogarithmic mean cost still needs $\Omega(k\log N)$ seed bits.

There is a weaker version allowing prefetch and relocation. Keep the same privacy assumption and require the following coverage simultaneously for all $k$ reads except with probability $\eta$. Suppose each of the $2^b$ initial layouts assigns keys to distinct server cells or to an initial hand of at most $c$ keys. A successful read must touch the corresponding original indivisible record by the time it returns. Any copy or move must first touch that record or descend from a copy already touched during the epoch. A record outside the initial hand must therefore have its *initial* cell somewhere in the union of probes by the end of the epoch. For a fixed reference trace and seed at most $c+|\bigcup_j P_j|$ keys qualify, where $P_j$ here denotes the $j$th probe set. Counting tuples by the $k$th power of this number, taking the same first-power bound and averaging gives
$$
 c + k\bar t \ge (1-\eta-\delta)\,2^{-b/k}(N)_k^{1/k}. \tag{2}
$$
For $b=\mathrm{polylog}(N)$ and $\max(1,b)\le k\le N/2$, (2) forces $\Omega(N)$ total expected probes over that epoch if $c=\mathrm{polylog}(N)$ and errors are negligible. This concerns start-up from a small family of layouts. A small *client* does not imply a small family. Prior hidden shuffles can leave a great deal of randomness on the server. A [coded startup bound](coded-startup.md) obtains a related obstruction without record indivisibility under exact correctness.

The coverage conditions are substantive. A client-side position map can describe a much larger layout family. A linear scan satisfies (1). A hand containing everything makes (2) vacuous. A private random function can choose a layout with more than $b$ bits of description. Large multiword blocks can cover many original records per probe, and preinstalled clones or coded reconstructions can defeat the original-cell test. In particular, the Krapivin–Shi construction is outside this representation.

Return now to the identifiable-data-probe permutation table, where the first observed data address of a real key is its designated cell. There is also a cost to an independent refresh. The argument even works without near-uniform addresses over the padded domain. For each address $z$, injectivity gives an average first-address probability of at most $1/N$ over the real keys. Pairwise $\delta$-privacy puts each individual probability at most $1/N+\delta$ (project distinct-input traces to their first address). Hence under a fresh independent seed the expected number of real keys that stay in their old cell is at most $1+N\delta$. In an all-read epoch with distinct initialized words, a literal one-copy array in the same physical storage must write every changed real destination whose old value is different. Use one common padding value. At most one real key can match it. Thus the transition requires $\Omega(N)$ expected word probes for negligible $\delta$, even before choosing a routing algorithm. This counts a physically materialized table with no preinstalled alternate layouts or indirection. The concrete implementation also scans the entire table. Combined with the seed bound, this excludes periodic global independent refresh of this directly addressed representation as a sub-log-squared solution at polylogarithmic private space. A hierarchy can evade this conclusion by fetching layout information from the server, by keeping overlays, or by changing only part of a correlated layout.

The construction was considered in the address-only word model. It does not use Krapivin–Shi's hash as a private lookup function. In their Sections 2.1 and 4 that hash balances load, while lookups follow pointers to independently assigned clones. Their Theorem 1.1 counts transfers of blocks of at least $\log^{1+\epsilon}N$ words. [Krapivin and Shi, ePrint 2026/2419](https://eprint.iacr.org/2026/2419)

## An alternative upper-bound attempt using cloned pointers

A possible way around global refresh is to follow the independent one-use clone pointers of a hierarchy. I tested a simplification of Krapivin–Shi's prefix counts that uses small fanout $q$ and keeps $q$ copies per node. It dispenses with overflow handling by relying on the count staying below $q$ at every level. The calculation below tests the **count rule alone**. Stashes, depth markers, extra replicas, or choosing different paths can change its implications.

Suppose the logical routing hash $H$ has independent uniform base-$q$ digits in each key's value and is $(2q+1)$-wise independent across keys. Take integer $q\ge2$. Put $L=\lfloor\log_q N\rfloor$ and consider request $t=q^{L-1}$ on a sequence of distinct keys. Write $x$ for its key. For level $\ell\in\{3,\ldots,L\}$, resets occur *after* multiples of $q^{\ell-1}$ requests. The $q^{\ell-1}-1$ immediately preceding requests therefore fall after its last reset (time zero counts as a reset). The bare rule needs fewer than $q$ previous keys matching the first $\ell$ digits of $H(x)$ at every level. This is the idealized all-distinct, unmarked prefix-count test. No claim about the error probability of the published full ORAM is used.

Use only keys with ages $q^{\ell-2}$ through $q^{\ell-1}-1$ at level $\ell$. These sets are disjoint across levels and each has $d_\ell=(q-1)q^{\ell-2}\ge q$ keys. Conditional on $H(x)$ the match indicators on any $2q$ of these other keys are independent with their respective probabilities $p_\ell=q^{-\ell}$. Put $X_\ell$ for the number of matches in the selected age range, $Z_\ell=\binom{X_\ell}{q}$ for the number of witnesses, and $\mu=d_\ell p_\ell=(q-1)/q^2$. Then

$$
\mathbb E Z_\ell=\binom{d_\ell}{q}p_\ell^q\ge(\mu/q)^q\ge(2q^2)^{-q}.
$$

To bound its second moment, fix one witness set and sum over a second set differing in $j$ elements. This gives
$$
\mathbb E Z_\ell^2/\mathbb E Z_\ell
=\sum_{j=0}^q\binom qj\binom{d_\ell-q}j p_\ell^j
\le(1+\mu)^q\le e .
$$
Products of one witness from each of two levels have factorized expectations because the witness sets use disjoint keys. The conditional means do not depend on $H(x)$, so the covariances are zero also unconditionally. For $Z=\sum Z_\ell$, Chebyshev gives
$$
 \Pr[\text{bare rule passes at every level}]
 \le\Pr[Z=0]\le\min\left(1,\frac{e(2q^2)^q}{L-2}\right) \quad (L\ge3).
$$
In particular the chance of passing tends to zero if $q\log q=o(\log L)$, even for this one request on a fixed input. This gives a reason to retain an overflow mechanism when reducing the fanout, since the limited independence available to the witnesses already forces quota violations. The estimate gives neither a universal rebuild cost nor a lower bound on the probes of schemes that handle those violations.


## Checks

The [finite check](../checks/check_word_routing.py) enumerates every two-query adaptive rule on four permutation inputs, exercises fixed-trace refreshes with mixed reads and writes, and checks the clone-count covariance and moment identities in a two-level example. These are finite checks of ingredients. I did not implement a scalable ORAM or audit the full Krapivin–Shi construction. [Independent AI referee report](referee-reports.md#review-of-one-probe-epochs-and-page-transfer)
