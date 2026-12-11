# How many server words must help select a read address?

**Status.** AI-written and independently AI-refereed proof. No human verification or formal proof. This extends the [address prediction argument](epoch-address-prediction.md). The result is a dichotomy for general statistical ORAM. Its superlogarithmic probe corollary needs an extra hypothesis on address selection.

## Statement

Use the online model of the companion note. The logical and physical words have $w=\Theta(\log N)$ bits, $w\ge\log_2 N$. There are at most $2^a$ server addresses with $a=O(w)$, arbitrary encodings and arbitrary setup randomness. At request boundaries only $m=\mathrm{polylog}(N)$ private bits survive. The machine gets a public request index, a logical input, fresh independent random coins, and the contents of its probed words. The address observer sees the entire sequence grouped by request, with or without flags, but no contents. Read answers have a designated output point. We count all online probes, including maintenance and writes. Both statistical distance and probability of an incorrect answer are negligible on all fixed, equal-length polynomial workloads. Assume termination and finite means. We use a polynomial horizon $T\ge N^3 2^a$, so that even a fully initialized server can be amortized. Take the smallest such integer. Logarithms are base two except in exponential tail notation.

Fix the private state, request index, key and fresh tape just before a read. Regard its first $K=\lfloor N^{.01}\rfloor$ probes through the answer as a function of the initial server image. View the resulting addresses as a set $P$ of size at most $K$. Stop the list at the answer if earlier. On hypothetical invalid states define the set by whatever probes occur up to these limits, including for computations that get stuck. At a given actual image, say that a partial specification of cells **forces** address $z$ when every completion produces a set containing $z$. The specified values are always from the beginning of this read.

Define the rank of $z\in P$ as the minimum $i$ for which there exist distinct addresses $y_1,\ldots,y_i$ in $P$ other than $z$ satisfying both conditions:

* For $1\le j\le i$, the initial words at $y_1,\ldots,y_{j-1}$ force $y_j$.
* The initial words at $y_1,\ldots,y_i$ force $z$.

Rank zero requires no replies. The chronological first occurrences preceding $z$ are always one witness, by deterministic simulation with the fixed tape. The rank concerns how many prior words suffice to certify a probe, allowing its appearance anywhere in the list. It can differ from the number of communication rounds.

Put $A=\log N$, $D=\log A$, $r=\lfloor .00025 A/D\rfloor$, $d=\lfloor .001 A/D\rfloor$. The constants serve the proof only.

**Theorem.** At least one of the following holds for all sufficiently large $N$ (the alternative may depend on $N$).

1. Some fixed length-$T$ workload has expected amortized cost at least $c_0(A/D)^2$ for an absolute constant $c_0>0$.
2. On some fixed length-$T$ workload, a designated read has probability at least $1/8$ of using an address of rank greater than $r$ through its answer while the entire request costs at most $K$.

The lower bound is on expected amortized probes for some fixed input. In particular, the first bound applies if every short read on every reachable execution has all ranks at most $r$. This includes reads issuing up to $r$ arbitrary adaptive probes followed by a single batch determined from their replies and issued in full through the answer, even with unrestricted writes and later maintenance. For this example the batch rule must hold on all hypothetical completions of the prefix. It also permits many parallel searches with separately certified addresses. There is no requirement that all probes use one common certificate. The rank assertion alone gives only a sublogarithmic lower bound on the number of probes.

### Proof idea

The observer sees when a probe revisits a cell last touched in a particular interval of writes. If those revisits were cheap, try storing a tiny random sample of the interval's final words and recovering many independent written values from that sample. For a single key there are many possible times to read it. Disjoint sets of needed words make it likely that at least one such time is decodable. Heavy overlap would instead make the same addresses recur on alternative reads of that key, which risks leaking the key.

The difficult step is to turn overlap into a statistical test despite arbitrary secret setup and adaptive probing. An observer given sparse descriptions of *versions* of cells can infer some addresses that must be used on a hypothetical read. The witness ordering controls how often the same marked version can obstruct many such inferences. The observer ultimately receives no extra information. We union bound over all short descriptions in an independent experiment and then transfer one observable event by statistical privacy.

## Workloads and costs

It suffices to treat the case in which every fixed workload costs at most $T A^2$ in expectation. Cap the simulation at $T^4$ total probes as in the companion note. At the cap keep already output answers and use zero answers thereafter. This costs $O(\log T)$ private bits and adds at most $A^2/T^3$ to the failure probability. The trace map cuts at the cap and pads with empty lists. We use the original definition of $P$ when the cap is more than $K$ probes away at row start. Give exceptional rows with less remaining budget their capped definition. The probability of ever coming within $K$ of the cap is $O(A^2/T^3)$ by Markov. For a formal implementation, compute $P$ using the capped semantics throughout, with the counter fixed. Its set function agrees for all completions with the original whenever more than $K$ probes remain.

