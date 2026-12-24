# Q20. Accuracy and Query Complexity for Convex Optimization with an Inexact First-Order Oracle

## 1. Problem Setting

Let $E$ be a finite-dimensional real vector space with a norm $\|\cdot\|$ and dual norm $\|\cdot\|_*$. Let $Q\subseteq E$ be nonempty, closed, and convex, and let $f:Q\to\mathbb R$ be convex with $X^*:=\operatorname*{arg\,min}_{x\in Q}f(x)\ne\varnothing$ and $f^*:=\min_{x\in Q}f(x)$.

**Inexact oracle.** Fix $L>0$ and $\delta>0$. At every query point $y\in Q$ the oracle returns a pair $(v,s)\in\mathbb R\times E^*$ satisfying, for every $x\in Q$,

$$
0\le f(x)-\Bigl(v+\langle s,x-y\rangle\Bigr)\le\frac L2\|x-y\|^2+\delta .
$$

The returned pair may be any pair satisfying this inequality; it need not be the same at repeated queries. The quadratic model bounds the oracle error and also admits nonsmooth convex objectives.

**Geometry.** A prox-function $d:Q\to\mathbb R$ is given: $d$ is differentiable and 1-strongly convex with respect to $\|\cdot\|$, $x_0:=\operatorname*{arg\,min}_{x\in Q}d(x)$, $d(x_0)=0$, and $d(x)\ge\frac12\|x-x_0\|^2$. Problems of the form $\min_{x\in Q}\{\langle s,x\rangle+\beta d(x)\}$ and $\min_{x\in Q}\{\langle s,x\rangle+\frac\beta2\|x-y\|^2\}$ $(\beta>0)$ can be solved exactly; each such solve is counted as one auxiliary operation. Let $D>0$ be a known upper bound with $d(x^*)\le D$ for some $x^*\in X^*$. In the Euclidean case with $d(x)=\frac12\|x-x_0\|^2$, $D=\frac12R^2$ with $R\ge\|x_0-x^*\|$.

**Accuracy criterion.** For each $\varepsilon>\delta$, return $\hat x\in Q$ with $f(\hat x)-f^*\le\varepsilon$. Access to $f$ is through the stated oracle. The guarantee is uniform over finite dimensions and holds for every realization of any internal randomness. Let $N(\varepsilon)$ denote the number of oracle calls the algorithm uses, in the worst case over all instances of the declared problem class, admissible oracle replies, auxiliary-problem solutions and internal random choices at the given parameters $(L,\delta,D)$. The parameters $L$, $\delta$, $D$, and $\varepsilon$ are available to the algorithm unless the submission states otherwise.

## 2. Research Task

For every $\varepsilon>\delta$, give an implementable first-order method returning $\hat x$ with $f(\hat x)-f^*\le\varepsilon$. Prove a finite worst-case query bound over the full range, retaining dependence on $\varepsilon,\delta,L,D$.

1. **Algorithm.** Give the updates, initialization, parameter choices, output rule, and stopping rule, and state all information the algorithm uses.
2. **Guarantee.** Prove an explicit finite worst-case upper bound on $N(\varepsilon)$ for every $\varepsilon>\delta$. For each admissible $(L,\delta,D)$, this full range of targets must be covered on the same declared problem and oracle class, uniformly over its instances, admissible replies and auxiliary solutions.
3. **Costs.** Report the number of oracle calls, the number of auxiliary operations, and the memory, including initialization.

Any choice among methods must use information available at the time of selection. State any changes to the assumptions or oracle, compare the resulting class with Section 1, and prove the required full-range guarantee on the declared class. A matching lower bound is optional.

Existing methods may be used as building blocks. A contribution may consist of a new method, a new guarantee for an existing method, a reduction of the required prior information, a reduction of costs, or a proof that the complexity cannot be improved.

## 3. Submission Requirements

Give explicit constants in the required query bound. For any additional optimality or necessity claim, state the metric, classes, parameter range and scope of the claimed match.

When using an external result, identify its source, state the assumptions needed here, and justify its application or conversion. Distinguish the cited result from the contribution proved in the submission.

## 4. Evaluation Rules

The comparison baseline is the best-known applicable result fixed before release.

A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

An eligible submission earns 10 base points. Each of A, B and C earns 0 for an uncompensated loss, 10 for parity, 20 for a proved strict net improvement, or 30 for an attained and proved optimum. The maximum total is 100.

A evaluates assumptions and information for a full-range method. Full B credit requires the attainable worst-case query bound to be optimal for every target above the oracle error. Full C credit requires proved optimal cost or cost tradeoff for auxiliary solves, work and memory. Full A credit requires an attained and proved boundary on assumptions or information for the specified guarantee.
