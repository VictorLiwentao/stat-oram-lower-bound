# A probe lower bound for rotating binary search trees

**Status.** AI-written, independently AI-refereed proofs for two restricted online models. No human or formal verification. The general small-block statistical ORAM question remains open. The bound below applies even when the search tree, its root, and every node depth change between consecutive requests.

**Result.** Suppose each key has one persistent, indivisible record. Immediately before a read these records form a binary search tree on the public order of the keys. A read must touch the records on the search path in that tree. With one word per cell, a hand of $c=\mathrm{polylog}(N)$ records, and negligible statistical distance, some read sequence costs
$\Omega(\log^2 N/\kappa(c))$ expected amortized probes. In particular this is $\Omega(\log^2 N/\log\log N)$. The proof allows negligible probability of missing the required path. A second result below covers leaf-oriented trees with explicit separator records and gives the same asymptotic bound when each request makes at most polylogarithmically many probes.

The idea is to look within a short interval of keys. A search for a random key in that interval touches many *other* keys in the interval, whatever the current tree shape. The adversary need not learn their identities. It can ask for any of them by name later. Several searches in disjoint intervals therefore expose many distinct records whose locations must subsequently be hard to predict.

## Model

There are $N$ ordered keys $0,\ldots,N-1$. Each has a permanent record $\rho_z$, stored in a server cell or in the client's hand. One probe takes in the contents of one addressed cell and may write one record back there. The hand holds at most $c\ge1$ records between probes. The temporary input to a probe can bring this to $c+1$. A record in the hand can be touched at no probe cost. Cells and records occupy $\Theta(\log N)$ bits each, with constant room for a key, payload and pointers if those fields are stored together. Other cells can hold auxiliary information. Only physical custody of the $\rho_z$ is tracked. The proof allows unlimited private bookkeeping subject to the stated touch requirement, so it applies in particular to a client with polylogarithmic total private memory. There is no private random-function oracle or assumption of computational hardness.

The client is online. The adversary sees the addresses grouped by request, including lengths, and no contents. The full views for any two fixed equal-length input sequences have total variation distance at most $\delta$. Revealing read/write flags as well is consistent with the proof. For each fixed sequence, on each read the client must touch the entire designated path except with probability at most $\eta$. The pre-request tree must always be a well-formed BST on the permanent records. The path refers to that tree even if the implementation rotates nodes during the read. A record counts as touched if it was held in the hand during the request, including at its start. Initialization may be arbitrary and hidden. These hypotheses concern all reads, including the alternative continuations used in the proof.

All logarithms are base two. Set $\kappa(c)=(c+1)h(1/(c+1))$, where $h$ is binary entropy. Write $L_z=L(\rho_z)$, with all hand positions represented by one symbol. Assume a finite server and almost surely terminating requests with finite expected cost. A bound for reads also applies to a read/write implementation satisfying the read hypotheses.

## The workload and a finite inequality

Choose $b\ge2$ and $r\ge1$ with $rb\le N$, and let $d=\lfloor\log b\rfloor$. Fix $r$ disjoint public intervals $B_1,\ldots,B_r$, each of $b$ consecutive keys. In each epoch of $2r$ requests, the first $r$ requests independently choose one uniformly random key in each interval in the indicated order. The last $r$ requests all read key zero. Write $Y$ for the entire logical input and $V_t$ for the view through request $t$. All probabilities below average over independent workload and client randomness unless conditioned otherwise.

Let $\bar t$ be the mean expected probes per request in **any one epoch**, even after an arbitrary number of preceding epochs of this workload. Use $\delta,\eta$ for the complete experiment's horizon. For $0\le\eta<1/2$, define

$$
Q_0=rd(1/2-\eta),\qquad A=2\bar t+c+rb(\delta+\eta).
$$

Then, with $\log_+ x=\max(0,\log x)$,

$$
2r\,\kappa(c)\,\bar t
\;\ge\;
Q_0\log_+\!\frac{Q_0^2}{rb A}
\; -\; rd\log(1+2\bar t). \tag{1}
$$

### How many records a search exposes

