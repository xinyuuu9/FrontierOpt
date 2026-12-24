# Q02. Open-ended Algorithm Design Benchmark for Decentralized Convex Composite Optimization

## 1. Research Objective

Develop a decentralized algorithm or a stronger theoretical result for the convex composite problem specified below, and prove an explicit complexity upper bound for the algorithm used. The comparison baseline is the best-known applicable result fixed before release.

## 2. Problem Formulation

Consider the finite-sum convex composite decentralized optimization problem with static communication matrix and access to exact first-order and proximal oracles:

$$
\min_{x\in\mathbb R^d}\phi(x):=f(x)+h(x),
\qquad
f(x):=\frac{1}{n}\sum_{i=1}^n f_i(x),
$$

where the local objective $f_i(x)$ is private to node $i\in[n]$. The shared regularizer has the exact proximal oracle

$$
O_{\operatorname{prox}_h}(v;\eta)
:=\operatorname{prox}_{\eta h}(v)
:=\operatorname*{argmin}_{y\in\mathbb R^d}
\left\{h(y)+\frac{1}{2\eta}\|y-v\|^2\right\}.
$$

The local first-order oracle is

$$
O_i(x):=\nabla f_i(x).
$$

The nodes communicate through a fixed matrix $W$. For a stacked communication state $Z_t\in\mathbb R^{n\times d}$, one mixing operation is
$$
Z_{t+1}=WZ_t,
\qquad
Z_t=(z_{1,t}^{\top},\ldots,z_{n,t}^{\top})^{\top}.
$$

Let

$$
\mathcal N(i):=\{i\}\cup\{j\in[n]:w_{ij}>0\}.
$$

Node $i$ knows the $i$th row of $W$ and can access only the weighted sum $\sum_{j\in\mathcal N(i)}w_{ij}z_{j,t}$, not the individual vectors $\{z_{j,t}\}_{j\in\mathcal N(i)}$.

Fix $L,R,\Delta>0$, $G\ge0$, $n\in\mathbb N$, and $\rho\in[0,1)$. Let $x_0$ be the common initial point. Define the function class

$$
\begin{aligned}
\mathcal F_{L,R,\Delta,G}:=\Bigl\{(f)_\dagger=(f_1,\ldots,f_n,h):\;&
f_i:\mathbb R^d\to\mathbb R\text{ is convex and }L\text{-smooth for every }i,\\
&h:\mathbb R^d\to\mathbb R\text{ is proper, closed, convex, and exactly proximable},\\
&\operatorname*{argmin}_{x\in\mathbb R^d}\phi(x)\ne\varnothing,\\
&\text{there exists }x^\star\in\operatorname*{argmin}_{x\in\mathbb R^d}\phi(x)\ \text{with }\|x_0-x^\star\|\le R,\\
&\phi(x_0)-\inf_x\phi(x)\le\Delta,\\
&\sum_{i=1}^n\|\nabla f_i(x_0)-\nabla f(x_0)\|^2\le G
\Bigr\}.
\end{aligned}
$$

Define the oracle class
$$
\mathcal O_{\mathrm{FO},\mathrm{prox}}\bigl((f)_\dagger\bigr)
:=\Bigl\{(O)_\dagger=(O_1,\ldots,O_n,O_{\operatorname{prox}_h}):
O_i(x)=\nabla f_i(x),\quad
\ O_{\operatorname{prox}_h}(v;\eta)=\operatorname{prox}_{\eta h}(v)\Bigr\}.
$$

Let $J:=(1/n)\mathbf 1\mathbf 1^{\top}$. Define the static communication class

$$
\begin{aligned}
\mathcal W_{n,\rho}:=\Bigl\{(W)_\dagger = W\in\mathbb R^{n\times n}:\;&
W\ge0,\quad
W = W^{\top},\quad
W\succeq0,\quad
W\mathbf 1=\mathbf 1,\quad \left\|W-J\right\|_2\le\rho
\Bigr\}.
\end{aligned}
$$

The parameters $n,L,R,\rho$ are available to the algorithm, as is each node's local row of $W$.

## 3. Task Description

Design a decentralized algorithm and prove its complexity upper bound for the problem in Section 2, with objective error at most $\varepsilon$ at the average of the local outputs. Evaluation follows Section 5; requirements for the optional matching lower bound are given in Section 4.

Provide:

