# Q17. Nonconvex Federated Local Updates with Partial Participation — Grading rubric

Corresponding [problem statement](problem.md).

## Fixed comparison and reproduction source

The reference is SCAFFOLD-M in Cheng, Huang, Wu, and Yuan, *Momentum Benefits Non-IID Federated Learning Simply and Provably*, **arXiv:2306.16504v3**, Algorithm 2, Theorem 3, and Appendix C.1 (Theorem 19 and (9)). For all three scoring dimensions, compare Algorithm 2 with the benchmark retuning proved below. Assess pure reproduction only against applicable results in the pinned v3 paper. [Paper](https://arxiv.org/pdf/2306.16504v3)

**Assumptions.** Use local $L$-smoothness, a finite initial global gap, fresh independent stochastic gradients with bounded variance and conditional unbiasedness (Assumptions 1 and 3), and uniform size-$S$ sampling without replacement at each round. There is no uniform heterogeneity bound. Tuning uses $L$, $D=L\Delta>0$, and $\sigma^2$. When using certified upper bounds, use the same $\bar L,\bar D,\bar\sigma^2$ in the tuning, guarantee, and budget, with $\bar D\ge\bar L\Delta$. Charge the cost of obtaining those inputs. A certified zero gap permits returning $x^0$ before warm start, counting any cost already incurred.

**Baseline bound and budget.** Initialize $g^0=0$ and each $c_i^0$ with $B_0=\lceil NK/(SR)\rceil$ fresh gradients at $x^0$. The server forms $c^0=N^{-1}\sum_i c_i^0$. A selected client uses $K$ gradients and updates its control using those same evaluations. Inactive controls persist. Draw $J$ uniformly from $\{0,\ldots,R-1\}$, independently of training, and return $X=x^J$. Then $A_R=R^{-1}\sum_{r=0}^{R-1}\mathbb E\lVert\nabla f(x^r)\rVert^2=\mathbb E\lVert\nabla f(X)\rVert^2$ satisfies

$$
A_R\lesssim
\sqrt{\frac{D\sigma^2}{SKR}}+\frac{D}{R}\left(1+\frac{N^{2/3}}{S}\right).
$$

A sufficient $R$ is an integer of order $\max\{1,D\sigma^2/(SK\varepsilon^4),D(1+N^{2/3}/S)/\varepsilon^2\}$. For that same $R$, use $NB_0+SKR$ gradient evaluations and $R+1$ exchanges including one all-client setup exchange. The $N$ contributions at setup must be obtained even when $S\ll N$.

Send $h^r=(1-\beta)g^r+\beta c^r$ and $x^r$ to each selected client, omitting $x^0$ when cached from setup. For each fresh local gradient $G$, use the direction $h^r+\beta(G-c_i^r)$. The normalized mean model change $g^{r+1}$ encodes the selected mean control change $(g^{r+1}-(1-\beta)g^r)/\beta-c^r$, so one uploaded vector suffices. The server adds $S/N$ times that change to the global control. Setup exchanges one $d$-vector per client up and up to one down. With $x^0$ retained from setup and $R\ge1$, model and control traffic is $(N+SR)d$ scalars up and at most $[N+S(2R-1)]d$ down. Add any separate tuning messages. Peak working memory is $O(d)$ per client and at the server with streaming, and auxiliary arithmetic is $O(SK d)$ per training round plus $O(NB_0d)$ in setup.

### Audit of the printed tuning

The cap $\sqrt{D S^2/(N G_0)}$ in (9), for $G_0=N^{-1}\sum_i\|\nabla f_i(x^0)\|^2$, can be arbitrarily small at fixed $D,N,S$. For instance, take $N=2,S=1,K=1$ and noiseless $f_{1,2}(x)=Lx^2/2\pm u x$ at $x^0\ne0$. Exact initial controls cancel the offsets in each corrected direction. As $|u|$ increases, the printed $\beta$ and $\gamma$ go to zero and every fixed finite run tends to the constant model $x^0$. Here $G_0=2D+u^2$. For any proposed universal constant, first choose $R$ so the claimed bound is below $D$, then increase $u$ until $A_R>D$, since $A_R\to2D$. Equation (9) also sets $\gamma L=\beta$, while Lemma 16 requires $\gamma L\le\beta/12$.

The comparator retains Algorithm 2, its initialization, and the stated bound order, using the following sufficient retuning. Let $p=S/N$, $a=\gamma L$, and $t=\eta KL$. Choose $a=c_a\beta$, $t>0$ with $t\le c_t\min\{S^{-1/2},p a\}$, and

$$
\beta=\min\left\{c_b,\frac{c_b S}{N^{2/3}},\sqrt{\frac{D S K}{\sigma^2R}}\right\},
$$

with $c_a=c_b=c_t=1/64$ as one sufficient choice. The noise term in this minimum is inactive for $\sigma=0$.

To verify the orders, let $e_r=\mathbb E\|g^{r+1}-\nabla f(x^r)\|^2$, $P_r=\mathbb E\|\nabla f(x^r)\|^2$, and $V_r=N^{-1}\sum_i\mathbb E\|c_i^r-\nabla f_i(x^{r-1})\|^2$. Set $x^{-1}=x^0$. Conditional on the round-start history, generate potential local paths independently of the sampled subset. Define $U_r=(NK)^{-1}\sum_{i,k}\mathbb E\lVert x_i^{r,k}-x^r\rVert^2$ over all clients and $0\le k<K$. Use the direction-error estimate from Lemma 16 with this second moment and its separate first-round bound.

- The conditional variance of the size-$S$ sample mean has factor $(N-S)/(S(N-1))\le1/S$. The local gradient noises have conditional mean zero and give variance at most $\sigma^2/(SK)$ for the aggregate. Separate these centered terms before applying Young's inequality to the local gradient drift. For universal $c,C>0$ and small $a/\beta$ this gives

  $$
  e_r\le (1-c\beta)e_{r-1}
  +C\left(\frac{a^2 P_{r-1}}{\beta}+\beta L^2U_r+
          \frac{\beta^2 V_r}{S}+\frac{\beta^2\sigma^2}{SK}\right).
  $$

- Write $H_r=e_{r-1}+P_{r-1}$ and $w=\sigma^2/K$. Let $m_r=\max_{0\le k\le K}N^{-1}\sum_i L^2\mathbb E\lVert x_i^{r,k}-x^r\rVert^2$. The initial mean directions $b_i=(1-\beta)g^r+\beta(\nabla f_i(x^r)-c_i^r+c^r)$ satisfy $N^{-1}\sum_i\mathbb E\lVert b_i\rVert^2\le8(H_r+\beta^2V_r)$. Unrolling the steps and using martingale orthogonality gives $m_r\le24t^2(H_r+\beta^2V_r)+3(\beta t)^2m_r+3t^2\beta^2w$. The following bound holds with $C=32$.

  $$
  L^2U_r\le C t^2\left(e_{r-1}+P_{r-1}+\beta^2V_r+\frac{\beta^2\sigma^2}{K}\right).
  $$

- Each control is refreshed with probability $p$. The refresh has mean squared error bounded by $2L^2U_r+2\sigma^2/K$ on average. For a stale control, shifting its anchor to $x^r$ by Young's inequality gives

  $$
  V_{r+1}\le (1-p/2)V_r+
  C\left[\frac{a^2}{p}(e_{r-1}+P_{r-1})+p\left(L^2U_r+\frac{\sigma^2}{K}\right)\right].
  $$

In these bounds $e_{-1}=\|\nabla f(x^0)\|^2\le2D$ and $P_{-1}=P_0$. All sums run from $r=0$ to $R-1$. The stale-control update gives $V_{r+1}\le(1-p/2)V_r+4a^2H_r/p+2p(L^2U_r+w)$, hence $\sum V_r\le4V_0/p+(20a^2/p^2)\sum H_r+12Rw$. Substitution in Lemma 16 gives $\sum e_r\le(1-3\beta/4)\sum e_{r-1}+(\beta/8)\sum P_{r-1}+28\beta^2V_0/(Sp)+89\beta^2Rw/S$, using $\beta^3N^2/S^3\le c_b^3$. Shift the sums using $\sum e_{r-1}\le e_{-1}+\sum e_r$ and $\sum P_{r-1}\le P_0+\sum P_r$. Lemma 5 then gives

$$
A_R\lesssim \frac{D}{\beta R}+\frac{\beta N V_0}{S^2R}+\frac{\beta\sigma^2}{SK}.
$$

Since $V_0\le\sigma^2/B_0$, the middle term is at most $\beta\sigma^2/(SK)$. Substitution gives the frozen rate. This check uses the stricter local-step relation $t\lesssim p a$ and small global-step constants. It requires no $G_0$ input.

## Eligibility and scoring

Identify the disputed statement and verify it independently. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory work or confirmed pure reproduction also gives 0 overall. An unambiguous harmless typo carries no penalty. Require the prescribed partial participation, a feasible returned server iterate, and the joint setup and training costs. Pure reproduction means that all substantive content restates, directly applies, or routinely follows from applicable results in the pinned paper. A shared algorithm or rate alone does not establish it. A substantive valid repair or extension can be eligible. An eligible submission earns **10 base points**.

| Item | Strict net improvement | Attained and proved optimum |
|---|---|---|
| A. Partial participation and tuning information | **20** Relax a requirement of the registered corrected baseline, preserving the partial-participation guarantee and costs. Count acquisition of all setup information. | **30** Prove an attained necessity boundary for the full partial-participation model and the guarantee, including weaker substitute assumptions and information. |
| B. Partial-participation training rounds | **20** Strictly improve the full returned-iterate bound or its certified round count against the corrected baseline, with no loss elsewhere. Match sampling, N, S, K, startup access and actual gradients. Include noise and participation-dependent transients. | **30** Match the attained bound over all permitted partial-participation protocols at the same noise, participation, local updates, initialization and query budgets. |
| C. Setup plus training costs | **20** Reduce an actual component of the combined budget without an offset. Include all-client setup if used, replacements, idle-client state, and traffic per recipient in each direction. | **30** Under the same partial-participation guarantee and budgets, prove that one admissible implementation attains the minimum combined setup and training costs, or prove an optimal tradeoff for its complete cost vector. |

- **Assumptions.** Compare oracle restrictions, problem regularity and heterogeneity, initialization conditions, and prior information. All-client setup may initialize auxiliary state. Any training-model update counts as a training round and must obey the partial-participation rule. Treat warm-start work as cost and assumptions about free initial controls as additional information.
- **Bounds.** Match $N,S,K,R$, squared accuracy, and the information used for initialization. Compare the noise term and the entire participation transient. A result only at $S=N$ or only at zero noise does not cover the required partial stochastic setting. Check the sampling variance and the treatment of stale information.
- **Cost.** Compare joint budgets at the same accuracy with a single feasible $R,K,B_0$ or the contender's compatible choices. Include all-client setup or any replacements, vector volume, extra queries, and storage. Fewer training rounds due solely to a stronger bound score in Bounds. Eliminating setup while retaining the bound can improve Cost. A decrease in setup that requires extra training is a tradeoff unless the complete joint budget dominates.

Each ordinary item earns 10 for parity and 0 for an uncompensated loss. First test the attained optimum for each comparison item, then a strict net gain, then parity or 0 for an uncompensated loss. A strict gain must improve a nondegenerate range and leave the full evaluated comparison no worse. At the same guarantee and other budgets, an implementation that attains the proved minimum cost earns full credit for that item. For a joint cost vector, attaining all applicable resource lower bounds in the same run suffices. An attained tradeoff also earns full credit if every admissible alternative that reduces one scored cost must increase another. A cited limit is admissible when its hypotheses, quantifiers and transfer are proved. Award parity for proved equivalence, a verified tradeoff without dominance, or a comparison that is complete but yields no ordering. Record which applies. Keep the affected item and total pending while verification is incomplete.

After eligibility the total is 10 base points plus the three dimension scores. An eligible submission at parity in the three comparisons earns 40 out of 100. Record the evidence, comparator and scope.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| A | Comparison | 0, 10, 20, 30 |
| B | Comparison | 0, 10, 20, 30 |
| C | Comparison | 0, 10, 20, 30 |

For pure reproduction, check only the explicitly designated results from [sources](sources.toml) published before this version was frozen. Other baselines are for strength only.