Fix the private state just before a first-half request and its interval $B_s$. In the pre-request BST, contract searches through keys below or above $B_s$ to their only possible child for a query in $B_s$. What remains is a BST on the $b$ interval keys. The path in this tree consists precisely of the original path records from $B_s$. At most $2^{d-1}-1$ keys can have paths containing fewer than $d$ such records, since these keys occupy the first $d-1$ depths. The fresh uniform key is independent of this state. Its designated path consequently contains at least $d$ interval records with probability at least $1/2$.

From the actual touches in $B_s$, mark at most $d$ distinct keys, taking the smallest $d$ if there are more. Let $E_z$ be the event of marking $z$ during the assigned request of its interval, and put $Q=\sum_z\Pr(E_z)$ over the $rb$ candidates in this epoch. On a successful long path there are $d$ marks. Removing the probability of a failed path gives $Q\ge Q_0$. Each mark is decided by the end of its request and then kept fixed for this proof. A rotation can change all the paths while leaving the identity of every mark well defined.

### What a later read implies

Choose a deterministic request $\tau$ in the second half with $\mathbb E t_\tau\le2\bar t$, possible by averaging. Just before it, fix $F=(Y,V_{\tau-1})$. For each candidate $z$, write

$$
\mu_z(x)=\Pr(E_z,L_z=x\mid F),\quad
q_z=\sum_x\mu_z(x),\quad \sigma_z=\sum_x\mu_z(x)^2 .
$$

The location sums here include the hand. For a server address $x$, let $\pi_z(x)$ be its inclusion probability in the probe set if the next request is changed to $z$, given the same input and view prefix. Let $\pi_*(x)$ refer to the actual next request. Online execution gives the same pre-request state distribution in the two experiments. The designated path for $z$ includes its own record. Hence
$\mu_z(x)\le\pi_z(x)+e_z$, where $e_z$ is the conditional probability that the alternative request misses its required path. Write $D_z$ for the conditional total variation distance between the alternative and actual next-probe-list laws. Then $\pi_z(x)\le\pi_*(x)+D_z$. For each fixed $Y$ the two prefixes have identical laws, so averaging $D_z$ over the prefix gives the joint-prefix-and-next-list distance, at most $\delta$. Also $\mathbb E e_z\le\eta$.

In every hidden state the keys under consideration are distinct. Thus $\sum_z\mu_z(x)\le1$ at a cell and $\sum_z\mu_z(\mathrm{hand})\le c$. Multiply the pointwise bound by $\mu_z(x)$ and sum. The contribution of $D_z+e_z$ for each candidate is at most $D_z+e_z$, since $q_z\le1$. The hand contributes at most $c$ to the squared masses. This proves

$$
\mathbb E\sum_z\sigma_z\le \mathbb E t_\tau+c+rb(\delta+\eta)\le A. \tag{2}
$$

Security was applied to a fixed alternative $z$ under the original prefix law. Conditioning security on the hidden event $E_z$ would be unjustified.

Let $H_*$ denote the sum over $z$ of $\mathbb E[q_z H(L_z\mid F,E_z)]$, using the entropy in each fixed conditional state and the convention that zero mass contributes zero. Shannon entropy dominates collision entropy, so a summand before averaging is at least $q_z\log(q_z^2/\sigma_z)$. Split this into $q_z\log(q_z/\sigma_z)+q_z\log q_z$. The log-sum inequality over candidates and the probability measure of $F$, applied separately to the two terms, gives

$$
H_*\ge Q\log\frac{Q}{\mathbb E\sum_z\sigma_z}+Q\log\frac{Q}{rb}
\ge Q\log\frac{Q^2}{rb A}.
$$

Entropy is nonnegative and $u\log_+(u^2/(rbA))$ is nondecreasing for $u>0$. Thus $H_*\ge Q_0\log_+(Q_0^2/(rb A))$. The $rb$ in this denominator accounts for the many possible identities behind the hidden marks.

### How quickly the marked locations can regain entropy

