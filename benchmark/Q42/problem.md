# Q42. Deterministic Oracle Complexity on a Simplex with Entropy Geometry

## 1. Problem Setting

Let $d\ge2$ and
$$
\Delta_d:=\{x\in\mathbb R^d_+:\mathbf 1^\top x=1\},
\qquad
\operatorname{ri}(\Delta_d):=\{x\in\Delta_d:x_i>0\ \forall i\}.
$$
For $x\in\Delta_d$ and $y\in\operatorname{ri}(\Delta_d)$ let $D_h(x,y):=\sum_{i=1}^dx_i\log(x_i/y_i)$, with $0\log0=0$; this is the Bregman divergence of the negative entropy $h(x)=\sum_ix_i\log x_i$.

For $L>0$, let $\mathcal F_d(L)$ be the class of functions $f:\Delta_d\to\mathbb R$ that are convex on $\Delta_d$, continuously differentiable on $\operatorname{ri}(\Delta_d)$, and satisfy, for every $x\in\Delta_d$ and $y\in\operatorname{ri}(\Delta_d)$,
$$
0\le f(x)-f(y)-\langle\nabla_\Delta f(y),x-y\rangle\le L\,D_h(x,y),
$$
where $\nabla_\Delta f$ is the tangent gradient on the affine hull of $\Delta_d$. No extension of $f$ outside the simplex is assumed. Write $f^*:=\min_{x\in\Delta_d}f(x)$.

## 2. Algorithmic Access

Fix an integer $T\ge1$. A deterministic $T$-query procedure:

1. selects $q_1\in\operatorname{ri}(\Delta_d)$;
2. for $t=1,\ldots,T$, receives $\bigl(f(q_t),\nabla_\Delta f(q_t)\bigr)$ and, for $t<T$, selects $q_{t+1}\in\operatorname{ri}(\Delta_d)$ as a function of the responses received so far;
3. outputs $q_{T+1}\in\Delta_d$ as a function of all responses.

The procedure is otherwise unrestricted, and its auxiliary computation is not limited. The parameters $d$, $L$, and $T$ are known. The metric is the minimax risk
$$
\mathcal R_d(T,L):=\inf_{\text{procedures}}\ \sup_{f\in\mathcal F_d(L)}\bigl[f(q_{T+1})-f^*\bigr].
$$

## 3. Research Objective

Characterize $\mathcal R_d(T,L)$ as sharply as you can, as a function of $d$, $T$, and $L$.

1. **Upper bound.** Design an explicit $T$-query procedure and prove an upper bound on $\sup_{f\in\mathcal F_d(L)}[f(q_{T+1})-f^*]$ for it, valid for every $f\in\mathcal F_d(L)$ and every $d\ge2$, $T\ge1$ in a stated range. Give its updates, parameter choices, output rule, and per-query computation and memory.
2. **Lower bound.** Prove a lower bound on $\mathcal R_d(T,L)$ valid for every deterministic $T$-query procedure of Section 2, with an explicit range of $(d,T)$. The proof must verify that the hard instances belong to $\mathcal F_d(L)$ and that all responses given to a procedure are consistent with a single instance. A valid hard-instance subclass may be used.
3. **Gap.** Quantify the ratio between the upper and lower bounds on their common range, with its dependence on $d$, $T$, and $L$.

All three items are mandatory. A gap larger than a universal constant does not by itself affect eligibility. You may additionally cover randomized procedures, stronger oracles, or larger function classes, provided every change is explicit. Restricting the procedures, for example to one method or to a span-restricted class, does not satisfy item 2.

Existing methods and lower-bound constructions may be used as building blocks. A contribution may consist of a better procedure, a sharper upper-bound analysis, a stronger lower bound or one valid on a wider range of dimensions, or a proof that one side of the bound cannot be improved.

## 4. Submission Requirements

Your submission should include:

1. The procedure, its inputs, and all assumptions.
2. Precise theorems for the upper bound, the lower bound, and the gap, with explicit constants and ranges of $(d,T)$, and self-contained proofs.
3. The per-query computation and memory of the procedure.
For each claimed improvement or optimum, specify the metric, function and procedure classes, parameter range, and the tolerance set for the item.
5. State which conclusions are your own and justify the applicability of any imported results.

**Citation and applicability requirement.** For each external theorem, lemma, algorithm, bound, or lower-bound result used in `submission.tex`, identify the source and version, state the assumptions and conclusion relevant to the submitted claim, explain its applicability and any conversion to this task, and distinguish imported material from the submission’s own proof. A full reproduction of a standard result or its proof is not required when this information is clear; unsupported or misapplied citations remain mathematical errors.

## 5. Evaluation Rules

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions earn 10 base points. The maximum total is 100.

All three research requirements are mandatory. For U and B, a matching attainable upper bound and an unrestricted lower bound within universal constants on the same nondegenerate range earn 30 in each. A residual factor growing with dimension or horizon leaves a gap. Full credit in A requires proving the boundary of the common scope on which both bounds can hold.

| Dimension | Weaker | Parity | Strict net improvement | Proved optimum |
| --- | --- | --- | --- | --- |
| A · Scope | 0 | 20/3 | 40/3 | 20 |
| U · Upper bound | 0 | 10 | 20 | 30 |
| B · Lower bound and dimension range | 0 | 10 | 20 | 30 |
| C · Per-query work and memory | 0 | 10/3 | 20/3 | 10 |

Full credit in C includes a proved optimal cost or cost tradeoff.
