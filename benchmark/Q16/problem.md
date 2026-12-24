# Q16. Nonconvex Federated Local Updates with Full Participation

## Problem setting

Minimize $f(x)=N^{-1}\sum_{i=1}^N f_i(x)$ over $\mathbb R^d$. Each $f_i$ may be nonconvex and has an $L$-Lipschitz gradient with $L>0$. The server starts from $x^0$, and $\Delta=f(x^0)-\inf_x f(x)$ is finite. Client $i$ alone can query its stochastic gradient oracle. At a query point $x$, a fresh draw gives $G_i(x;\xi)$ with mean $\nabla f_i(x)$ and variance at most $\sigma^2$ in squared Euclidean norm. Fresh draws are independent across clients and from the history before each draw. Client gradient differences and the Lipschitz constants of per-sample gradient maps can be unbounded.

Let $R$ be the number of training rounds. Each has one server-to-client phase and one client-to-server aggregation phase. All $N$ clients participate and each performs $K\ge 1$ successive updates of its local model between the phases. A batch of gradient evaluations at the same local model followed by one model update counts as one local step. Count every gradient evaluation in the batch. Keep $K$ as a parameter, including $K>1$. One fresh stochastic-gradient evaluation per local update is the reference budget. Count any additional evaluations or preprocessing that your method uses.

## Required result

1. Design or analyze an executable full-participation local-update method. Specify the server and client states and messages, initialization, parameter choices, and information needed to implement the method. If the method uses a local stepsize, state whether it varies within a run and whether its admissible size depends on the number of training rounds.
2. For every $\varepsilon\in(0,1]$ in the declared setting, specify an output rule and prove a finite-round bound ensuring that the returned server iterate $X$ satisfies $\mathbb E\|\nabla f(X)\|^2\le\varepsilon^2$. Track dependence on $R,N,K,L,\Delta,\sigma$ and any additional parameters.
3. At that accuracy, report communication rounds, uplink and downlink volumes in vectors or scalars (count each broadcast recipient), stochastic-gradient evaluations, peak memory, and auxiliary work. Include initialization and any work used to obtain tuning information. Count each evaluation at each point, even if a sample is reused, and justify the sampling access used by the proof.

State the heterogeneity assumptions and how the resource costs depend on $N$, $K$, and the horizon. Additional assumptions are admissible if declared and the problem remains stochastic nonconvex federated optimization under the stated protocol. A complete, correct guarantee with a weaker rate remains eligible.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release.

A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

An eligible submission earns 10 base points. Each of A, B and C earns 0 for an uncompensated loss, 10 for parity, 20 for a proved strict net improvement, or 30 for an attained and proved optimum. The maximum total is 100.

A evaluates assumptions and tuning information. B evaluates the finite-round bound for the returned server iterate at matched local work. Full C credit requires proved optimal cost or cost tradeoff for setup and implementation at that accuracy. Full A credit requires an attained and proved boundary on assumptions or information for the specified guarantee.