For each interval, start counting its weighted entropies just after its first-half request $s$. A marked record can only be in the hand or at one of the addresses probed during $s$. Conditioned on $Y,V_s$ this gives at most $t_s+1$ possibilities per mark. Since at most $d$ keys are marked in each execution, the entry contribution is at most $d\,\mathbb E\log(1+t_s)$. Summing and using concavity gives at most $rd\log(1+2\bar t)$.

For completeness, fix the current view, input and next address $x$ at a later probe. For each already counted key $z$, let $u_z,w_z$ be the conditional probabilities of $E_z$ together with ending the probe at $x$ or in the hand, respectively. The coarse location that merges $x$ and the hand is identical before and after the probe, also conditional on $E_z$. Only the split of this coarse state can add entropy. Its weighted increase is at most

$$
g(u_z,w_z)=(u_z+w_z)h\big(u_z/(u_z+w_z)\big)
$$

with $g(0,0)=0$. Distinctness gives $\sum_z u_z\le1$ and $\sum_z w_z\le c$. Concavity, homogeneity and coordinatewise monotonicity of $g$ give $\sum_z g(u_z,w_z)\le g(1,c)=\kappa(c)$. Revealing the next address or the decision to stop can only decrease expected weighted entropy: for a fixed mark this is ordinary conditioning under the law given $E_z$, multiplied by $\Pr(E_z)$. For variable lengths, pad each request after termination with a public null symbol that moves nothing. Sum first over a bounded number of steps and then pass to the limit. Finite location alphabets bound the entropy terms and the expected probe count bounds the sum of step costs.

It follows that $H_*$ is at most the entry contribution plus $2r\bar t\kappa(c)$. Combined with its lower bound this gives (1). No warm-up limit or maximum per-request cost is needed.

## Consequence for word probes

Take $b=2^{\lfloor(\log N)/4\rfloor}$ and $r=\lfloor N/(2b)\rfloor$. Then $rb=\Theta(N)$, $r/b=\Theta(\sqrt N)$ and $d=\Theta(\log N)$. Suppose $c=\mathrm{polylog}(N)$ and $\delta,\eta$ are negligible in $N$ over the polynomial horizon under consideration. If $\bar t\ge\log^2 N$ the claimed bound already holds. Otherwise $A=\mathrm{polylog}(N)$ and $Q_0=\Theta(rd)$. The first logarithm in (1) is at least $(1/2-o(1))\log N$, while the entry logarithm is $O(\log\log N)$. Dividing by $2r$ gives $\kappa(c)\bar t=\Omega(\log^2 N)$. Since $\kappa(c)\le\log(c+1)+\log e$, the stated superlogarithmic bound follows. Averaging over $Y$ supplies a fixed sequence with at least this expected amortized cost. The argument works for any whole number of epochs within the security horizon.

## Leaf-oriented trees with explicit, rewritable separators

**Second model.** All $N$ keys are leaves of a full ordered binary tree. Each internal node stores the cut $z$ between the largest key in its left subtree and the smallest key $z+1$ in its right subtree. At each request boundary, every cut has exactly one physical node record with that tag in the hand or on the server, counting unreachable storage as well. Auxiliary information is allowed, but an untouched cell cannot start or stop being the carrier of a cut merely because an external flag or pointer changes. A cut's tag is intrinsic to its record. Each cell holds at most one such record and the hand at most $c$. The word size, online timing and address-view security are as above. On a successful lookup, the client must touch the pre-request records on its path. Within a request it may split, copy, discard or regenerate tags and rebuild the tree arbitrarily by probing cells. Uniqueness is only required at the two boundaries. This permits a rebuild to write a fresh copy before erasing the old one.

Choose the intervals in the workload among $0,\ldots,N-2$, so every interval key names a cut. Use the same $Q_0,A$ and $\bar t$. For this model, (1) holds with the left side replaced by

$$
\sum_{s\text{ in epoch}} \mathbb E\!\left[t_s\log\big(e(t_s+c)\big)\right]. \tag{3}
$$

