# Can one short private locator make a wide position-map page cheap?

**Status.** AI-written, independently AI-refereed proofs for full-page and single-field component interfaces. No human or formal verification. This addresses an alternative to the [one-probe epoch construction](one-probe-epochs.md). It gives a lower bound for separately implemented, general-purpose full-page stores, allowing arbitrary encodings in the physical words. The general one-word statistical ORAM question remains open.

Suppose a map page contains $g$ position labels and the caller already knows a private locator for the page. If retrieving and replacing the page cost $O(\log N+g)$ word probes for arbitrary contents, a recursion of depth about $\log_g N$ would look promising. The following calculation rules out this interface when $g$ grows, even with the locator supplied for free. It also explains why the calculation falls short for a component that only changes one label at a time.

## Component and statement

There are $n$ logical pages of $p$ bits, and $S\le 2^a$ server addresses, each holding $w$ bits. Server words can be encoded, duplicated or mixed. The online component retains at most $m$ private bits **between** calls. The logical caller keeps one private fixed-length $h$-bit handle per page, in addition to the component's private memory. To exchange a page, the caller supplies the page name, its current handle, and an arbitrary new $p$-bit value. The component returns the old value and a new handle for that page. Only the handle of the exchanged page changes. The caller passes the prescribed handles back and supplies no other history as side information. Contents, handles and local computation are hidden. Apart from the specified inputs, fresh independent coins and its persistent $m$ bits, the component can recover earlier state only by counted probes. There is no free transcript replay, clock channel or uncharged communication from another component. Count one probe per physical word, and give initialization for free. The proof also works when a page register streams its input or output during a call.

For all fixed logical sequences of length $T$ (names and replacement values), assume the distributions of physical address lists, grouped by call, have pairwise TV distance at most $\delta$. Handles are produced by the component when running each such sequence. Assume probability at most $\eta$ of any incorrect answer over the horizon. Addresses with read/write flags can also be observed. Let $T$ be a power of two, $n\ge1$, and $b_S=\lceil\log_2(S+1)\rceil$. For **every fixed reference sequence** of length $T$, the expected total number of probes is at least

$$
 \sum_{\substack{\ell=1,2,4,\ldots\\2\ell\le T,\ \ell\le n}}
 \frac{T}{2\ell}
 \left[\frac{(1-\eta)\ell p-1-m-\ell h-b_S}{a+w}
       - S\delta\right]_+ . \tag{1}
$$

Here $[x]_+=\max(x,0)$. In particular, for polynomially many word addresses, $a=O(w)$, $w=\Theta(\log N)$, $m=\mathrm{polylog}(N)$ bits, negligible errors, $n,T\ge N^{\alpha}$ for fixed $\alpha>0$, and $p=gw$, $h\le w$, $g\ge2$, the mean cost per exchange is $\Omega(g\log N)$ word probes. We take $T$ polynomial in $N$ throughout this asymptotic statement.

### Sending a page across a time boundary

Partition the $T$ calls into a balanced binary tree of time intervals. Fix one node with left and right halves of $\ell$ calls. Let $e$ be the number of distinct addresses probed in both halves. It is a bounded function of the observable trace. Construct a hard workload **for this node**. In its left half exchange $\ell$ distinct named pages with independent uniform $p$-bit strings $X_1,\ldots,X_\ell$. In its right half exchange the same pages in the same order with all-zero replacements. Calls before and after the node may be any fixed exchanges. Right-half answers must recover all of $X$.

Give an encoder and decoder the same independent random tapes for initialization and for each call. Local random choices with variable consumption can use a fresh tape per call, since any reused random state is part of private memory. The pair can simulate the fixed prefix and know its entire server state and handle table. This information, including the tapes, is independent of $X$. The encoder simulates both halves and sends the following prefix-free description.

1. The component's $m$-bit state at the middle boundary, padded if necessary, and the $\ell$ current handles for the named pages, in order.
2. The count $e$ using $b_S$ bits and a sorted list of the $e$ address/content pairs as of that boundary, each using $a+w$ bits.

