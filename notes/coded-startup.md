# Startup from a short random seed, allowing encoded words

**Status.** AI-written, independently AI-refereed proof. No human or formal verification. This tests whether coding the initial array can avoid the small-seed obstruction in the [epoch construction](one-probe-epochs.md). The result concerns initialization randomness and an arbitrary initial database. It gives no superlogarithmic steady-state lower bound for standard ORAM.

## Model and result

Let $D=(D_1,\ldots,D_N)$ consist of $w$-bit words. For a fixed $b$-bit setup seed $s$, preprocessing is an arbitrary deterministic function $E_s(D)$ producing the *whole* initial state, a client state of $m$ bits and at most $2^a$ indexed server cells of $w$ bits. Use a fixed padded address space. Preprocessing time and storage writes are free. The online algorithm has fresh private randomness, may rewrite cells and use arbitrary encodings, and initially knows about $D$ only through this state. It cannot replay a setup transcript or use other advice depending on $D$ without counting it in the state. The setup seed is independent of $D$. Values of $s$ with zero probability can be discarded.

Assume exact read correctness (probability one, with terminating requests). For each fixed $D$ the observable grouped probe traces of any two length-$k$ read sequences have pairwise TV distance at most $\delta$. The cost below is the total count of probes over those reads. We only need their set of distinct addresses $U$. Additional observation of probe types or of setup can only strengthen the privacy requirement. We use no privacy comparison between *different* databases.

For $1\le k\le N$ and $\lambda>0$, all but a $2^{-\lambda}$ fraction of databases, under the uniform distribution on $N$ independent words, have the following property. For **every fixed reference read sequence** of length $k$,

$$
 (1+a/w)\,\mathbb E|U|+\frac{m+b+\lambda+a+1}{w}+1
 \ \ge\ (1-\delta)N2^{-b/k}. \tag{1}
$$

For $a=O(w)$, $w=\Theta(\log N)$, $m,b=\mathrm{polylog}(N)$, $\lambda=\log N$, negligible $\delta$ and $k=\max(1,b)$ (eventually $k\le N$), this forces $\Omega(N)$ expected total probes over $k$ reads. Even fresh unbounded online coins cannot recover a cheap start from *such an initialized state*. A polylogarithmic client can still create a high-randomness server encoding during setup.

### Coordinates determined by a set of initial cells

Fix $s$ and a set $A$ of $u$ physical addresses. Partition all databases by their $m$-bit initial client state and the initial contents of $A$ under $E_s$. There are at most $2^{m+uw}$ nonempty classes. For the class containing $D$, let $F_s(D,A)$ be the set of logical coordinates constant throughout the class. Every class with at least $d$ fixed coordinates has at most $2^{(N-d)w}$ databases, irrespective of *which* coordinates are fixed. Consequently

$$
 \Pr_D[|F_s(D,A)|\ge d]\le 2^{m+uw-dw}.
$$

The event is empty if $d>N$. Choose $d(u)=\lceil(m+b+\lambda+a+1+(w+a)u)/w\rceil$. At size $u$ there are at most $2^{au}$ possible sets. Union bound over those sets, at most $2^b$ seeds, and at most $2^{a}+1\le2^{a+1}$ possible sizes. Except on a $2^{-\lambda}$ fraction of databases, **simultaneously** for all $s,A$ one has $|F_s(D,A)|<d(|A|)$. Paying for the possible sets permits the eventual probe set to depend on the contents and on the individual database.

### Why an online read fixes its coordinate

Fix a successful trace of reads to a tuple $x$, and set $A=U$ for that trace. Under the actual setup seed all $x_j$ belong to $F_s(D,A)$ almost surely. Indeed, start the same query tuple with the same online coins on any database in the same class. The initial client and all cells it will first probe in $A$ agree. Adaptive reads, writes and outputs therefore agree throughout, by induction. Exact correctness implies that the databases agree on every returned word. Formally, for a fixed seed in the support, discard the null set of tapes on which any of the finitely many databases or length-$k$ tuples has a wrong answer or fails to terminate. This is the step that uses zero error. The observations in this argument concern a single simulated execution. The actual adversary need not see the contents or the coins.

Now fix a database satisfying the simultaneous bound. For each ordered tuple $x$ of $k$ distinct keys, define the public-trace event that for *some* $s$, all $x_j\in F_s(D,U)$. Its actual probability is one, so its probability on the fixed reference workload on this same $D$ is at least $1-\delta$. The event can depend on this fixed $D$ when applying the definition of TV. Choose $x$ uniformly without replacement independently of the reference trace. Given $U$, one seed explains a fraction at most $(d(|U|)/N)^k$ since sampling without replacement can only decrease the all-in-a-set probability. Thus

