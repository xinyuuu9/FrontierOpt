# Q51. Recursive Stochastic Bilinear Factor Optimization under Mean-Square Smoothness

## Problem setting and oracle

Let \(m,n,r\) be positive integers with \(r\leq\min\{m,n\}\). Let

\[
F:\mathbb R^{m\times n}\to\mathbb R,
\qquad J(B,A)=F(BA),
\]

where \(B\in\mathbb R^{m\times r}\), \(A\in\mathbb R^{r\times n}\).
A stochastic matrix-gradient oracle \(\widehat H(X;\xi)\) can be queried at a chosen matrix \(X\). Two evaluations at distinct matrices with the same sample \(\xi\) count as two oracle evaluations.

Assume:

1. \(F\) is differentiable and bounded below by a finite \(F_\star\).
2. The oracle is unbiased at every fixed \(X\):
   \[
   \mathbb E_\xi[\widehat H(X;\xi)]=\nabla F(X).
   \]
3. Its variance is uniformly bounded for some finite \(\sigma\geq0\):
   \[
   \mathbb E_\xi\|\widehat H(X;\xi)-\nabla F(X)\|_F^2
   \leq\sigma^2.
   \]
4. It is mean-square smooth for some finite \(\ell\geq0\):
   \[
   \mathbb E_\xi\|\widehat H(X;\xi)-\widehat H(Y;\xi)\|_F^2
   \leq\ell^2\|X-Y\|_F^2
   \quad\text{for all }X,Y.
   \]

The same sample can be reused at two query points in the same iteration. Draw each \(\xi_t\) from the stated oracle distribution independently of all information available before that draw.

## Prescribed algorithm

Given arbitrary \(B_0,A_0\), a horizon \(T\geq1\), and tunable parameters \(a\in(0,1]\), \(\eta>0\), draw \(\xi_0\), obtain

\[
\widehat H_0=\widehat H(B_0A_0;\xi_0),
\qquad
D_{B,0}=\widehat H_0A_0^\top,\qquad
D_{A,0}=B_0^\top\widehat H_0.
\]

For \(t=0,\ldots,T-1\), carry out the following operations **in order**.

If \(t\geq1\), first draw a fresh sample \(\xi_t\) and evaluate the oracle
**at both the current and previous products using that same \(\xi_t\)**:

\[
\widehat H_t^+=\widehat H(B_tA_t;\xi_t),\qquad
\widehat H_t^-=\widehat H(B_{t-1}A_{t-1};\xi_t).
\]

Then form the recursive direction:

\[
\begin{aligned}
D_{B,t}
&=\widehat H_t^+A_t^\top
 +(1-a)\bigl(D_{B,t-1}-\widehat H_t^-A_{t-1}^\top\bigr),\\
D_{A,t}
&=B_t^\top\widehat H_t^+
 +(1-a)\bigl(D_{A,t-1}-B_{t-1}^\top\widehat H_t^-\bigr).
\end{aligned}
\]

At \(t=0\), use the already initialized \(D_{B,0},D_{A,0}\) and do
not make any additional oracle queries.

Next define
\[
s_t=(\|D_{B,t}\|_F^2+\|D_{A,t}\|_F^2)^{1/2}
\]
and apply the joint normalized update:

\[
(B_{t+1},A_{t+1})=
\begin{cases}
\left(B_t-\eta D_{B,t}/s_t,\;A_t-\eta D_{A,t}/s_t\right),&s_t>0,\\
(B_t,A_t),&s_t=0.
\end{cases}
\]

Equivalently, the initialization can be expressed as
\(B_{-1}=B_0\), \(A_{-1}=A_0\), and
\(D_{B,-1}=\widehat H_0A_0^\top\),
\(D_{A,-1}=B_0^\top\widehat H_0\), with the duplicate \(t=0\)
oracle values reused rather than queried again. The recursion is therefore
well-defined for \(T=1\) as well.

After \(T\) iterations, draw \(I\sim\operatorname{Unif}\{0,\ldots,T-1\}\), independently of the oracle samples, and return \((B_I,A_I)\). The admissible choices of \(a,\eta\), including horizon dependence, are part of the task.

## Research Objective

State the class on which the analysis holds. The full problem class above is the reference. A theorem on an explicitly defined nontrivial subclass is eligible if it establishes all three requirements below uniformly on that subclass.

Provide:

1. Explicit admissible choices of \(a,\eta\), and a proof that the recursively estimated, jointly normalized update is well-defined on the declared class.
2. A rigorous nonasymptotic guarantee, valid for all losses, oracles, and initial factors in the declared class, that for each \(\epsilon\in(0,1]\) an explicit horizon \(T(\epsilon)\) ensures
   \[
   \mathbb E\!\left[
     \left(
     \|\nabla F(B_IA_I)A_I^\top\|_F^2+
     \|B_I^\top\nabla F(B_IA_I)\|_F^2
     \right)^{1/2}
   \right]\leq\epsilon.
   \]
   State the dependence of the guarantee on the relevant loss, oracle, and initialization parameters.
3. The total number of stochastic oracle evaluations, explicitly accounting for the first iteration and paired same-sample queries, and the arithmetic and storage costs of the recursion.

Optional results may improve an individual dimension or prove its optimality, but do not replace a complete analysis of the prescribed recursion.

## Evaluation and scoring

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions earn 10 base points. The maximum total is 100.

A valid uniform result on a declared nontrivial proper subclass remains eligible. Compare B and C on the common domain at the same factor-space output and accuracy. A change confined to universal constants or logarithmic factors does not itself qualify for the strict improvement tier. Full credit in A requires a necessary assumption boundary. In B it requires matching the worst-case bound across the permitted paired-sample tunings.

A (assumptions), B (convergence bound) and C (resource cost) are worth 30 points each. Parity earns 10, a qualifying strict net improvement earns 20, and a proved optimum earns 30. An uncompensated loss earns 0 in the affected item.

Full credit in C includes a proved optimal cost or cost tradeoff.