Set $B=\lceil A^{10}\rceil$ and let $k$ range over powers of $B$ in $[N^{.75},N^{.9}]$. There are $H=\Theta(A/D)$ choices. At one fixed scale, partition time into complete windows of length $2k$ with a fixed offset, discarding partial windows at the ends. Each window starts with $k$ writes to keys $1,\ldots,k$ of fresh independent uniform words. Then come $G=\lceil k/A^7\rceil$ fixed reads and a block of $Q=M\lfloor k/(M A^8)\rfloor$ independent uniform reads of the written keys, where $M=\lfloor N^{.4}\rfloor$. The rest of the window, and the discarded regions, are fixed reads. All random inputs and tapes are mutually independent. Call each successive group of $M$ random reads a batch. There are $R=\Theta(T/A^8)$ random rows in all. No future key is available to the algorithm.

For a batch let $U$ be the set touched during the $k$ writes, excluding cells touched between those writes and this batch. In row $t$ count the distinct addresses through the **whole** request belonging to $U$ that were untouched by earlier rows of this batch. Equivalently their last probe before the row was in the write interval. This is observable and every such previous probe has age, in requests, in $[G,2k]$. These age intervals for different scales are disjoint for large $N$.

Use the all-fixed-read workload as common reference. Average uniformly over the $2k$ offsets and over batches at each offset. Up to a fixed constant the average expected costs of the write interval, the intervening gap (including preceding batches in the window), and the batch itself are bounded respectively by
$$
             k A^2,\qquad k/A^5,\qquad M A^2 .
$$
Indeed the start of a uniformly chosen complete window has mass $O(1/T)$ at each request index. For any fixed within-window batch ordinal, an interval of length $l$ therefore covers each request with probability $O(l/T)$. Apply this to the reference and transfer bounded expectations with loss at most $T^4\delta$ to the respective random workloads. Thus, with a sufficiently large fixed multiplier on the three displays, at most $1/32$ of batches in this average violate any estimate. The fraction of rows costing more than $K$ is $o(1)$ in expectation.

## A test using sampled versions of memory

For each fixed scale and offset we prove that a greedy rejection rule below rejects only an $o(1)$ expected fraction of the $R$ random rows for their actual keys. Its purpose is to ensure that the same address cannot recur too often among accepted alternative reads for a single key.

At each row try all $k$ keys using the actual pre-row state and one common fresh tape, the actual row tape. Call an address hot at this row if the sum over keys of its probabilities of appearing in $P$, averaging over a fresh tape, exceeds $kN^{-.2}$. There are at most $K N^{.2}$ such cells. This classification is fixed before the new tape and key. All other addresses are called cold in this row.

Within each batch keep separate counts for each key $x$, address $z$ and rank $i\le r$. Define
$$
            p=A^{-20},\qquad q_i=\lceil M N^{-.05}p^{-2i}\rceil.
$$
For each trial key skip the entry if the request costs more than $K$ or any address in $P$ has rank greater than $r$. Otherwise, if one of its cold addresses of rank $i$ already has $q_i$ accepted occurrences at exactly that rank for this key, reject the entry. If none does, accept and increment the corresponding counts for all its cold addresses. These decisions use only the actual past and current tape for all keys. Counters reset at batch boundaries. The sum $\sum_{i\le r}q_i$ is at most $M N^{-.038}$ for large $N$.

### Capturing the reason for a rejection

Pre-draw independent Bernoulli marks of probability $p$ for all $T^4$ possible probe indices, independently of the workload and machine. Condition on this fixed-length mask for the martingale, retaining only marked used indices in the eventual description. A mark makes the post-probe word available at that probe's index. Supply the whole initial server image too. Thus, at a given row start a cell is available if its last preceding probe was marked or it was never probed. Its version index is determined by the public trace. Also supply the row's hot cells for the moment. We will send those cells only at a few selected rows.

Fix the entire unsampled execution, including alternative reads, and an actual rejection with witness $(x,z,i)$. There are $q_i$ earlier accepted occurrences of $z$ at rank $i$ for $x$. For each take a fixed minimum witness chain. At position $j$ a cold predecessor is of rank at most $j-1$ in its own occurrence. It belongs to that accepted entry. Hence a fixed address can occur as a cold predecessor at position $j$ in at most $\sum_{\ell<j}q_\ell\le 2q_{j-1}$ of these chains.