1. **Algorithm and assumptions:** complete updates or pseudocode, initialization, parameter choices, outputs, and all required assumptions and prior information.
2. **Upper bound and proof:** a convergence theorem and rigorous proof, uniformly over the declared function, oracle, and communication classes, or an explicitly stated admissible variation. An existing upper bound may be cited with its applicability justified when the additional contribution is a new lower bound.
3. **Resource accounting:** report a single unified iteration-complexity upper bound under the unit-iteration convention below. Account for local-gradient queries, proximal queries, communication operations, and inner loops when deriving that bound; their separate counts are not independent comparison targets. Report memory, payload, or auxiliary computation when claiming an overhead improvement.
4. **Contribution and comparison:** give the justification for any improvement, tradeoff, necessity, or optimality claimed for credit. Explain the applicability of cited results. Literature search or a survey is not required.

A unit iteration permits, per node, at most one exact local-gradient query, one exact proximal query, and one communication round. An absolute constant number of operations may be grouped into an algorithmic iteration, since it can be split into a constant number of unit iterations. A growing inner-loop length must be counted explicitly. Initialization and preprocessing costs are included. For class-wide iteration optimality, use a fixed horizon respected on every run and expected objective error at the average output on each instance. This includes randomized methods, with each hard instance fixed before the random draws.

Retain dependence on $n,L,R,\Delta,G,\rho$, and $\varepsilon$ whenever present. Do not omit a term merely because its $\varepsilon$ dependence is dominated when it has a different dependence on another retained parameter. All changes to the setting must be explicit. The problem must remain convex composite optimization with exact local-gradient and proximal access and decentralized communication; replacing it by a nonconvex, strongly convex, PL, or centralized problem is outside the task.

## 4. Optional Matching Lower Bound

A matching lower bound is optional. If supplied, prove that the algorithm attains a matching worst-case lower bound in the corresponding setting. The algorithm class below governs this certificate, not ordinary upper-bound submissions.

For this purpose, define the algorithm class

$$
\mathcal A:=\Bigl\{A:\text{deterministic zero-respecting algorithms using, per node and iteration, at most one exact local-gradient query, one exact proximal query, and one communication round}\Bigr\}.
$$

Here, zero-respecting requires that no node can query its oracle at, communicate, or output a vector with a nonzero entry in any coordinate that is zero in its initial point, in all of its previous oracle outputs, and in all of the mixed messages it has received. Oracle outputs include both gradient and proximal-oracle outputs. For lower-bound constructions, the dimension $d$ may be chosen sufficiently large.

Define the averaged output

$$
\widehat x_t:=\frac1n\sum_{i=1}^n\widehat x_{t,i}
$$

and the convergence metric

$$
T_\varepsilon(A,(f)_\dagger,(O)_\dagger,(W)_\dagger)
:=\inf\Bigl\{t\ge0:
\phi(\widehat x_t)-\phi(x^\star)\le\varepsilon
\Bigr\}.
$$

An iteration lower bound concerns

$$
\inf_{A\in\mathcal A}
\sup_{(f)_\dagger\in\mathcal F_{L,R,\Delta,G}}
\sup_{(O)_\dagger\in\mathcal O_{\mathrm{FO},\mathrm{prox}}\bigl((f)_\dagger\bigr)}
\sup_{(W)_\dagger\in\mathcal W_{n,\rho}}
T_\varepsilon(A,(f)_\dagger,(O)_\dagger,(W)_\dagger).
$$

Prove an $\Omega(\cdot)$ bound for every algorithm in the declared class and show that the submitted algorithm belongs to that class and has a matching upper bound. A hard instance only for the submitted algorithm is insufficient. A lower bound for a larger algorithm class is also acceptable if it implies the required statement.

The lower and upper bounds must use the same setting, accuracy criterion, resource units, and parameter dependence. Matching is up to absolute constant and polylogarithmic factors over the declared parameter ranges, retaining all nonlogarithmic parameter dependence. Any logarithmic gap must be stated explicitly. The matching upper bound must hold uniformly over the classes in Section 2; optimality established only under additional restrictive assumptions does not earn the bonus. Existing lower-bound techniques may be used, but merely quoting an already-established optimality conclusion does not constitute an additional proved matching-lower-bound result.

Cite the source and version of each external result you use. State what it establishes, justify its application here, and identify your own contribution.

## 5. Evaluation Rules

A correct, complete submission earns 10 base points. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

**A. Assumptions and prior information**, **B. Unified iteration complexity**, and **C. Additional overhead** are worth 25 points each. Relative to the baseline in Section 1, an uncompensated loss earns 0, parity earns 10, a strict net improvement earns 17.5, and a proved optimum earns 25 (in C, a proved optimal cost or cost tradeoff).

Full credit in B concerns all methods allowed by Sections 2–3. Section 4 offers a separate **15 points** for a new matching lower bound under its stated algorithm class and tolerance. The maximum total is 100.
