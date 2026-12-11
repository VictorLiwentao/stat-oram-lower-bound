# Predicting where an ORAM will read old writes

**Status.** AI-written and independently AI-refereed proof. No human or formal verification. The result concerns statistical online ORAM with arbitrary encoded words. It gives a superlogarithmic bound under a restriction on how reads find their addresses, and an address-prediction tradeoff for unrestricted reads. The general superlogarithmic probe bound is open.

## Statements

Use $N$ logical words, physical and logical word size $w=\Theta(\log_2 N)$ with $w\ge\log_2 N$, $a=O(w)$ address bits and at most $m=\mathrm{polylog}(N)$ private bits between requests. The machine is online. It may code, copy and mix words, preprocess randomly without charge, draw fresh independent coins, and adapt probes and writes. The entire state available to a request consists of the private state, its input, the public request index, fresh coins, and cells read by counted probes. In particular there is no free history replay, external random function or advice depending on the database. Any retained data-dependent clock or counter is charged to private state. The read output point is algorithmically designated, including the last contributing probe. We charge all online server probes, including maintenance. The observer sees the lists of addresses grouped by request. Flags can be added. Contents stay private. For any two fixed length-$N$ workloads the views have TV distance at most negligible $\delta$. For each fixed workload, the probability of any wrong answer is at most negligible $\eta$. Assume termination and finite mean costs, and start with zeros. Logs are base two.

**Theorem 1 (read lists).** Suppose that up to the point of determining a read answer the addresses used by that read belong to a list of at most $N^{.02}$ candidates, possibly with repetitions, computed from the pre-request private state, time, query key and fresh coins. Allow an exception for requests costing more than $N^{.02}$ probes. The answer and all writes may depend on the replies, and maintenance after the read answer is determined may be fully adaptive. Then some fixed length-$N$ workload has expected amortized cost
$$
             \Omega\left(\frac{\log^2 N}{(\log\log N)^2}\right).
$$
In particular the theorem covers reads with one nonadaptive address batch and any number of adaptive maintenance probes after answering. Writes have no round restriction. The premise also permits adaptive decision trees whose address union for fixed state, key and tape has the specified size on short executions.

Here is a stronger dichotomy. Set $M=\lfloor N^{.4}\rfloor$, $K=\lfloor N^{.02}\rfloor$. The workloads below alternate $M$ distinct-key writes with $M$ reads. Each write uses a new key in public order and a fresh independent uniform word. Use $\lfloor N/(2M)\rfloor$ complete blocks and pad to $N$ with reads of key zero. At a read batch in the last half of the complete blocks, fix an epoch of $k\ge N^{.75}$ consecutive writes with the intervening reads, ending before that batch. Suppose there are at most $2k/(\log N)^8$ requests strictly between the epoch and batch. Here we take epochs made of complete blocks or ending with the writes immediately before the batch. Read keys before the batch are zero. In the batch use independent uniform keys from the $k$ written keys. Complete the rest with the same writes and zero-key reads. Denote this law by $\mathcal W$. Let $U$ be the addresses probed during the epoch, excluding any probed strictly between its end and the batch. Define
$$
 d=\left\lfloor\frac{.002\log N}{\log\log N}\right\rfloor .
$$

**Lemma 2 (one epoch, general reads).** Assume expected amortized cost at most $(\log N)^2$ on every fixed workload. At each batch row $t$, a predictor may see the whole public prefix view, an arbitrary $N^{.1}$-bit summary of the actual pre-request situation, the current key and the entire fresh tape for this request. The summary may depend on hidden memory and all the past, and must be fixed before the new key and tape. The output is a list of at most $K$ addresses. The prediction rule is a fixed measurable function of the stated inputs. It may depend on the epoch, algorithm and workload law. A uniformly sampled batch row has probability at least $1/2$ for large $N$ of at least one of these events:

* its complete cost exceeds $K$,
* it probes more than $d$ distinct cells of $U$,
* before determining the answer it probes some cell of $U$ omitted from the list.

The lemma requires that the epoch, intervening gap and batch have expected probe counts at most a fixed constant times $2k(\log N)^2$, $2k/(\log N)^6$, and $M(\log N)^2$, respectively. Below we specify exactly how to obtain the needed bounds when the algorithm front-loads work. The public view is additional predictor input only. The machine itself still has just the state and inputs specified above.

## Proof of the one-epoch lemma