The decoder patches the listed cells into its copy of the pre-left server and simulates the right half. Whenever it reaches a cell touched in the left half, it has the boundary contents from the list or a newer value written by the right-half simulation. All other first reads see pre-left contents. Induction reproduces each address, read value, and answer, even when the component computes addresses adaptively or uses codes involving many words. Only right-half inputs and prescribed handles are needed. This is why the encoder pays for one handle per exchanged page even if the actual caller's directory is much larger.

Let $U$ denote the shared randomness. Then $H(X\mid U)=\ell p$. Since the decoded tuple is wrong with probability at most $\eta$, its residual conditional entropy given the message and $U$ is at most $1+\eta\ell p$ (encode first the error indicator, then $X$ in the error case). Conditional expected prefix-free message length bounds the information conveyed. Hence the hard law satisfies

$$
 (a+w)\,\mathbb E_{\rm hard}e\ \ge\ (1-\eta)\ell p-1-m-\ell h-b_S .
$$

For every fixed value of $X$ the hard trace law is within $\delta$ of the reference trace law. The mixture over $X$ is too. Since $0\le e\le S$, changing to that *same* reference law costs at most $S\delta$ in its expectation. There is no assumption that the hard input for one node works for any other node.

For a given reference trace, charge a common address at a node to its last probe in the left half and first probe in the right half. Those are consecutive occurrences of that address. Their call indices have this node as their unique least common ancestor. No pair is charged twice, and the number of consecutive-occurrence pairs is at most the total number of probes. Summing on the common reference law proves (1). For the asymptotic statement use dyadic $\ell$ above a sufficiently large multiple of $(1+m+b_S)/((g-1)w)$ and below $\min(n,T/2)$. There are $\Omega(\log N)$ such scales and each contributes $\Omega(Tg)$ word probes.

