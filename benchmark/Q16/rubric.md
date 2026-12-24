# Q16. Nonconvex Federated Local Updates with Full Participation — Grading rubric

Corresponding [problem statement](problem.md).

## Fixed comparison and reproduction source

The comparison is FedAvg-M in Cheng, Huang, Wu, and Yuan, *Momentum Benefits Non-IID Federated Learning Simply and Provably*, **arXiv:2306.16504v3**, Algorithm 1, Theorem 1, and Appendix B.1, especially Theorem 11 and (5). The pinned paper is the sole designated reproduction source, including its other results where they apply to the submission. [Paper](https://arxiv.org/pdf/2306.16504v3)

**Assumptions and tuning.** Use local objective smoothness, a finite global initial gap, and unbiased stochastic gradients with independent fresh draws and variance at most $\sigma^2$ (Assumptions 1 and 3). The descent proof uses the lower bound on $f$ through the gap. There is no uniform bound on gradient dissimilarity or on gradient norms. Write $D=L\Delta$, and $G_0=N^{-1}\sum_i\|\nabla f_i(x^0)\|^2$. Treat $L,D,G_0,\sigma^2$ as tuning inputs. When tuning with certified upper bounds, use them in the resulting guarantee and budget as well, with $\bar D\ge\bar L\Delta$ for the chosen smoothness bound $\bar L$. A finite $G_0$ at the given start is distinct from a bound over all $x$. Obtaining an upper bound is charged if it is not supplied.

The reference sets $g^0=0$ and uses fixed parameters within the run. For $D>0$, the cap and orders used in (5) can be read as

$$
\beta=\min\left\{c,\sqrt{\frac{D N K}{\sigma^2 R}}\right\},
\qquad
\gamma=\min\left\{\frac{1}{24L},\frac{\beta}{6L}\right\},
$$

$$
\eta K L\lesssim
\min\left\{1,\frac{1}{\beta\gamma LR},
\sqrt{\frac{D}{G_0\beta^3R}},\frac{1}{\sqrt{\beta N}},
\frac{1}{(\beta^3NK)^{1/4}}\right\}.
$$

Here $c\in(0,1]$ is an absolute constant, filling the omitted cap in the typeset (5). Terms with zero denominator in these upper limits are inactive. At a certified zero gap the initial model already suffices. For fixed positive noise bound and fixed problem and local-work parameters, a positive horizon-independent local step is admissible once $R$ is sufficiently large.

**Bound.** Draw $J$ uniformly from $\{0,\ldots,R-1\}$, independently of training, and return $X=x^J$. Its expected squared gradient is $A_R:=R^{-1}\sum_{r=0}^{R-1}\mathbb E\lVert\nabla f(x^r)\rVert^2$, which satisfies

$$
A_R\lesssim \sqrt{\frac{D\sigma^2}{NKR}}+\frac{D}{R}.
$$

A sufficient training budget is $R$ of order $\max\{1,D/\varepsilon^2,D\sigma^2/(NK\varepsilon^4)\}$ when $D>0$, with a sufficiently large universal constant and integer rounding. This is a squared-gradient guarantee for a selected iterate.

**Cost realization.** There are $NK$ fresh evaluations per round, $NKR$ in total, and zero initialization evaluations with supplied tuning inputs. Each client uploads one $d$-vector. Once $x^0$ is shared, the server can broadcast the round direction alone, because all clients have the previous model and can form the new one using $\gamma$. Allow one initial model broadcast if needed, which can be the first round's downlink. The training vectors use at most $NdR$ scalars in each direction, counted per recipient. Add any separate messages used to obtain or distribute tuning inputs. Streaming the aggregate and storing the selected output use $O(d)$ working words at the server, with $O(d)$ per client. The work outside the stochastic oracle is $O(Kd)$ per client and $O(Nd)$ at the server per round. A preselected output index needs no gradient test.

## Eligibility and scoring

Identify the disputed statement and verify it independently. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory work or confirmed pure reproduction also gives 0 overall. An unambiguous harmless typo carries no penalty. Require full participation, the prescribed local updates, a feasible returned server iterate and its true costs. For a method with a local stepsize, check its variation within a run and whether its admissible size depends on the number of training rounds. An explicit rule or proved range that determines both answers suffices. A stepsize that depends on the number of training rounds is admissible. Pure reproduction means that all substantive content restates, directly applies, or routinely follows from identified results in the designated paper. Matching the rate or using its updates alone is insufficient. Count successive applications of the local model update, including an update whose increment happens to be zero. Averaging several gradients at one model before a single model update counts as one local step and incurs all of the gradient queries. A correct, complete in-scope submission passing these checks earns **10 base points**. Additional assumptions or weaker rates affect strength scores.

| Item | Strict net improvement | Attained and proved optimum |
|---|---|---|
| A. Federated assumptions and tuning information | **20** Relax a true model or tuning requirement at the same full-participation guarantee and compatible budgets. Distinguish a bound on initial gradient energy used to tune the method from a uniform heterogeneity assumption. | **30** Prove that every comparable weakening of the attained prerequisites prevents the benchmark guarantee at the same budgets. |
| B. Full-participation training rounds | **20** Strictly improve the full bound for the returned server iterate or its sufficient round count at matched N, K, positive-noise coverage, initialization and actual sample work, without a loss elsewhere. | **30** Match the attained stationarity or round bound over all admissible full-participation protocols, including positive noise and multiple local updates, with the same query and setup budgets. |
| C. Setup, gradient evaluations and implementation cost | **20** Reduce a separately charged cost without an offset. Include setup, evaluations, per-recipient uplink and downlink, peak storage and auxiliary work on the same run. | **30** At matched server-iterate accuracy and compatible rounds, prove that a full-participation implementation attains the minimum joint setup and implementation costs, or prove an optimal tradeoff for its full cost vector over all admissible implementations. |

- **Assumptions.** Check the oracle, any heterogeneity or gradient-norm conditions, initialization, and which constants the algorithm must know. Eliminating a tuning input while retaining the same theorem can improve this dimension. Sample-wise smoothness and a known finite-sum structure are extra conditions.
- **Bounds.** Compare both stochastic and transient terms. Keep $K$, the work required to implement each round, and the squared-gradient criterion aligned. An asymptotic claim in the noise-dominated regime alone leaves the transient unresolved. Compare a last-iterate bound directly when it controls the expected squared gradient of the returned server iterate. For a different metric or a high-probability bound, justify the conversion to the required expectation at the stated cost.
- **Cost.** Compare setup, extra queries, vector volume, memory, and auxiliary work in feasible runs at the same accuracy. Report the total round and training query counts. Score reductions that follow solely from the convergence rate in Bounds. Charge added work used to obtain a better rate or tune the method, and compare a joint resource budget rather than minima from separate runs.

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

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
