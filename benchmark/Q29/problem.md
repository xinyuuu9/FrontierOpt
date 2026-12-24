# Q29. High-Probability Analysis of an Epoch-Constrained Bregman Variance-Reduced Method

## 1. Problem Setting

Let $d,n\in\mathbb{Z}_{>0}$ and $[n]:=\{1,\ldots,n\}$. Consider the composite finite-sum problem

$$
\min_{x\in\mathbb{R}^{d}}\ \Psi(x):=f(x)+\phi(x),\qquad f(x):=\frac{1}{n}\sum_{i=1}^{n}f_i(x),
$$

where each $f_i:\mathbb{R}^{d}\to\mathbb{R}$ is continuously differentiable and possibly nonconvex, and $\phi$ is convex and possibly nonsmooth. Let $h:\mathbb{R}^{d}\to\mathbb{R}$ be twice continuously differentiable and strictly convex. For $x,y\in\mathbb{R}^{d}$, define the Bregman divergence

$$
D_h(y,x):=h(y)-\langle\nabla h(x),y-x\rangle-h(x).
$$

For $\lambda>0$ and $v\in\mathbb{R}^{d}$, define

$$
T_{\phi,h}^{\lambda}(x,v):=\operatorname*{argmin}_{y\in\mathbb{R}^{d}}\left\{\langle v,y\rangle+\phi(y)+\lambda^{-1}D_h(y,x)\right\},
$$

and assume all argmin operations below are well-defined. The (unconstrained) primal Bregman gradient mapping is

$$
\mathcal{G}_{\phi,h}^{\lambda}(x):=\frac{x-T_{\phi,h}^{\lambda}(x,\nabla f(x))}{\lambda}.
$$

Use the Euclidean norm $\|\cdot\|$. For a compact set $\mathcal X\subseteq\mathbb{R}^{d}$, write

$$
\mu_h(\mathcal X):=\min_{x\in\mathcal X}\lambda_{\min}(\nabla^2h(x)),\qquad L_h(\mathcal X):=\max_{x\in\mathcal X}\lambda_{\max}(\nabla^2h(x)),\qquad \kappa_h(\mathcal X):=\frac{L_h(\mathcal X)}{\mu_h(\mathcal X)}.
$$

Let $\operatorname{diam}(\mathcal X):=\sup\{\|x-y\|:x,y\in\mathcal X\}$. The notation $B(x,r):=\{y\in\mathbb{R}^{d}:\|y-x\|\le r\}$ denotes a closed Euclidean ball, and $\operatorname{dist}(x,A):=\inf_{a\in A}\|x-a\|$.

## 2. Necessary Assumptions

1. For every $i\in[n]$, there is $L_i>0$ such that both $L_i h+f_i$ and $L_i h-f_i$ are convex on $\mathbb{R}^{d}$. Define

   $$
   L:=\left(\frac{1}{n}\sum_{i=1}^{n}L_i^2\right)^{1/2}.
   $$

   The smooth-adaptability assumption is required **separately for every $f_i$**, not merely for their average $f$. It implies the corresponding smooth-adaptability bound for $f$, but the individual constants $L_i$ remain relevant to the estimator analysis.

2. The kernel $h$ is $\mu$-strongly convex for some $\mu>0$, i.e.

   $$
   h(y)\ge h(x)+\langle\nabla h(x),y-x\rangle+\frac{\mu}{2}\|y-x\|^2,\qquad \forall x,y\in\mathbb{R}^{d}.
   $$

3. The kernel is kernel-conditioning regular: for every $\delta>0$ there is $\kappa_h^\delta>0$ such that

   $$
   \sup_{\substack{\mathcal X\subseteq\mathbb{R}^{d}\ \text{compact}\\ \operatorname{diam}(\mathcal X)\le\delta}}\kappa_h(\mathcal X)\le \kappa_h^\delta.
   $$

Let the initial gap be finite and denoted by

$$
\Delta_\Psi:=\Psi(x_{1,0})-\inf_{x\in\mathbb{R}^{d}}\Psi(x).
$$

## 3. Method or Research Object

Fix a radius $\delta>0$, a constant mini-batch size $b\in[n]$, an epoch length $\tau\in\mathbb{Z}_{>0}$, a step parameter $\eta>0$, an interpolation parameter $\gamma\in(0,1]$, an initial point $x_{1,0}$, and an epoch count $S\in\mathbb{Z}_{>0}$. These quantities are tunable algorithmic parameters. Their fixed choices and scalings may be determined as part of the complexity analysis.

For each epoch $s=1,\ldots,S$, construct, using information available at the epoch start, a **measurable** compact convex set $\mathcal X_s$ satisfying

$$
B(x_{s,0},\delta/2)\subseteq\mathcal X_s,\qquad \kappa_h(\mathcal X_s)\le \kappa_h^\delta.
$$

Initialize the inner iteration at $x_{s,0}$. For $k=0,1,\ldots,\tau-1$:

- At $k=0$, compute the full gradient estimator

  $$
  v_{s,0}:=\nabla f(x_{s,0})=\frac{1}{n}\sum_{i=1}^{n}\nabla f_i(x_{s,0}).
  $$

- For $k\ge1$, sample a multiset $\mathcal B_{s,k}$ of $b$ indices independently and uniformly with replacement from $[n]$, and set

  $$
  v_{s,k}:=v_{s,k-1}+\frac{1}{b}\sum_{\xi\in\mathcal B_{s,k}}\left(\nabla f_\xi(x_{s,k})-\nabla f_\xi(x_{s,k-1})\right).
  $$

