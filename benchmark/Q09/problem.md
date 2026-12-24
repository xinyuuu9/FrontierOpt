# Q09. Decentralized Matrix Optimization with Muon Updates

## 1. Setting

Consider $N\ge2$ agents solving

$$
\min_{X\in\mathbb R^{m\times n}} f(X):=\frac1N\sum_{i=1}^N f_i(X).
$$

The local objectives need not be convex. Agents communicate over a fixed directed graph $\mathcal G=([N],\mathcal E)$, where $(i,j)$ means that agent $i$ can send information to agent $j$. Write $\|\cdot\|$ and $\|\cdot\|_*$ for the spectral and nuclear norms. Assume:

(a) There exists $f_{\mathrm{low}}\in\mathbb R$ such that $f(X)\ge f_{\mathrm{low}}$ for all $X\in\mathbb R^{m\times n}$.

(b) There exists $L_*>0$ such that

$$
\|\nabla f_i(X_i)-\nabla f_i(Y_i)\|_*\le L_*\|X_i-Y_i\|
\qquad\forall X_i,Y_i\in\mathbb R^{m\times n},\ i\in[N].
$$

(c) There exists $V\in\mathbb R^{m\times n}$ such that the following conditions hold for every causal sequence of stochastic-gradient queries. Index sampling stages by $t=0,1,\ldots$; these need not coincide with algorithm iterations. Let $\mathcal F_{t-1}$ contain all earlier oracle responses and messages, together with the algorithmic randomness used to select the stage-$t$ queries; $\mathcal F_{-1}$ denotes the initial history. All query decisions and query points $Q_i^{(t)}\in\mathbb R^{m\times n}$ must be $\mathcal F_{t-1}$-measurable and fixed before any response from stage $t$ is observed. For each queried agent, define $E_i^{(t)}:=G_i(Q_i^{(t)};\xi_i^{(t)})-\nabla f_i(Q_i^{(t)})$; otherwise set $E_i^{(t)}=0$. Require

$$
\mathbb E[E_i^{(t)}\mid\mathcal F_{t-1}]=0,
\qquad
\mathbb E[(E_i^{(t)})^\top E_i^{(t)}]\preceq V^\top V
\qquad\forall i\in[N],\ t\ge0.
$$

The second-moment bound here is unconditional and applies to the actual adaptive query process. No independence between agents' noises within the same sampling stage is required.

(d) The mixing matrix $W\in\mathbb R^{N\times N}$ associated with $\mathcal G$ is primitive and doubly stochastic: $W\ge0$, $W^j>0$ for some positive integer $j$, $\mathbf1^\top W=\mathbf1^\top$, and $W\mathbf1=\mathbf1$.

In addition, require

$$
\lambda:=\left\|W-\frac1N\mathbf1\mathbf1^\top\right\|<1,
$$

where $\mathbf1\in\mathbb R^N$ is the all-ones vector.

## 2. Design Constraints

Agent $i$ has stochastic-gradient access only to $f_i$ and knows its incident edges and mixing weights, with $w_{ij}=0$ for $i\ne j$ when $(j,i)\notin\mathcal E$. Start from $X_i^{(0)}=X^{(0)}$.

Preserve Muon's exact matrix-sign direction: for nonzero $H$ with compact SVD $H=U\Lambda Q^\top$, define $\mathrm{msgn}(H)=UQ^\top$ and $\mathrm{msgn}(0)=0$. For locally constructed first-order surrogates $H_i^{(k)}$ and shared scalar steps $\eta_k>0$, require

$$
\bar X^{(k+1)}=\bar X^{(k)}-\frac{\eta_k}{N}\sum_i\mathrm{msgn}(H_i^{(k)}),
\qquad \bar X^{(k)}:=\frac1N\sum_iX_i^{(k)}.
$$

Use only causal local oracle information and messages along directed edges; estimator and consensus-correction design is open. Each iteration permits $O(1)$ oracle queries per agent and $O(1)$ communication rounds, each carrying $O(mn)$ scalars per directed edge. These constants are independent of the horizon, problem size, and network. One round permits one edge hop. Count all iterations used for initialization, inner work, or waiting in $K$, and include all executed operations in the corresponding resource budgets; global aggregation is not free. Any scalar problem bounds used for tuning must be declared as inputs; no exact nonlocal function or gradient evaluations are supplied.

## 3. Required Guarantees

Define $\bar g^{(k)}:=N^{-1}\sum_i\nabla f_i(X_i^{(k)})$ and $D^{(k)}$ by vertically stacking $X_i^{(k)}-\bar X^{(k)}$. Design an algorithm and derive explicit finite-time upper bounds for

$$
S_K:=\frac1K\sum_{k=0}^{K-1}\mathbb E\|\bar g^{(k)}\|_*,
\qquad
C_K:=\max_{0\le k<K}\|D^{(k)}\|.
$$

Give valid parameter choices for horizon-$K$ runs ensuring both upper bounds vanish as $K\to\infty$, and derive the resulting convergence rates. The consensus upper bound must be deterministic and hold almost surely. Both guarantees must cover the entire stated class. Expose dependence on node count, smoothness, noise, network, and initialization. The two upper bounds must have no explicit dimension factors beyond the noise and initialization quantities. Provide complete algorithm specifications and proofs.

For targets $\varepsilon_s,\varepsilon_c>0$, derive from the two finite-time bounds under one admissible horizon-dependent tuning family a certified sufficient horizon $K_{\mathrm{cert}}(\varepsilon_s,\varepsilon_c)$ for both $S_K\le\varepsilon_s$ and $C_K\le\varepsilon_c$, and the corresponding oracle, communication, computation, and memory costs. Distinguish declared inputs used by the algorithm from analysis-only quantities appearing in these certificates; an observable stopping rule is not required.

Report queries per agent and across the network, sequential one-hop rounds and scalar volume per edge and across the network, and cumulative arithmetic and peak storage per agent.

Cite the source and version of each external result you use. State what it establishes, justify its application here, and identify your own contribution.

## 4. Evaluation Criteria

A correct, complete submission proving the required full-class stationarity and consensus guarantees earns 10 base points. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

The comparison baseline is the best-known applicable result fixed before release. Score each row separately. The maximum total is 100.

| Dimension | Uncompensated loss | Parity | Strict net improvement | Attained and proved optimum |
|---|---:|---:|---:|---:|
| Assumptions and tuning information | 0 | 10 | 20 | 30 |
| Complete stationarity bound | 0 | 5 | 10 | 15 |
| Complete uniform consensus bound | 0 | 5 | 10 | 15 |
| Oracle queries per agent and across the network | 0 | 10/3 | 20/3 | 10 |
| Communication rounds and transmitted volume | 0 | 10/3 | 20/3 | 10 |
| Cumulative arithmetic and peak storage per agent | 0 | 10/3 | 20/3 | 10 |

Each error bound includes its parameter dependence, transient terms and range of valid horizons. Compare costs for the same pair of accuracies using one compatible algorithm and tuning policy. Full credit in a cost row requires a proved optimal cost or cost tradeoff for that row.
