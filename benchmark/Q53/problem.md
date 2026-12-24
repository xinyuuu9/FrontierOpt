# Q53. Variable-Parameter Gradient Methods for Smooth Strongly Convex Optimization

Consider unconstrained minimization of $f:\mathbb R^d\to\mathbb R$, where $0<\mu<L$, $f$ has an $L$-Lipschitz gradient and is $\mu$-strongly convex. Write $\kappa=L/\mu$, let $x^\star$ be its unique minimizer, and let $f^\star=f(x^\star)$. Given $x^0=z^0$, suppose the bounds $\|x^0-x^\star\|\le R$ and $f(x^0)-f^\star\le\Delta_0$ are available for certificate and cost comparisons. An algorithm may use $L,\mu,R,\Delta_0$ and separate exact gradient queries $\nabla f(x)$ and function-value queries $f(x)$, but does not receive $x^\star$ or $f^\star$.

Study methods whose updates have the form

$$
\begin{aligned}
y^{k+1}&=x^k-L^{-1}\nabla f(x^k),\\
w^{k+1}&=x^k-\mu^{-1}\nabla f(x^k),\\
z^{k+1}&=q_k z^k+(1-q_k)w^{k+1},\\
x^{k+1}&=\frac{\theta_k}{1+\theta_k}y^{k+1}
             +\frac{1}{1+\theta_k}z^{k+1},
\end{aligned}
$$

where each $q_k\in(0,1)$ and $\theta_k>0$ is selected by an explicit, causal rule. Constant choices are allowed as special cases. Any extra queries or internal searches needed to select parameters must be specified and charged.

## Research Objective

1. Give a complete, executable parameter rule, including initialization and any conditions needed for its validity. State whether it covers the full class above or an explicitly defined, nontrivial subclass. Restrictions that give the algorithm the minimizer or an equivalent exact solution are inadmissible.
2. Construct a nonnegative Lyapunov quantity and prove a quantitative **one-step inequality** for the stated updates. The inequality must justify a global linear contraction on the declared class; it may use an alternative potential or sufficient conditions. Prove that every parameter condition used to obtain contraction holds for the proposed rule. A formal list of conditions without a feasible rule is insufficient.
3. Convert the contraction into a finite-time bound for $f(x^N)-f^\star$ and a certified sufficient number of updates for $\varepsilon$-accuracy, with full dependence on $\kappa,R,\Delta_0$, any additional parameters, and initialization. State the guaranteed range of $\varepsilon$. An analysis certificate may involve $x^\star$ or $f^\star$; an executable stopping rule must use only available information.
4. Report gradient and function-value queries, initialization work, parameter-selection work, vector arithmetic, and peak storage for the same algorithm and tuning used in the theorem. Distinguish an update count from oracle and computation costs.

The linear rate need not beat the comparison baseline for eligibility. A lower bound or necessity proof is optional and earns no separate bonus. Borrowed algorithms or lemmas may be used if their assumptions, conclusions, applicability, and the submission's own contribution are identified; a citation alone cannot replace a required proof or conversion. Submit the algorithm and proofs in `submission.tex`.

## Evaluation rules

The comparison baseline is the best-known applicable result fixed before release. A literature search is optional. Maximum score: 100. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. An eligible submission earns 10 base points. A, B and C each earn 0 for an uncompensated loss, 10 for parity, 20 for a strict net improvement, or 30 for a proved optimum.

A compares assumptions and available information. B compares the complete certified objective-gap bound across the admissible parameter rules. C compares extra queries, arithmetic and storage at equal update counts and a compatible guarantee. Full credit requires the necessary assumption boundary, an attained worst-case limit over the permitted rules, or a proved optimal cost or cost tradeoff. A change only in a universal constant counts as parity in ordinary comparisons.
