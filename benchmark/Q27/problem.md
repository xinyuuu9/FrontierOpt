# Q27. Convergence of an Accelerated Proximal Iteration

## Problem and iteration

Consider $F=f+g$ on $\mathbb R^n$, where $f:\mathbb R^n\to\mathbb R$ is convex and differentiable with globally $L_f$-Lipschitz gradient, $L_f>0$, and $g:\mathbb R^n\to\mathbb R\cup\{+\infty\}$ is proper, closed and convex. Assume that $F$ attains its minimum $F^\star$. Choose any minimizer $x^\star$, any starting point $x_0\in\mathbb R^n$, and write $R=\|x_0-x^\star\|_2$.

For $H>0$, define the quadratic model and its exact minimizer by
$$
Q_H(x,y)=f(y)+\langle\nabla f(y),x-y\rangle
              +\tfrac H2\|x-y\|_2^2+g(x),
\qquad p_H(y)=\operatorname*{argmin}_{x\in\mathbb R^n}Q_H(x,y).
$$
Design an accelerated proximal method. For each accepted iteration form a query point $y_k$ from available history and take $x_k=p_{L_k}(y_k)$. Specify the initialization at $x_0$ and design the extrapolation or auxiliary-state update. Use the two curvature rules below in separate runs.

- **Fixed curvature.** Set $L_k=L$ for a given $L\ge L_f$.
- **Adaptive curvature.** Start with $L_0>0$ and $\eta>1$. Set $L_k=\eta^{i_k}L_{k-1}$, where $i_k$ is the smallest nonnegative integer for which $F(p_{L_k}(y_k))\le Q_{L_k}(p_{L_k}(y_k),y_k)$.

## Research Objective

For both curvature rules prove an explicit global last-accepted-iterate bound for $F(x_k)-F^\star$, for every dimension, starting point, minimizer and $k\ge1$. Demonstrate acceleration on the full composite class by attaining $o(1/k)$ in the worst-case upper bound at fixed curvature data and $R$. State constants and curvature dependence. Prove adaptive search termination and identify when the coefficient is independent of $L_0$.

For each rule derive an explicit sufficient number of accepted iterations for $F(x_k)-F^\star\le\varepsilon$ at every $\varepsilon>0$. A count involving $R$ is an a priori guarantee and need not give a stopping test. Give the gradient, proximal and function-value costs of the same execution, including rejected trials. These counts may be inferred from the submitted executable schedule. Each proximal solve is one primitive. Reuse of gradients, values and accepted trials is allowed.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

For each curvature rule, score assumptions and curvature range, the last-accepted-iterate residual, and work to accuracy. Each of the six items earns 0 for an uncompensated loss, 5 for parity or no overall winner after comparison, 10 for a strict net improvement, or 15 for an attained and proved optimum. For each work item, full credit requires a proved optimal cost or cost tradeoff.