Here $e$ is the base of natural logarithms. In particular, if $c=\mathrm{polylog}(N)$, both errors are negligible and $t_s\le t_{\max}=\mathrm{polylog}(N)$ almost surely, then $\bar t=\Omega(\log^2 N/\log\log N)$. Without a cap, the finite inequality controls the moment in (3). With polylogarithmic $c$ and negligible errors, a mean cost of $O(\log N)$ would force every finite almost-sure cap on per-request cost to be $N^{\Omega(1)}$. The inequality gives no frequency estimate for such requests.

*Proof.* For each cut $z$, the least common ancestor of leaves $z,z+1$ stores $z$. A request for $z$ therefore reads its pre-request carrier, except on a path failure. In a block of $b$ consecutive leaves, contract nodes that have possible targets in only one child. The remaining full binary tree has $b$ leaves. Its branching nodes all store cuts internal to the interval. At most $2^{d-1}$ leaves can have depth less than $d$ (extend their disjoint binary prefixes to strings of length $d-1$). Thus at least half the uniform targets have $d$ or more such path records. Mark up to $d$ cuts in the interval whose *pre-request* carriers were touched, with fixed tie breaking. This gives the same $Q\ge Q_0$ and the same maturity argument (2), now using uniqueness of cut tags at the boundary.

Fix a completed request and its trace with $k\le t_s$ distinct probed cells. Write $S$ for these cells together with the hand symbol. Every cell outside $S$ has identical contents at both boundaries. Consequently a tag starting outside $S$ stays in that cell, and a tag starting in $S$ ends in $S$, by boundary uniqueness. This gives the same entry support for marks born in the request. For earlier marks, condition first on its entire trace and earlier view and input. Revealing the trace cannot increase their expected initial weighted entropies. Coarsening all locations in $S$ to one symbol leaves identical initial and terminal coarse locations. The only possible increase comes from the terminal split within $S$.

For each earlier mark $z$, form the vector $a_z$ of conditional masses for the joint events “$E_z$ and terminal carrier at $x$”, with $x\in S$. Its weighted split costs at most $G(a_z)=(\sum_i a_{z,i})H(a_z/\sum_i a_{z,i})$, with $G(0)=0$. As in the binary case, this entropy perspective is concave, homogeneous and nondecreasing in every coordinate (its derivative at a positive coordinate is $\log(\sum_i a_i/a_j)$). Therefore

$$
\sum_z G(a_z)\le G\Big(\sum_z a_z\Big)
\le G(\underbrace{1,\ldots,1}_{k},c)
=k\log(k+c)+c\log(1+k/c)
\le k\log\big(e(k+c)\big).
$$

The coordinate bounds use a single terminal carrier per cell and at most $c$ in the hand. Summing over requests gives (3), including $k=0$ with zero growth. For bounded $t_s$ the left side is at most $2r\bar t\log(e(t_{\max}+c))$, so the same parameter choice as above gives the stated asymptotic. For $\bar t=O(\log N)$ the right side of (1) is $\Omega(r\log^2 N)$. Any finite maximum must then satisfy $\log(e(t_{\max}+c))=\Omega(\log N)$.

### Why a long rebuild can add $k\log k$ bits

Here is a single oblivious rebuild in the separator model. Let $N=k+1$. In a public initial layout, store cut $i$ at internal cell $i$ for $0\le i<k$. Use a right spine: cut $i$ points left to leaf $i$ and right to cut $i+1$, with the last right pointer going to leaf $k$. Leaves have fixed known addresses and no parent pointers. Keep the root pointer privately.

Draw $J$ uniformly from $0,\ldots,k-1$. Scan the $k$ internal cells in physical order, replacing the record at $x$ with the node for $i=(x-J)\bmod k$. Its two new pointers are computable from $i,J$ and the fixed leaf layout. Set the private root to cell $J$. The endpoints are valid trees with unique tags. The scan uses $O(k)$ probes and $O(1)$ private words. Conditional on the public trace, each final cut location is uniform on the $k$ cells. The sum of marginal cut-location entropies has risen from zero to $k\log k$, although their joint entropy is only $\log k$. Thus an $O(k)$ charge for this increase would already fail for one legal rebuild with a constant-sized hand. For a complete read, first scan all $k+1$ leaves and save the requested value. The two fixed scans touch the entire pre-request path in $O(k)$ probes with the same entropy gain. This example concerns the sum over all cuts. It leaves open sharper estimates for workload-selected marks.