Let $X_t$ be the key in row $t$. Couple all alternative keys $x$ of row $t$ by using the same fresh request tape $R_t$ on their actual pre-request state, independently of that state and $X_t$. Only the actual key changes the continuing execution. These are mathematical experiments. Correctness of all $Mk$ answers simultaneously holds except with probability at most $Mk\eta$ by fixing the workload prefix and each replacement key before averaging over the input distribution. Each alternative key was written during the epoch and has not been overwritten.

For a realized row, form all $k$ predicted lists using the same summary, prefix and tape. Call a cell hot for that row if it occurs in more than $k N^{-.2}$ of the lists. There are at most $K N^{.2}$ hot cells per row. In each list let $C_{tx}$ be its set of non-hot addresses. We will show that the actual probe list rarely hits a member of $C_{t X_t}$ that recurs often for the same key in other rows.

### Why repeated cold predictions would leak the keys

For each pair $(x,z)$ of key and address let $p_{txz}$ be the probability of $z\in C_{tx}$ over a fresh tape with the realized summary and prefix at $t$. This number is determined by those predictor inputs. For a fixed pair the indicators minus their conditional means form bounded martingale differences. Except with negligible probability, simultaneously for every pair,
$$
 |\{t:z\in C_{tx}\}|\ge M N^{-.05}
       \quad\Longrightarrow\quad
 \sum_t p_{txz}\ge M N^{-.05}/2.
$$
Indeed the one-sided Azuma bound is $\exp(-\Omega(MN^{-.1}))$ and the number of pairs is polynomial. Hence for such a pair at least a fraction $N^{-.05}/4$ of rows have $p_{txz}\ge N^{-.05}/4$.

There consequently exists a selection of $F=\lceil N^{.06}\rceil$ row indices, with repetitions allowed, hitting this latter set for every recurrent pair. Sample with replacement and union bound. Use the selected row indices and their summaries as a description of a relation $G$ on keys and addresses. From the **observed** prefix for each selected row and the supplied summary, include every pair with $p_{txz}\ge N^{-.05}/4$ in that row. These probabilities define an information-theoretic event on finite transcripts and descriptions. Computability of the thresholds is unnecessary. The public algorithm can be given arbitrary defaults for invalid summaries. For each fixed address $z$,
$$
 |\{x:(x,z)\in G\}|\le 4 F k N^{-.15}.
$$
This follows by averaging the non-hot degree bound over tapes at each selected row. The definition of non-hot must be applied on each tape before averaging. No random tape has to be supplied as advice.

Consider the event that **some** such description makes at least $M/16$ actual short rows hit a related address for their actual key. Compare the joint law of batch keys and complete view to one with an independent reference view (take a fixed length-$N$ input). The distance is at most $\delta$ by mixing the fixed-input guarantees. In the independent experiment fix the entire view and one description. The relation is now fixed. Each short row hits with probability at most $4 K F N^{-.15}=o(1)$ over its independent uniform key, independently across rows. A binomial tail or a union bound over subsets gives $\exp(-\Omega(M\log N))$ for the event for that description. There are at most $2^{F(\lceil N^{.1}\rceil+\lceil\log M\rceil)}$ descriptions, so even existential choice after seeing the execution costs a negligible probability. Transfer the **one union event** by TV. It follows that the expected number of short rows hitting an often recurring non-hot prediction for the actual key is at most $M/16+o(M)$.

### From many alternatives to a short encoding

A full-column recurrence test would depend on future rows. Substituting an independent key for the actual key under such a test would be unjustified.

Call an entry $(t,x)$ good if it avoids all three events of the lemma on its counterfactual execution and passes the following forward test. For every non-hot cell $z$ of $U$ probed through the answer, fewer than $M N^{-.05}$ **strictly earlier** rows have $z\in C_{\cdot x}$. Rejecting on this forward test implies the full-column recurrence just bounded on the actual trace. Goodness with this definition depends only on the past, tape and trial key. The actual key is independent of the first two. If the conclusion of the lemma failed, the expected number of good entries would exceed $(1/2-1/16-o(1))Mk$.

Remove from each good answer path all row-hot cells, all cells outside $U$, and any cells already touched in earlier actual batch rows. The remaining set $B_{tx}$ has size at most $d$. In each key column a cell occurs in at most $\lceil M N^{-.05}\rceil$ of these sets by the forward test. A key with at least $M/8$ good rows therefore has at least $N^{.05}/(32d)$ pairwise disjoint such sets for large $N$. Greedily keep one set and delete it and all intersecting sets. Empty sets are allowed. The expected number of keys with at least $M/8$ good rows is at least $(1/4)k$ for large $N$.