- Compute the constrained Bregman proximal point

  $$
  \bar x_{s,k+1}:=\operatorname*{argmin}_{x\in\mathcal X_s}\left\{\langle v_{s,k},x\rangle+\phi(x)+\frac{1}{\eta}D_h(x,x_{s,k})\right\},
  $$

  and interpolate

  $$
  x_{s,k+1}:=(1-\gamma)x_{s,k}+\gamma\bar x_{s,k+1}.
  $$

  If $\operatorname{dist}(x_{s,k+1},\partial\mathcal X_s)\le\delta/4$, stop the inner loop early. Set $\tau_s:=k+1$ at termination (and set $\tau_s:=\tau$ if no early stop occurs), then define $x_{s+1,0}:=x_{s,\tau_s}$.

After all epochs, let $x_{\mathrm{out}}$ be drawn using a fresh random seed independent of the trajectory. Conditional on the realized trajectory, sample uniformly from the *multiset* of all generated pre-update iterates

$$
\{x_{s,k}:1\le s\le S,\ 0\le k\le\tau_s-1\}.
$$

Thus, conditional on that trajectory, each generated index $(s,k)$ has mass $1/M$, where $M:=\sum_{s=1}^S\tau_s$; repeated spatial points count with their multiplicities. The endpoint $x_{s,\tau_s}$ does not appear as an additional sample unless it is also the next epoch's $x_{s+1,0}$.

## 4. Research Objective

Using only the assumptions and the algorithm stated above, establish the high-probability convergence and component-gradient complexity of the method.

For a prescribed target accuracy $\epsilon>0$, determine suitable fixed choices of the tunable quantities

$$
b,\qquad \tau,\qquad \eta,\qquad \gamma,\qquad S,
$$

and prove a theorem of the following form.

There exists an explicitly defined event $\mathcal A$ measurable on the **joint probability space of mini-batch randomness and the fresh randomization used to select the output index conditionally on the generated trajectory** such that

$$
\mathbb E\left[
\left\|
\mathcal G_{\phi,h}^{\eta}(x_{\mathrm{out}})
\right\|^2
\;\middle|\;
\mathcal A
\right]
\le C\epsilon
$$

for an explicit universal numerical constant $C$, while

$$
\operatorname{Prob}(\mathcal A)\ge 1-r_\epsilon,
$$

where $r_\epsilon$ must be derived explicitly from the assumptions, the algorithm, and the chosen parameter values, and should satisfy

$$
r_\epsilon\to0
\qquad\text{as}\qquad
\epsilon\to0
$$

in the resulting parameter regime (in particular, distinguish **fixed $n$** from a joint limit with $n\to\infty$). This is a **conditional-expectation guarantee**, not a claim that $\|\mathcal G_{\phi,h}^{\eta}(x_{\mathrm{out}})\|^2\le C\epsilon$ holds pointwise with probability $1-r_\epsilon$.

The analysis must determine any restriction on $\epsilon$ that is required for these conclusions. Such a restriction should be derived from the proof rather than imposed in advance.

The event $\mathcal A$ is not prescribed. Its definition, and any decomposition into auxiliary good or bad events, are part of the analysis. **Output-index-dependent events are allowed**. A trajectory-only event is also acceptable, but is a stronger/different guarantee and must be proved rather than silently required as the baseline.

The guarantee must hold for the specified recursion, stopping rule and law of the actual output.

The parameter choices should be justified by the analysis. In particular, if

$$
b=O(n^\alpha)
$$

for some $\alpha\in[0,1]$, determine whether the parameters can be chosen so that the total number of sampled component gradients satisfies

$$
O\left(
\epsilon^{-1}
n^{\max\{\alpha,1/2\}}
\right).
$$

Derive the realized component-gradient count. Charge n evaluations for each full gradient and two point evaluations per uncached sampled difference. Use the realized epoch lengths and account for the memory and preprocessing needed for any reuse.

As part of the result, determine the strongest probability guarantee that follows from the analysis and, in particular, whether it implies the **lower bound**

$$
\operatorname{Prob}(\mathcal A)
\ge 1-O(n\epsilon+\sqrt{\epsilon})
$$

in the relevant parameter regime.

Establish a conditional stationarity guarantee with a justified universal constant. Compare conclusion type and probability and complexity orders on the stated parameter regime.

If the desired convergence or component-gradient complexity cannot be established under the stated assumptions, identify the exact obstruction. In that case, either provide a rigorous counterexample or state the weakest additional condition under which a corrected theorem holds and prove that corrected result.

## **5. Final Submission Requirements**

Specify the filtration, realized epoch lengths, parameter choices and accuracy regime. For a constructive result, prove the event probability, conditional stationarity of the unconstrained mapping under the actual output law, and realized gradient and auxiliary costs. Justify the local geometry and estimator control you use. For the alternative route, prove the precise obstruction or justify the weakest additional condition you assert and prove the corrected theorem. State the material dependence on $L,\mu,\delta,\kappa_h^\delta,\Delta_\Psi,n,b,\tau,\eta,\gamma,S,\epsilon$. A rigorous counterexample at the stated scope completes the obstruction route. C is graded on comparable cost evidence verifiable from the submission together with the specified iteration. If there is no such evidence, C earns 0.

## 6. Fixed comparison and evaluation rules

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions and admissible parameters), B (conditional stationarity, probability and complexity) and C (implementation overhead) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff.