$$
 1-\delta\le \mathbb E\min\{1,2^b(d(|U|)/N)^k\}
 \le 2^{b/k}\,\mathbb E[d(|U|)]/N .
$$

Inserting the ceiling bound proves (1).

## Allowing incorrect answers with negligible probability

Keep the model above, but let the probability of any incorrect answer during the $k$ reads be at most $\eta>0$ for every fixed database and read tuple. Assume calls still terminate. A returned failure symbol counts as incorrect. Choose $0<\theta<1/2$ with $v=(1-\theta)w-h_2(\theta)>0$, where $h_2$ is binary entropy in bits. Set $\gamma=\sqrt{\eta/\theta}$. For at least a $1-2^{-\lambda}-\gamma$ fraction of databases, every fixed reference workload satisfies

$$
 \frac{w+a}{v}\,\mathbb E|U|+\frac{m+b+\lambda+a+1}{v}+1
 \ge (1-\gamma-\delta)N2^{-b/k}. \tag{2}
$$

In particular the same $\Omega(N)$ batch startup cost holds with negligible correctness error under the parameter choice following (1), for example with $\theta=1/4$.

*Counting.* In each class determined by $s,A$, replace $F_s$ by $F_s^\theta$, the coordinates for which some value has frequency at least $1-\theta$ in the class. For the uniform distribution on that class, any such coordinate has entropy at most $h_2(\theta)+\theta w$. Encode the error indicator relative to its most frequent value and, on error, the whole word. By entropy subadditivity a class with at least $d$ such coordinates has size at most $2^{Nw-dv}$. The same union bound now gives $|F_s^\theta(D,A)|<d_\theta(u)=\lceil(m+b+\lambda+a+1+(w+a)u)/v\rceil$ for every seed and set, outside a $2^{-\lambda}$ fraction of databases.

*Certification on average.* Take $D$ uniformly random, choose $x$ uniformly from ordered distinct tuples independently, and run the actual workload. Condition on $x$, the actual setup seed, the independent fresh online tape, the actual union $U=A$, and the initial client state and cell contents on $A$. The database is uniform on the resulting class. To see why conditioning on $U$ does not further shrink the class, start from any database in the class with those fixed inputs and tape. Its execution follows the identical probes and produces the identical outputs, by induction from the first probe. Before imposing this execution event all databases were equally likely. Thus if *any* requested coordinate is outside $F_s^\theta(D,A)$, the conditional probability of at least one wrong answer is at least $\theta$. Consequently the unconditional probability of this noncoverage is at most $\eta/\theta$.

For all but a $\gamma$ fraction of databases, the actual noncoverage probability averaged over $x$ and the coins is at most $\gamma$, by Markov. Fix such a database satisfying the simultaneous counting bound. The event that *some* seed covers $x$ in $F_s^\theta(D,U)$ has actual probability at least $1-\gamma$ averaged over $x$. For each fixed $x$ transfer this event to the same fixed reference law by TV and then average, losing at most $\delta$. The tuple counting and first-power inequality used for (1) now give (2).

## Comparison and remaining gap

Damgård, Meldgaard and Nielsen study secret randomness consumed by a simulation. Their Theorems 2–3 give a per-read bound under their data-oblivious restriction, and Theorem 4 treats a data-non-oblivious simulator with a per-read probe cap. Equation (1) controls a different resource, the support size of **setup** randomness, with unrestricted online coins and an expected batch cost. Equation (2) allows statistical correctness error as well. I read their randomness arguments in Sections 7–8 and did not establish novelty for (1). [Perfectly Secure Oblivious RAM Without Random Oracles](https://www.iacr.org/archive/tcc2011/65970142/65970142.pdf)

A large private position map counts toward $m$. A client holding all data makes the additive $m/w$ term at least $N$. Linear scan pays the startup cost directly. A free external random function available to setup and to the online client would add shared state outside the model. The Krapivin–Shi construction uses fresh hidden clone placements at rebuild, and counts larger block transfers. Its setup does not provide the short-seed hypothesis here. There is no reason an arbitrary small-block ORAM should have low setup randomness or return to such a state at recurring times. Proving (1) once does not justify charging it repeatedly. [Krapivin and Shi, Sections 2.1 and 4](https://eprint.iacr.org/2026/2419)

The [finite check](../checks/check_word_routing.py) enumerates some nonlinear and linear encodings and checks the class-size and query-coverage steps. It gives finite evidence. [Independent AI referee report](referee-reports.md#review-of-one-probe-epochs-and-page-transfer)