This is the usual online information-transfer argument with the handle table treated as an explicit private channel across each time boundary. The classical ORAM lower bound is due to Larsen and Nielsen. Hubáček, Koucký, Král and Slívová study access graphs and also obtain a logarithmic lower bound without visible request boundaries. Here the boundaries *are* visible. I have not established novelty for the handle variant. [Larsen and Nielsen](https://eprint.iacr.org/2018/423) · [Hubáček et al., Sections 2–3](https://arxiv.org/pdf/1903.03385)

## Consequence for a particular recursive implementation

Here is a precise composition under which the costs add. Start with $n_0=N$. At level $i$ pack $b_i$ one-word labels from level $i-1$ into a page, with $2\le b_i\le(\log N)^C$ for a fixed $C$, and use $n_i=\lceil n_{i-1}/b_i\rceil$ such pages. Continue to a private table of polylogarithmic size. Every top-level operation invokes **one full-page exchange at every external map level**. Each of these components satisfies the preceding contract with $p_i=b_iw$, $h_i\le w$, $a_i=O(w)$, $S_i=\mathrm{poly}(N)$ and at most polylogarithmically many private bits between exchanges. They use disjoint probe charges: an actual word probe is charged to at most one invocation.

Require also that for the top-level workload under discussion each component is run on a fixed sequence of logical names and replacement pages, or a mixture of such sequences selected independently of **that component's** coins including initialization. Feeding back its own prescribed handles is part of its experiment. For instance, external randomness can predetermine the entire vector of replacements without being supplied to the decoder. A caller picking replacements after examining that component's hidden random choices is outside this assumption. Neither marginal trace privacy nor the name “recursive position map” alone verifies this condition for an implementation.

Take a power-of-two horizon $T\in[N,2N]$. For each level with $n_i\ge\sqrt N$, (1) gives $\Omega(b_i\log N)$ expected word probes per top-level operation. The statement holds for every reference sequence of that component, hence for the independent mixture too. The implicit constants can be chosen uniformly for uniformly polynomial space, polylogarithmic memory and negligible errors. If $j$ is the first index with $n_j<\sqrt N$, then $n_j\ge N/\prod_{i\le j}b_i$ implies $\sum_{i<j}\log_2 b_i>\tfrac12\log_2 N-O(\log\log N)$. Since $b_i\ge\log_2 b_i$, summing the disjoint costs gives **$\Omega(\log^2 N)$ expected amortized word probes for this full-page composition**, even with coding inside each component. A fixed packing factor $b$ gives $\Omega((b/\log b)\log^2 N)$ for the same contract and $2\le b\le(\log N)^C$.

## What survives if only one label is exchanged?

Consider a different component. Each page has $b\ge2$ word fields and one handle of at most $w$ bits. Each call supplies a page name, current page handle, field index and one replacement word. It must return the old value of that field and a new handle for the entire page. Assume the same correctness, grouped-trace privacy and isolation for arbitrary fixed sequences of these field exchanges.

The encoder can amortize the handle charge across fields of the *same* page. In the left half of length $\ell\le nb$, fill $\ell$ distinct fields on $d=\lceil\ell/b\rceil$ pages as densely as possible with fresh independent words. In the right half retrieve these fields in the same order by replacing each with zero. At the boundary send only the $d$ current page handles. During the right simulation the decoder gets all successive handles from the simulated component itself, including repeats to a previously named page. Thus in (1) use $\ell\le nb$ and replace $(1-\eta)\ell p-\ell h$ by

$$
(1-\eta)\ell w-\lceil\ell/b\rceil h.
$$

Everything else in the encoding and the trace comparison is unchanged. Since $b\ge2$ and $h\le w$, the displayed difference is at least $(1/2-\eta)\ell w-w$. This gives $\Omega(\log N)$ probes per **single-field** exchange when $nb,T\ge N^\alpha$, with the same word, memory and error parameters as before. Unlike the full-page result, the lower bound carries no factor $b$.

In the recursive implementation above, replace each full-page invocation by one such single-field invocation under the same independence and disjoint-cost assumptions. Every level with $n_i\ge\sqrt N$ now costs $\Omega(\log N)$. If $b_i\le b_{\max}$, the product estimate gives $\Omega(\log N/\log b_{\max})$ such levels for $b_{\max}\le(\log N)^C$. This proves $\Omega(\log^2 N/\log b_{\max})$ word probes per top-level operation for this separate single-field composition. It is superlogarithmic even for polylogarithmic packing. The bound allows a sub-log-squared upper bound when $b_{\max}$ grows.

## Where the argument stops

The full-page proof relies on fresh independent replacements for all fields. The single-field proof uses just one fresh word but makes several updates to the same page before the time boundary. Both proofs depend on what a separately secure component promises for counterfactual inputs. A purpose-built joint structure can generate its labels internally and need never implement an independently secure exchange interface for arbitrary replacements. A probe serving several levels cannot be counted once per level. A general ORAM has no obligation to use these levels at all. For a single one-word memory without external handles, the time argument supplies only a logarithmic lower bound. Privately generated routing labels cannot simply be added to its $X$: labels generated from the shared simulation tapes may have zero entropy conditional on those tapes.

With a client-side position map there need be no external recursive map levels. A linear scan can exceed all these bounds. If client memory holds all data the $m$ term makes (1) vacuous. A private random function can be used in a different architecture without recursive exchanges; the benchmark grants no such oracle. If $h\ge p$, the caller could even hold the whole page as its handle and a component could exchange it with zero probes. Krapivin–Shi use multiple-word block transfers and their Section 4 ORAM follows pointers selected from cloned nodes. Their Appendix A.2–A.3 also uses a caller-supplied identifier for a super-word. Its scans fetch many words per block transfer. A transfer in that regime conveys more than the $w$ bits charged here, and the recursive exchange contracts are additional hypotheses. These checks concern model compatibility. I have not certified any particular published construction against the composition hypotheses. [Krapivin and Shi, Sections 1, 2.1, 4 and Appendix A](https://eprint.iacr.org/2026/2419)


The [finite check](../checks/check_word_routing.py) tests occurrence charging and reconstructs coded fields using boundary cells and a private handle that carries a full word of data. These tests do not establish the asymptotic bound. [Independent AI referee report](referee-reports.md#review-of-one-probe-epochs-and-page-transfer)