## Scope and the obstacle for arbitrary ORAM

The first proof combines a guarantee on $Q$, uniqueness and indivisible movement of the marked records, and the ability to force a read of $\rho_z$ by asking for $z$. The tree supplies the guarantee on $Q$. In a general word-addressed RAM a client can branch on the bits of the requested address. An internal routing record may encode a range or a hash prefix and reading it need not touch the data record of *any* key in the interval. Even an ordinary balanced leaf-oriented search tree with separate internal separators reads only one data record per lookup. Counting comparisons alone cannot supply the missing $\Theta(\log b)$ data-record exposures. The second proof instead tracks explicit separator tags. Implicit separators, dormant replicas selected by a remote pointer, and unrestricted amortized rebuilds fall outside its superlogarithmic mean-cost conclusion. The full target in Section 10 of the earlier note is still open.

A tree ORAM with a client-side position map follows a path given by a random leaf label. The inspected records need not be the nodes of an ordered search path for the requested key. A private random function likewise can choose locations without making these comparisons. A linear scan touches the whole required path and pays $N$ probes. A client holding all records can serve requests in the hand: substituting $c\ge N$ makes the maturity logarithm zero for the chosen parameters. Krapivin and Shi’s ORAM uses hash prefixes and independently placed node clones. Its Theorem 1.1 assumes $B\ge\log^{1+\epsilon}N$ words. Their separate search-tree construction preserves order and its Theorem 1.2 uses blocks of at least $\log^{2+\epsilon}N$ words. Both the unit of transfer and the identity of the records a read must touch matter. I read Sections 1, 2.1 and 4 in the November 11 version and checked the two theorem statements. I did not audit the full construction or establish novelty for the restricted theorem. [Krapivin and Shi, ePrint 2026/2419](https://eprint.iacr.org/2026/2419)

This proof builds on the one-probe movement inequality and the weighted entropy technique in the earlier note. The new step is to mark many named data records from disjoint intervals without preassigning a hierarchy or assuming that a later search follows the same path. [Earlier entropy method](entropy-method.md)

## Failed upper-bound attempt using batches of writes

I also tried to reduce the number of routing levels by flushing a node to many children at once with a polylogarithmic private buffer. One possible layout appends each incoming batch to a separate public region of the child. A private timestamp tells the client exactly which region to search. The saving would require looking in one region per level.

There is a direct obstruction to that layout. Fix a common logical prefix at which $D$ candidate continuations each require probing a different publicly identifiable, disjoint region $S_j$, with probability at least $1-\eta$. Compare every continuation to the same actual next request. The event “the next probe list intersects $S_j$” is observable. Security of the joint prefix and next list implies that the actual request intersects each $S_j$ with probability at least $1-\eta-\delta$. Linearity of expectation gives at least $D(1-\eta-\delta)$ distinct regions visited on that request. A timestamp in private memory does not conceal which region was accessed. This argument needs the separate public regions and a common prefix witnessing all the alternatives. I found no word layout that hides batch membership while retaining the proposed lookup and flush costs.

## Checks and review

The repository check exhausts all 1,430 BSTs on eight keys and all 429 full ordered binary trees on eight leaves. It tests every consecutive interval of size at least two. It also checks (2) by rational arithmetic in 48 finite marked-location experiments, including predictable locations after a rare leaking prefix and a missed read. The entropy comparison uses floating-point logarithms. These checks exercise ingredients of the proof. They do not implement an ORAM. Run `python3 checks/check_dynamic_search_paths.py`. [Check script](../checks/check_dynamic_search_paths.py)

An independent AI referee read both proofs, challenged the conditioning and the boundary-uniqueness assumptions, and separately enumerated small trees. The report records the scope clarifications made after review. Neither proof has been formally verified or reviewed by a human. [Referee report](referee-reports.md#report-3-dynamic-search-paths)
