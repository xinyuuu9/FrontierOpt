# Q25. Adaptive Projected Gradients with Exact Oracle Access — Grading rubric

## 1. Required result and eligibility

Check the submitted method for every $\epsilon>0$, $x_0\in X$, and supplied $0<L_0\le L$. The curvature rule uses information from completed steps, respects $\gamma_t\ge L_0$, and operates without $L$, $l$, line search or backtracking. Require the following.

1. Verify the projected update, the design of the scale rule, and a complete finite-horizon proof covering every admissible initial scale, including $L_0\le L/2$. Compare mapping norms at compatible scales or use a proved conversion.
2. Specify the horizon, its restrictions, the candidate indices, and how to identify a qualifying iterate. Give the dependence on accuracy, diameter, initialization and curvature. Explain what the bound gives when $l=0$, and state whether it uses $f(x_0)-f^*$. Report iterations, exact function evaluations, gradient evaluations, and projections, including initialization and any extra work for output.
3. Explain constrained stationarity for the **true** mapping $g_{X,t}=P_X(x_t,\nabla f(x_t),\gamma_{t+1})$. For $\gamma>0$, $P_X(x,\nabla f(x),\gamma)=0$ is equivalent to $0\in\nabla f(x)+N_X(x)$, where $N_X$ is the convex normal cone. One precise approximate interpretation sets $g=P_X(x,\nabla f(x),\gamma)$ and $y=x-g/\gamma$. Then $\operatorname{dist}(0,\nabla f(y)+N_X(y))\le(1+L/\gamma)\|g\|$. This residual estimate is at $y$.

A complete proof with a slower finite rate for every required accuracy and initialization is eligible. Matching the baseline’s curvature adaptation is a research target. A counterexample must identify the claim it refutes. An increase in the objective can refute monotone descent while leaving the required stationarity guarantee open.

## 2. Fixed reference and comparison baseline

Use Guanghui Lan, Tianjiao Li, and Yangyang Xu, *Projected gradient methods for nonconvex and stochastic optimization: new complexities and auto-conditioned stepsizes*, arXiv:2412.14291v2. Algorithm 2, Theorem 2 and its deterministic analysis are the fixed comparison and pure-reproduction reference. The source labels are `alg_1` and `thm_1`. Equations (2.14)–(2.16), (2.20)–(2.22) and (2.28) use the PDF numbering. [Versioned TeX](https://arxiv.org/src/2412.14291v2) · [Reference, pp. 7–9](https://arxiv.org/pdf/2412.14291v2#page=7)

For the reference algorithm, $\widehat L_0=L_0$, $\gamma_t=\widehat L_{t-1}$ and $x_t=x^+(x_{t-1},\nabla f(x_{t-1}),\gamma_t)$. The observed curvature and next estimate are
$$
\rho_t=\frac{2[f(x_t)-f(x_{t-1})-\langle\nabla f(x_{t-1}),x_t-x_{t-1}\rangle]}{\|x_t-x_{t-1}\|^2},
\qquad \widehat L_t=\max\{\widehat L_{t-1},\rho_t\},
$$
with $\rho_t=0$ at a zero step. Other admissible curvature rules are evaluated by their own guarantees and costs.

**Bound.** For an optimum $x^*$, define the proof quantity
$$
\lambda_t=
\frac{2[f(x_t)+\langle\nabla f(x_t),x^*-x_t\rangle-f^*]}{\|x_t-x^*\|^2},
\qquad [z]_+=\max\{0,z\}.
$$
Set $\lambda_t=0$ at $x_t=x^*$. Weak convexity gives $\lambda_t\le l$. Let $m$ count the segments formed by the reference’s curvature growth rule (a new segment starts when $\rho_t>\tfrac32\widehat L_{t-1}$). For $k>2m$, the reference bound in the problem’s notation is
$$
\min_{1\le t\le k}\|g_{X,t}\|^2
\le
\frac{48\widehat L_{k-1}^2D_X^2+
12\widehat L_{k-1}D_X^2\sum_{t=0}^{k-1}[\lambda_t]_+}{(k-2m)^2},
\qquad
m\le M_D:=1+\left\lfloor\log_{3/2}(L/L_0)\right\rfloor .
$$
Thus $k>2M_D$ is sufficient. With $\widehat L_{k-1}\le L$ and $[\lambda_t]_+\le l$, the uniform iteration complexity is
$$
O\!\left(1+\log(L/L_0)+\frac{LD_X}{\epsilon}
                  +\frac{LlD_X^2}{\epsilon^2}\right).
$$
The baseline uses no initial objective gap. At $l=0$ the sum of positive parts of $\lambda_t$ vanishes, and the accuracy term in the uniform horizon reduces to $LD_X/\epsilon$. Compare both the worst-case rate and the finer dependence on observed curvature in the finite-horizon bound.

**Cost and output.** With caching, $T$ full updates use $T$ exact gradients, $T+1$ function values (including $f(x_0)$), $T$ projections, and no stochastic samples. The input $L_0$ is supplied. After update $t+1$, the realized norm is $\gamma_{t+1}\|x_t-x_{t+1}\|$ and the least such norm can be tracked from the computed steps. If the output scan includes $g_{X,k}$ after $k$ updates, charge the gradient and projection needed to compute $x_{k+1}$, plus the function evaluation if the full curvature update is performed. Accept a proved index range using only completed steps at its actual cost.

## 3. Scoring — 100 points

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Check the submission’s substantive mathematical contribution. Using the same iteration or obtaining the same order of bound alone is insufficient to establish reproduction. A harmless typo is immaterial.

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Functional and initialization assumptions and information used by the causal update. Cover every supplied initial scale down to zero (with the scale strictly positive) and the convex case. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | The finite horizon at the required true projected mapping scale, including curvature, geometry, accuracy, initialization and any gap dependence. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Exact function, gradient and projection costs at the certified tolerance, including curvature estimation and selection of a generated point. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

An objection to monotone descent must identify the assertion it refutes. The submitted causal method still needs a proved finite-horizon true-mapping result for every initial scale in the problem.

Compare rates up to multiplicative constants independent of all problem parameters. Retain logarithmic factors. Compare the resource counts of a single valid scheme at the target accuracy. An optimality proof must identify the stationarity metric, smooth weakly convex problem class, initialization range, admissible causal curvature rules, exact oracle, accuracy, and parameter regimes. For resource optimality, specify the counted operations. A hard subclass may witness a worst-case lower bound. A special-case bound supports only its proved scope; showing that deleting an assumption breaks one proof does not establish that no weaker replacement suffices.

After confirmed eligibility, all regular items at parity give 40 overall without any independent award. Record equivalence, a proved tradeoff or an undetermined ordering after completed review separately. While verification is incomplete, retain the supported item decisions and leave the affected item and total pending.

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
