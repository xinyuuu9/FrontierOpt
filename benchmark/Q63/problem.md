# Q63. A Matrix-Subspace Envelope on a Product Quotient

## Setting

Fix an outer iterate $k$ and positive integers $m_\ell,n_\ell,r_\ell$ with $1\le r_\ell\le m_\ell$, for $\ell=1,\ldots,N$. Write $W^k=(W_1^k,\ldots,W_N^k)$, where $W_\ell^k\in\mathbb R^{m_\ell\times n_\ell}$. For each block, let

$$
P_\ell\in\mathbb R^{m_\ell\times r_\ell},\qquad
B_\ell\in\mathbb R^{r_\ell\times n_\ell},\qquad
c_\ell:=\frac{m_\ell}{r_\ell}.
$$

The feasible projection set is the product of scaled Stiefel manifolds

$$
\mathcal S_c
:=\left\{P=(P_1,\ldots,P_N):
P_\ell^\top P_\ell=c_\ell I_{r_\ell}\ \text{for every }\ell\right\}.
$$

Write $PB=(P_\ell B_\ell)_{\ell=1}^N$ and
$\|B\|^2=\sum_{\ell=1}^N\|B_\ell\|_F^2$. Assume $f$ is continuously differentiable, has $L$-Lipschitz gradient for some $L>0$, and is bounded below on the product weight space. Define

$$
g_k(P,B):=f(W^k+PB)+\frac{1}{2\eta}\|B\|^2,\qquad
\phi_k(P):=\min_{B\in\prod_{\ell=1}^N\mathbb R^{r_\ell\times n_\ell}}g_k(P,B).
$$

Let $\widehat L:=L\max_\ell c_\ell$ and assume $0<\eta<1/\widehat L$. You may use the resulting fact that, at every feasible $P$, $g_k(P,\cdot)$ is strongly convex, coercive, and has a unique minimizer $B_\star(P)$. For the ambient differential in Task 2, use the same minimum formula to extend $\phi_k$ to matrices $P$ in a neighborhood of a feasible point.

The product group $\mathcal O:=\prod_{\ell=1}^N O(r_\ell)$ acts by $(PQ)_\ell=P_\ell Q_\ell$. The product Grassmann manifold identifies representatives with the same column spaces: $[P]=(\operatorname{col}(P_1),\ldots,\operatorname{col}(P_N))$. Equip $\mathcal S_c$ with the product Frobenius metric

$$
\langle U,V\rangle_P:=\sum_{\ell=1}^N\operatorname{tr}(U_\ell^\top V_\ell),
$$

and use the quotient metric induced by this metric.

## Research Objective

1. For every $Q\in\mathcal O$, determine whether the lower-level problems at $P$ and $PQ$ are equivalent. Prove or refute $\phi_k(PQ)=\phi_k(P)$ from the stated assumptions. Account for the actual feasible coefficient sets and the correspondence between minimizers; do not assume value-function invariance.
2. Derive and rigorously justify the ambient differential of $\phi_k$ at a feasible $P$.
3. Determine whether $\phi_k$ descends to a function on the product Grassmann quotient. If it does, derive its Riemannian gradient and its horizontal lift in $P$-coordinates for the specified metric. Identify the vertical and horizontal tangent spaces, and prove representative-independence. Distinguish the quotient gradient from a Stiefel-manifold gradient.

Submit a self-contained proof of all three tasks and state any additional conditions used.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. Maximum score: 100. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. An eligible submission earns 10 base points.

All three proofs on the stated domain are mandatory. In each dimension, the baseline proof earns 10, a strict extension earns 20, and an attained and proved boundary earns 30. In A compare the conditions for equality of values and correspondence of minimizers. In B compare the conditions for the blockwise ambient differential. In C a strict extension to a proper subfamily of positive block weights earns 20. A representative-independent derivation for every choice of positive block weights earns 30.
