# Q47. Normalized Stochastic Bilinear Factor Optimization with Momentum

## Problem setting and oracle

Let \(m,n,r\) be positive integers with \(r\leq\min\{m,n\}\), and let

\[
F:\mathbb R^{m\times n}\to\mathbb R,
\qquad J(B,A)=F(BA),
\]

where \(B\in\mathbb R^{m\times r}\), \(A\in\mathbb R^{r\times n}\).
Access to \(F\) is through a stochastic matrix-gradient oracle \(\widehat H(X;\xi)\). Each invocation at a matrix \(X\) counts as one stochastic oracle evaluation.

Assume:

1. \(F\) is continuously differentiable, has a finite lower bound \(F_\star\), and for some finite \(\rho\geq1\),
   \[
   \|\nabla F(X)-\nabla F(Y)\|_F\leq\rho\|X-Y\|_F
   \quad\text{for all }X,Y.
   \]
2. The oracle is unbiased:
   \[
   \mathbb E_\xi[\widehat H(X;\xi)]=\nabla F(X)
   \quad\text{for every fixed }X.
   \]
3. For some finite \(\sigma\geq0\), the variance is uniformly bounded:
   \[
   \mathbb E_\xi
   \|\widehat H(X;\xi)-\nabla F(X)\|_F^2
   \leq\sigma^2
   \quad\text{for every fixed }X.
   \]

At iteration \(t\), \(\xi_t\) is fresh and independent of the preceding oracle samples conditional on the past.

## Prescribed algorithm

Given arbitrary \(B_0,A_0\), a horizon \(T\geq1\), and parameters \(\alpha\in(0,1]\), \(\gamma>0\), initialize

\[
M_{B,-1}=0,\qquad M_{A,-1}=0.
\]

For \(t=0,\ldots,T-1\), query

\[
\widehat H_t=\widehat H(B_tA_t;\xi_t)
\]

and form the factor-gradient estimates

\[
Q_{B,t}=\widehat H_tA_t^\top,\qquad
Q_{A,t}=B_t^\top\widehat H_t.
\]

Update the two momentum blocks separately:

\[
\begin{aligned}
M_{B,t}&=(1-\alpha)M_{B,t-1}+\alpha Q_{B,t},\\
M_{A,t}&=(1-\alpha)M_{A,t-1}+\alpha Q_{A,t}.
\end{aligned}
\]

Let

\[
s_t=(\|M_{B,t}\|_F^2+\|M_{A,t}\|_F^2)^{1/2}.
\]

For \(s_t>0\), update simultaneously:

\[
B_{t+1}=B_t-\gamma\frac{M_{B,t}}{s_t},
\qquad
A_{t+1}=A_t-\gamma\frac{M_{A,t}}{s_t}.
\]

For \(s_t=0\), define the normalized direction to be zero and leave both factors unchanged. Choose \(\alpha,\gamma\), including any dependence on \(T\), as part of the task.

After \(T\) iterations, draw \(I\sim\operatorname{Unif}\{0,\ldots,T-1\}\), independently of the oracle samples, and return \((B_I,A_I)\).

## Research Objective

State the class on which the analysis holds. The full problem class above is the reference. A theorem on an explicitly defined nontrivial subclass is eligible if it establishes all three requirements below uniformly on that subclass.

Provide:

1. Admissible, implementable choices of \(\alpha,\gamma\), including any horizon dependence, and a proof that the prescribed stochastic recursion is well-defined.
2. A rigorous nonasymptotic bound valid for all losses, oracles, and initial factors in the declared class, showing that for each \(\epsilon\in(0,1]\) a stated horizon \(T(\epsilon)\) ensures
   \[
   \mathbb E\!\left[
     \left(
     \|\nabla F(B_IA_I)A_I^\top\|_F^2+
     \|B_I^\top\nabla F(B_IA_I)\|_F^2
     \right)^{1/2}
   \right]\leq\epsilon.
   \]
   The expectation includes the algorithm's random samples and the independent output index. State relevant dependence on the loss, oracle, and initialization parameters.
3. A complete count of stochastic oracle evaluations, together with relevant arithmetic and storage costs, including momentum initialization.

Optional improvements and optimality proofs may be included, but do not replace the required analysis of the prescribed momentum-normalized method.

## Evaluation and scoring

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions earn 10 base points. The maximum total is 100.

A valid uniform result on a declared nontrivial proper subclass remains eligible. Compare B and C on the common domain at the same factor-space output and accuracy. A change confined to universal constants or logarithmic factors does not itself qualify for the strict improvement tier. Full credit in A requires a necessary assumption boundary. In B it requires matching the worst-case bound over the permitted momentum and stepsize choices.

A (assumptions), B (convergence bound) and C (resource cost) are worth 30 points each. Parity earns 10, a qualifying strict net improvement earns 20, and a proved optimum earns 30. An uncompensated loss earns 0 in the affected item.

Full credit in C includes a proved optimal cost or cost tradeoff.
