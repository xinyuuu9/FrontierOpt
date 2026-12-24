# Q50. Deterministic Bilinear Factor Optimization

## Problem setting

Let \(m,n,r\) be positive integers with \(r\leq\min\{m,n\}\). Consider

\[
F:\mathbb R^{m\times n}\to\mathbb R,
\qquad
J(B,A)=F(BA),
\]

where \(B\in\mathbb R^{m\times r}\) and \(A\in\mathbb R^{r\times n}\). All matrix norms and inner products are Frobenius norms and inner products.

Assume that:

1. \(F\) is continuously differentiable.
2. For some finite \(\rho\geq1\),
   \[
   \|\nabla F(X)-\nabla F(Y)\|_F\leq\rho\|X-Y\|_F
   \quad\text{for all }X,Y\in\mathbb R^{m\times n}.
   \]
3. \(F\) has a finite lower bound \(F_\star\):
   \[
   F(X)\geq F_\star\quad\text{for all }X.
   \]

A valid upper bound on \(\rho\) may be used in selecting stepsizes; no future iterates or gradients may be used.

## Prescribed algorithm

Given arbitrary \(B_0,A_0\) of the stated dimensions and a horizon \(T\geq1\), for \(t=0,\ldots,T-1\) compute

\[
H_t=\nabla F(B_tA_t),\qquad
G_{B,t}=H_tA_t^\top,\qquad G_{A,t}=B_t^\top H_t,
\]

and update the two factors simultaneously:

\[
B_{t+1}=B_t-\eta_tG_{B,t},
\qquad
A_{t+1}=A_t-\eta_tG_{A,t}.
\]

Here \(\eta_t>0\) is a scalar adaptive stepsize determined from information available at iteration \(t\). Its admissible selection rule is part of the task.

Select

\[
\widehat t\in\underset{0\leq t<T}{\operatorname{argmin}}\,
\left(\|G_{B,t}\|_F^2+\|G_{A,t}\|_F^2\right)
\]

and return \((B_{\widehat t},A_{\widehat t})\).

## Research Objective

State the class on which the analysis holds. The full problem class above is the reference. A theorem on an explicitly defined nontrivial subclass is eligible if it establishes all three requirements below uniformly on that subclass.

Provide:

1. An explicit, implementable adaptive stepsize rule (including treatment of any degenerate cases arising in the chosen rule) and a proof that it is admissible for the prescribed simultaneous factor update.
2. A rigorous nonasymptotic guarantee, valid for every loss and initialization in the declared class, that for each \(\epsilon\in(0,1]\) an explicit horizon \(T(\epsilon)\) suffices to ensure
   \[
   \left(
   \|\nabla F(B_{\widehat t}A_{\widehat t})A_{\widehat t}^{\top}\|_F^2+
   \|B_{\widehat t}^{\top}\nabla F(B_{\widehat t}A_{\widehat t})\|_F^2
   \right)^{1/2}\leq\epsilon.
   \]
   State all relevant dependence of \(T(\epsilon)\) on the problem parameters; do not suppress nonconstant quantities inside an \(\epsilon\)-only bound.
3. The number of full-gradient oracle evaluations and a justified accounting of other operations and storage required by the submitted method.

Stronger theoretical results, alternative implementations, and lower-bound/optimality proofs are optional submissions for the indicated scoring dimensions. They do not replace the required analysis of the prescribed algorithm.

## Evaluation and scoring

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions earn 10 base points. The maximum total is 100.

A valid uniform result on a declared nontrivial proper subclass remains eligible. Compare B and C on the common domain at the same factor-space output and accuracy. A change confined to universal constants or logarithmic factors does not itself qualify for the strict improvement tier. Full credit in A requires a necessary assumption boundary. In B it requires matching the worst-case bound over the permitted adaptive scalar stepsizes.

A (assumptions), B (convergence bound) and C (resource cost) are worth 30 points each. Parity earns 10, a qualifying strict net improvement earns 20, and a proved optimum earns 30. An uncompensated loss earns 0 in the affected item.

Full credit in C includes a proved optimal cost or cost tradeoff.