A chain is captured if all its cold predecessor versions are available. For the variance calculation pad each chain to $i$ independent mark requirements with private auxiliary Bernoulli variables for hot or initially available predecessors, distinct across occurrences. This only reduces capture. For $i=0$ all occurrences are captured. Otherwise the padded capture count $Y$ has mean $q_i p^i$. For an ordered pair of chains sharing a required mark, let $j$ be the earliest position in the first chain sharing a mark with the second. At most $i-j+1$ marks are shared. For a fixed **second** chain there are at most $2i q_{j-1}$ possible first chains for this position, by the cold multiplicity bound. A shared probe index necessarily refers to the same address. Pairs with disjoint requirements have zero covariance. Thus, allowing also the diagonal,
$$
 \frac{\mathrm{Var}(Y)}{(\mathbb E Y)^2}
 \le \frac1{q_i p^i}+
 \sum_{j=1}^i \frac{2i q_{j-1}}{q_i}p^{-(i-j+1)}
 \le o(1)+4i\sum_{l=1}^i p^l=o(1).
$$
It follows that with probability $1-o(1)$ over the marks, at least $M N^{-.05}/2$ earlier rows force $z$ from the available words and their row-hot words. This is a per-rejection estimate. By linearity of expectation it loses only $o(R)$ actual rejections in expectation. No union bound over all chains is needed.

### From captured chains to observable predictions

For a fixed sampling mask define $p_{txz}$ as the probability, over a new tape on the actual pre-row state, that $z$ is cold and forced by the supplied partial image. This uses all available cells and that row's hot words. The indicator on the actual tape has this conditional mean under the past filtration, including the independent mask. Its sum over a batch differs from the sum of these means by at most $M N^{-.05}/4$ except with negligible probability by Azuma and a union bound over the polynomially many batches, keys and cells. Any rejection retained by the capture estimate therefore has at least a fraction $N^{-.05}/8$ of batch rows with $p_{txz}\ge N^{-.05}/8$.

In each batch select $F=\lceil N^{.06}\rceil$ row indices hitting the latter sets for all such pairs simultaneously. Existence follows by independent uniform sampling and a union bound. Supply each selected index with its pre-request private state, hot addresses and their initial words for this row. From the full public view, the marked post-probe words, the initial server and these row descriptions, the value of $p_{txz}$ is mathematically determined for selected rows. Take forcing over all completions of the supplied image, excluding the specified hot addresses from the outputs. This defines an event on finite descriptions and transcripts for the TV comparison, even if the behavior on invalid images is uncomputable. For malformed descriptions drop a column $z$ at a selected row if the sum over keys of its inferred probabilities exceeds $kN^{-.2}$. For truthful descriptions this never removes a cold column, because forcing implies probing on the actual complete image.

Include $(x,z)$ in that batch's relation if it meets the probability threshold on some selected row after this pruning. Each address is related to at most $8Fk N^{-.15}$ keys. Every retained rejection witnesses an actual short row probing a related address.

The descriptions across **all** windows at this fixed offset have total size $o(R)$ bits with probability $1-o(1)$. The initial image costs $2^a w=o(R)$. Marked indices and words cost $O(\log T+w)$ bits apiece, with expected count at most $pTA^2$ by independence. Their expected bit cost is $O(T/A^{17})$. Markov permits a budget of $T/A^{12}$ except with probability $o(1)$. The per-batch row descriptions take $O(F(m+K N^{.2}(w+a)+\log T))=o(M)$ bits, including counters and delimiters. The mask itself is represented just by the list of marked indices.

Compare the random input and view to the same random input paired with an independent reference view. In this latter law fix one view and one description. Each random short row hits its batch relation with probability at most $8KF N^{-.15}=O(N^{-.08})$, independently over its random keys. For every constant $\xi>0$, a union bound over subsets of $\lceil\xi R\rceil$ rows gives probability $\exp(-\Omega_\xi(R\log N))$ for that many hits. Union over all allowed descriptions and transfer the single existential event by TV. This proves the claimed $o(R)$ expected actual rejections, including losses for sampling, truncation of advice and concentration.

## Decoding and summing

Suppose the second alternative of the theorem fails. Then the expected fraction skipped for excessive rank on actual short reads is at most $1/8+o(1)$, averaging the fixed-input guarantee and allowing for the cap. If the fraction with more than $d$ distinct counted addresses averaged over the offsets and random rows at this scale were below $1/8$, there would be a batch meeting the three cost estimates in which over half the actual rows in expectation are accepted with at most $d$ counted addresses. Indeed the union of these losses and the fraction of bad batches is below $1/2$. Each decision and counted set is causal, so the corresponding expected number of trial entries exceeds $Mk/2$.