Independently sample each distinct epoch address with probability $p=(\log N)^{-6}$. Conditional on the whole experiment so far, a disjoint set is contained in the sample with probability at least $p^d\ge N^{-.012}$, independently for the chosen sets. The chance of missing every set for one such key is at most $\exp(-N^{.038}/(32d))$. Union bound over keys. This sampling is only for an encoding proof.

Give an encoder and decoder the entire state immediately before the epoch and the actual fresh tapes of the batch as shared side information. They are independent of the $kw$ fresh uniform write bits. Send the following data using fixed word and address widths and length prefixes.

1. The sample of epoch addresses and their **end-of-epoch** contents. Also send every row-hot address that belongs to $U$, with its end-of-epoch word. The expected number of pairs is $O(pk(\log N)^2+MK N^{.2})=o(k)$.
2. The addresses and final words of all cells touched in the gap. Send the batch's actual probe addresses and post-probe words in order, with row boundaries, so the decoder can apply precisely the earlier actual patches for any chosen row. These have expected total size $o(kw)$ bits by the cost hypotheses. Send every pre-row private state, another $Mm=o(kw)$ bits.
3. For every key with a captured good row, send its index $t$ in the batch using $\lceil\log M\rceil$ bits, with a $k$-bit mask identifying these keys. Send all other written words literally.

For a selected key start from the pre-epoch memory, apply the sent epoch cells followed by the gap and earlier batch patches, then simulate its nominated row on that key with the supplied initial private state and tape. All first reads before the answer see the correct words. A changed cell that matters is either patched, hot, or in the captured set. Inductively even adaptive probes follow the same path. The decoder needs neither a membership bitmap for the entire epoch nor the predictor summaries. It uses just one nominated row per recovered word. On a correctness failure of any counterfactual answer use a flagged literal encoding instead. The cost of this exception in expected savings is negligible.

Counts can be sent in $O(\log(2+\text{count}))$ bits with standard self-delimiting integers and row delimiters in linear total length. Jensen and the expected costs give $o(kw)$ overhead. Each captured key saves $w-\lceil\log M\rceil\ge .59w$ bits for sufficiently large $N$. The expected prefix-free description length is strictly below $kw$, contradicting conditional entropy. This proves the lemma.

## Summing the scales

Here and below a read answer is taken at an algorithmically designated output point, before any purely subsequent maintenance. One may always designate the end of the request. The predictor's list need cover only the addresses through the output point, on the short executions specified by Theorem 1.

Use the alternating-block timeline above. Put $B=\lceil(\log N)^{10}\rceil$. Index the read batches of complete blocks by $j=1,\ldots,J$. For a batch in the last half and each integer power $h$ of $B$ with
$$
             2N^{.75}\le hM,\qquad h\le J/4,
$$
take the interval from the start of block $j-h+1$ through the writes of block $j$, deleting from its right end the analogous interval with $h/B$ blocks. Thus the epoch is $h-h/B$ complete blocks and the gap is $2M(h/B)-M$ operations. These epochs are disjoint for a fixed $j$. For $k=M(h-h/B)$ the gap is at most $2k/(\log N)^8$ for large $N$. There are $H=\Theta(\log N/\log\log N)$ scales. The address sets $U$ for a fixed batch are pairwise disjoint since later probes before the batch exclude a cell from every earlier epoch.

We detail a truncation to avoid transferring an unbounded cost by TV. Suppose every fixed workload has expected total probes at most $N(\log N)^2$. Stop exactly upon reaching the $N^4$th probe, preserving already output answers and answering outstanding and future requests with zero. The modified view is obtained by cutting the transcript and padding the lists with empty suffixes. A public probe counter uses $O(\log N)$ more private bits. This increases the error probability to at most $\eta+(\log N)^2/N^3$. Even multiplied by $Mk\le N^{1.4}$ this is $o(1)$, which suffices for the literal escape in the proof. For a list algorithm, before the forced end the original predictor works on ordinary short requests. Treat a cut request and all suppressed requests as exceptions to its coverage on that rare event.

