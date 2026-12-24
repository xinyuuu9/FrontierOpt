# Q31. Can the given inverse-Hessian iteration fail to converge?

Consider unconstrained minimization of a twice continuously differentiable function $f:\mathbb R^n\to\mathbb R$. Assume that there are constants $0<m\le M<\infty$ such that

$$
mI\preceq\nabla^2 f(x)\preceq MI\qquad\text{for every }x\in\mathbb R^n.
$$

For $H_0\succ0$, write $g_k=\nabla f(x_k)$. The iteration takes $d_k=-H_kg_k$, $s_k=\alpha_k d_k$, $x_{k+1}=x_k+s_k$, $y_k=g_{k+1}-g_k$, and updates

$$
H_{k+1}=H_k-\frac{H_ky_ky_k^\top H_k}{y_k^\top H_ky_k}
              +\frac{s_ks_k^\top}{s_k^\top y_k}.
$$

Fix $0<c_1<c_2<1$. A positive step length is admissible when it satisfies both endpoint tests below.

$$
f(x_{k+1})\le f(x_k)+c_1g_k^\top s_k,\qquad
\lvert g_{k+1}^\top s_k\rvert\le c_2\lvert g_k^\top s_k\rvert .
$$

## Research Objective

Does every run of this iteration converge to the unique minimizer? Give a counterexample by proving that for at least one dimension and one admissible pair $(c_1,c_2)$, there exist a single objective $f$, a starting point, a positive definite $H_0$, and an infinite sequence of positive step lengths for which $\lVert g_k\rVert$ fails to tend to zero.

1. Specify the dimensions and parameter pairs covered by the proof. The data may depend on the dimension and the pair. Give global Hessian bounds with their dependence on the data, and state how $H_0$ is chosen.
2. Prove that one function realizes all the values and gradients used, that the stated updates are well defined, and that both endpoint tests hold at every iteration. An existence proof for the accepted steps suffices.
3. Prove the asserted asymptotic behavior of the actual gradients. State which parts of the argument are imported if you use external results, and justify their hypotheses.

The research targets are broad coverage of dimensions and step-acceptance parameters, failure on objectives with tightly controlled global curvature, and a positive limit of the gradient norms, ideally even with a prescribed initialization. A complete counterexample in a narrower setting qualifies for scoring. An optimality proof for one dimension of the score still requires a complete counterexample.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (dimension and step-acceptance parameter coverage), B (global conditioning) and C (gradient failure and initialization) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum.