For this batch repeat the encoding in the companion proof with the following details. For a qualifying trial, **intersect its counted set with $P$ and then remove row-hot cells**. The qualification test counts the entire observable request. The draft applied the multiplicity bound to post-answer maintenance as well, which was a gap. Such probes may repeat freely. The intersection repairs the proof because the decoder stops at the answer. [Issue 7](https://github.com/VictorLiwentao/stat-oram-lower-bound/issues/7) On a qualifying short trial $P$ contains every address needed through the answer. Every remaining cell occurs at most $\sum_i q_i\le M N^{-.038}$ times in its key column. In expectation at least $k/4$ keys have $M/8$ qualifying trials each or more. Each such column contains at least $N^{.038}/(16d)$ disjoint remaining sets by greedy deletion. A **new independent sample** of the write-interval addresses at rate $A^{-6}$ contains some whole set in each such column except with negligible probability, since $A^{-6d}\ge N^{-.006}$.

The shared information is the complete pre-write state and the independent actual batch tapes. Send sampled end-of-write words, row-hot words in $U$ at the write boundary, gap and earlier batch patches, private row states, and for each recovered key one row index. The first four kinds of cell information cost in expectation
$$
       O(w(k/A^4+MK N^{.2}+k/A^5+MA^2))=o(kw).
$$
The private states, flags and delimiters also cost $o(kw)$. The decoder simulates a nominated trial even for an arbitrary adaptive algorithm. All first reads that need changes from the pre-write image are patched or captured. No summary of the marking argument is needed. On a counterfactual error send a flagged literal encoding, an event of probability at most $Mk(\eta+A^2/T^3)=o(1)$. Otherwise one row number in place of a recovered word saves at least $.59w$ bits for large $N$. Expected savings contradict the entropy $kw$ of the newly written words. This argument applies to each window independently of earlier data and earlier random inputs.

Consequently at every scale at least a fraction $1/8$ of the random rows in expectation over offsets and workloads exceed $d$ counted addresses. The count of such rows is observable and bounded by $R$ at each offset, so it transfers to the common reference. A fixed request falls in a random block for at most $Q$ of the $2k$ offsets. Each counted first probe has previous-probe age in $[G,2k]$. Thus at this scale the expected total number of probes of those ages in the reference is $\Omega(d R k/Q)=\Omega(dT)$, using $R=\Theta(TQ/k)$ uniformly over offsets. Summing disjoint age ranges gives $\Omega(T(A/D)^2)$. This proves the dichotomy.

## Scope

An all-client scheme or client-side position map uses too much persistent state. A scan pays more than the first alternative. A private oracle invalidates the short description of the hypothetical address function in the public prediction test. Recursive trees may follow long dependent paths. Krapivin--Shi transfer wide blocks and follow pointers to clones. The theorem neither charges a word for a multiword transfer nor assumes that pointer walks have low rank. [Krapivin and Shi](https://eprint.iacr.org/2026/2419)

The second alternative is compatible with $O(\log N)$ probes. In particular one early sequence of probed words can certify many later addresses. For the full lower bound a further argument must address the sharing of such sequences or use another obstruction.

### A direct test of an additive argument

Take $h+s\le K$ and $h+2s$ available cells. Read $h$ fixed words $u_1,\ldots,u_h$ and compute their bitwise XOR $v$. For each of $s$ disjoint pairs of other cells, probe the slot indexed by the low bit of $v$. Output after all probes. For any terminal address, the $h$ initial words suffice to force it. If a specification omits even one of them, changing a low bit in that word changes the chosen slot in every region. Fixing other terminal cells cannot prevent this. Consequently every terminal has rank $h$, yet $h+s$ probes suffice. One can give the regions different previous-probe ages by scanning each on its own earlier schedule. The address rule alone has no dependence on the logical key. This example tests addition of rank charges. It implements only an address rule. The distinction persists with $h,s$ of order $\log N/\log\log N$.

### What was checked

The [finite script](../checks/check_epoch_address_prediction.py) exhausts a small decision procedure on 128 server images and a shared-prefix example, uses rational probabilities on 495 collections of overlapping witness chains, reconstructs 1,728 coded read cases with a shared post-answer address, and checks offset multiplicities at two toy scales. These are checks of ingredients. The asymptotic, probabilistic and coding claims rest on the arguments above. [Independent reports](referee-reports.md#epoch-address-prediction-and-adaptive-certificates)