Fix the zero-input reference view law for the truncated algorithm. Average any interval cost over $j$ in the last half. Each time position belongs to at most $h+1$ of the length-$2k$ epochs at that scale and at most $h/B+1$ gaps. The analogous multiplicity for read batches is one. Consequently averaged reference costs are $O(k(\log N)^2)$, $O(k(\log N)^2/B)$ and $O(M(\log N)^2)$, respectively. The expected costs for the corresponding laws $\mathcal W$ differ from the reference costs by at most $N^4\delta$ for each interval. By Markov's inequality, for a constant fraction of the batch-scale pairs all three estimates hold with fixed constant factors. In the one-epoch proof fixed constant factors in the three cost hypotheses change only $o(kw)$ terms. Equivalently one can run the proof with the three bounds multiplied by a common sufficiently large constant. The gap bound then has slack of two log powers.

For each such pair the fraction of long rows in expectation is $O((\log N)^2/K)=o(1)$. Under Theorem 1's list premise, Lemma 2 forces at least $M/3$ rows in expectation with more than $d$ distinct probes into $U$. This is a bounded, entirely observable statistic of the transcript, including the exclusion of the gap. Its expectation transfers back to the reference with loss at most $M\delta$. For any fixed batch, summing the resulting probe charges over scales is legitimate by the disjointness of the $U$ sets. Summing over batches gives expected reference cost $\Omega(JMHd)=\Omega(N(\log N/\log\log N)^2)$. The original execution has at least the truncated cost. If some workload already cost more than $N(\log N)^2$, the conclusion was immediate.

## A necessary condition without an address-list assumption

Suppose the worst fixed-workload expected amortized cost is $o((\log N/\log\log N)^2)$. In the same experiment the average fraction of rows with more than $d$ distinct probes into $U$, averaged over batch-scale pairs, is $o(1)$. This follows by the same disjointness and bounded-statistic comparison. Thus for the capped process there is a pair meeting the cost bounds with both the long and the many-hit fractions $o(1)$. Apply the lemma to **any** permitted predictor. Even given $N^{.1}$ bits selected from the hidden state before the query and the entire public past, plus the query and fresh tape, its $K$ guesses miss an address of the relevant epoch before the answer with probability at least $1/2-o(1)$. The bounded miss-probability conclusion transfers from the capped process to the original by coupling up to truncation, extending summary and prediction rules arbitrarily after a cut. Local uncapped expected costs need not transfer. The pair can be chosen before the rule. The workload in this conclusion uses a random independent key in the indicated epoch on each batch row.

For instance, let $Z$ be the ordered sequence of distinct $U$ addresses first probed through the answer on a uniformly chosen batch row, and use a special symbol on a long row or one with more than $d$ hits. Condition on the row, the public prefix, the summary, the query and its fresh tape. Enumerate all conditional atoms of $Z$ of probability at least $N^{-.01}$ and predict the union of their addresses. Its size is at most $d N^{.01}\le K$. Therefore with probability at least $1/2-o(1)$ the realized atom has conditional surprisal at least $.01\log N$. The resulting conditional Shannon entropy is $\Omega(\log N)$ bits. Probabilities here use the joint workload-and-machine distribution, not independent random inputs for the prediction and the realized query.

**Where the proof stops.** A general adaptive algorithm may read an earlier server word and use all its bits to select an address. That gives up to $2^w$ alternatives, beyond the list size. A single hidden word could steer probes into many epochs. The entropies above are marginal and the alternative workload laws differ by epoch. Adding them as independent costs would be unjustified. The proof transfers only observable probe counts to a common law.

## Comparisons

A full private position map or an all-data client exceeds the private state allowance. A free independent private random function could be supplied to the entropy decoder. The problem would be letting the observer reproduce predictions depending on this oracle from only a short summary and the public trace. A scan satisfies the cost lower bound. Recursive Path ORAM and the repository's packed construction follow secret labels obtained by probing the server, and no short-list property for them is asserted. Krapivin--Shi use wide blocks and linked clones. Their probes transfer more bits than a word, and the single-word sampling calculation charges every transferred word. [Packed construction](packed-label-routing.md) · [Krapivin and Shi](https://eprint.iacr.org/2026/2419)

Cash, Drucker and Hoover's abstract gives a square-root tradeoff for one-round balls-in-bins ORAM without duplication and describes restricted extensions. Here the storage encoding is arbitrary and the address-list restriction is on reads, including for a machine with adaptive writes. Only their abstract was used. No priority claim is made. [A Lower Bound for One-Round Oblivious RAM](https://eprint.iacr.org/2020/1195)

The [second note](adaptive-address-certificates.md) permits growing adaptive dependence and uses a longer polynomial horizon. See the [referee reports](referee-reports.md#epoch-address-prediction-and-adaptive-certificates) for what was checked.
