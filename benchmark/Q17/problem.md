# Q17. Nonconvex Federated Local Updates with Partial Participation

## Problem setting

Minimize $f(x)=N^{-1}\sum_{i=1}^N f_i(x)$ over $\mathbb R^d$, with $N\ge2$, $L$-Lipschitz local gradients for $L>0$, possibly nonconvex $f_i$, and finite initial gap $\Delta=f(x^0)-\inf_x f(x)$. Only client $i$ can query its local gradient oracle. A fresh query at $x$ has conditional mean $\nabla f_i(x)$ and conditional squared variance at most $\sigma^2$. Fresh draws are independent across clients and from the history before the draw. Client gradient differences and the Lipschitz constants of per-sample gradient maps can be unbounded.

Let $R$ be the number of training rounds. In each round a fresh uniformly random subset of exactly $S$ clients is sampled without replacement, independently of the history. Only those clients communicate or query local oracles in that round. A round has one server-to-client phase and one aggregation phase, with $K\ge1$ successive local updates per selected client between the phases. Use one fresh stochastic-gradient evaluation per local update as the unit of comparison. A separate initialization phase may involve all clients to initialize auxiliary state, at its stated cost. Any update of the training model is a training round and follows the stated participation rule. Cover partial participation $1\le S<N$ and keep $N,S,K$ as parameters. The endpoint $S=N$ may also be treated.

## Required result

1. Design or analyze an executable local-update method that handles drift or stale client information under random participation. Specify the server and client states, updates for selected and idle clients, initialization, tuning inputs, and output rule.
2. Prove a finite-round bound in the stochastic setting and give a feasible run returning a server iterate $X$ with $\mathbb E\|\nabla f(X)\|^2\le\varepsilon^2$ for any target $\varepsilon\in(0,1]$ in your declared setting. Include expectation over client sampling, stochastic gradients, initialization, and output selection where applicable. Retain dependence on $R,N,S,K,L,\Delta,\sigma$, and quantify the effect of any other required initial statistics.
3. Account for training and setup at the same accuracy. For any setup phase, report who participates, its size, and its cost. Report training rounds, stochastic-gradient evaluations, separate uplink and downlink volumes in vectors or scalars per recipient, auxiliary work, and peak storage. Include the cost of obtaining tuning inputs, count every gradient evaluation, and justify any sample reuse.

Seek a vanishing bound that uses the $SK$ evaluations per training round effectively and limits the participation-dependent transient and the cost of any initialization used. These are improvement goals. Additional assumptions may be stated and scored, provided the task remains stochastic nonconvex local optimization under the prescribed partial participation. Complete weaker guarantees remain eligible.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release.

A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

An eligible submission earns 10 base points. Each of A, B and C earns 0 for an uncompensated loss, 10 for parity, 20 for a proved strict net improvement, or 30 for an attained and proved optimum. The maximum total is 100.

A evaluates partial-participation assumptions and information. B evaluates the returned-iterate bound under the stated sampling law. Full C credit requires proved optimal cost or cost tradeoff for combined setup and training. Full A credit requires an attained and proved boundary on assumptions or information for the specified guarantee.
