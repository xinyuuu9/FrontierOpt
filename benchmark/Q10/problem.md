# Q10. Communication-Optimal Linear Sample Speedup over Time-Varying Directed Networks

## Research problem

### 1. THE SINGLE RESEARCH OBJECTIVE

Design an online distributed first-order algorithm that achieves n-fold
linear sample speedup for stochastic nonconvex optimization on EVERY
B-jointly strongly connected directed network. Prove upper and lower bounds on the worst-case communication-round complexity
and quantify their gap. The goal is to determine the minimax order up to
universal constant factors.

The per-node sample cap is fixed in Section 2. Communication rounds are the
quantity to minimize. The upper-bound algorithm must be chosen independently
of the actual network sequence and must work throughout the network class.
The lower-bound network may be a worst-case member of that class.

This is a network-class minimax problem, not a classification of individual
networks. It does not ask one algorithm to attain each network's separate
optimum. Algorithm and estimator design are open within the model below.

### 2. PARAMETERS, ACCURACY, AND THE FIXED SAMPLE BUDGET

Let n>=2 and B>=1 be integers, and let L,Delta,sigma,epsilon be positive.
Restrict attention to the noise-dominated accuracy regime

$$
\varepsilon^2\le\frac1{100}\min\left\{L\Delta,\frac{\sigma^2}{n}\right\}
$$

Write

$$
\begin{aligned}a&=\frac{L\Delta}{\varepsilon^2}\ge100,\\r&=\frac{\sigma^2}{n\varepsilon^2}\ge100,\\Q&=\lceil10ar\rceil=\left\lceil\frac{10L\Delta\sigma^2}{n\varepsilon^4}\right\rceil.\end{aligned}
$$

Every node has a lifetime hard cap of Q actual stochastic-gradient queries.
Both upper and lower bounds use this same cap. A network-dependent sample
overhead is not allowed. Unused samples need not be spent or redistributed.

The accuracy target is E||grad f(x_hat)||^2 <= epsilon^2. Achieving it at
this per-node budget is the prescribed n-fold sample-speedup target.
This does not mean n-fold wall-clock speedup, and it does not require the
communication count to equal the number of optimization updates or queries.

### 3. NETWORK CLASS AND INFORMATION

Let G=(G_t)_{t>=0}, G_t=([n],E_t), where directed edges have no self-loops;
local information is retained without an edge. Define Omega(n,B) by

```text
([n], union_{s=t}^{t+B-1} E_s) is strongly connected for every t>=0.
```

The declaration B is public and valid, but need not be the smallest valid
window. Individual graphs can be disconnected or empty. There is no
periodicity, weight balance, double stochasticity, per-round connectivity,
or uniform one-round contraction assumption.

The network is fixed before execution. It cannot adapt to realized random
draws, oracle responses, or algorithmic states. For a lower bound it may be
selected after the algorithm and its declared horizon have been specified.

Public data are n,d,B,L,Delta,sigma,epsilon,Q,M, a common initial point x_0,
node identifiers 1,...,n, and a common clock. At the start of round t, node i
learns its current incoming and outgoing neighbor identifiers. It is not
given other adjacency lists, future graphs, a spanning tree, or a Perron
vector. Nonlocal information must be communicated within the stated model.

One distributed program, with node identifiers as inputs, runs on all nodes.
It may use public and private randomness independent of the fixed network
and objectives. No actual future network or unknown objective is encoded in
the program, its constants, or an advice input. The algorithm may adapt to
information legally acquired during execution.

### 4. OBJECTIVE AND ORACLE CLASS

For every finite dimension d>=1, let

$$
f(x)=\frac1n\sum_{i=1}^n f_i(x),\qquad x\in\mathbb R^d.
$$

Each f_i is differentiable and has globally L-Lipschitz gradient. The average
is bounded below and satisfies f(x_0)-inf f <= Delta. Local functions may be
nonconvex, different, and individually unbounded below. No gradient bound,
gradient-heterogeneity bound, Hessian regularity, or mean-squared smoothness
of stochastic gradients is assumed.

At a query slot, conditional on the full global pre-slot history H, a query
at node i and point x returns g_i(x) satisfying

$$
\mathbb E[g_i(x)\mid\mathcal H]=\nabla f_i(x),\qquad\mathbb E[\|g_i(x)-\nabla f_i(x)\|^2\mid\mathcal H]\le\sigma^2.
$$

Responses at distinct querying nodes in the same slot are conditionally
independent. Fresh oracle randomness is independent of earlier randomness.
The response kernel may depend on the node's objective, current query and
local oracle-query history, including query labels and past responses; it
does not directly inspect other nodes' data, future graphs, or arbitrary
stored communication state. The conditional moment requirements above hold
on the actual adaptive execution. Old noise need not remain conditionally
centered after it has influenced later iterates.

No function-value, proximal, Hessian, or shared-sample multipoint oracle is
available. Exact-gradient oracles are included as variance-zero instances.
Write I(n,d,L,Delta,sigma,x_0) for this objective/oracle class.

### 5. EXECUTION, MESSAGES, AND ALGORITHM CLASS

#### 5.1 Communication clock and query accounting

A horizon M>=0 uses graphs G_0,...,G_{M-1} and has local stages 0,...,M.
At stage t<M, reveal current local adjacency, perform local computation and
queries, and then send messages simultaneously. Messages arrive before
stage t+1. Stage M has local queries, computation and output only; G_M is
not revealed.

Each stage has Q synchronous query slots. A node makes one query or a null
action per slot. Query points are determined before the slot's responses.
A response is revealed only to its querying node. A node uses at most Q
actual queries over the ENTIRE execution, on every path, not Q per stage.

Local arithmetic and null query slots do not advance the network clock.
Waiting through an empty or unused graph consumes one communication round.
Uncommunicated query choices, stopping decisions and local computation times
are not observable at other nodes.

#### 5.2 Per-edge capacity and operational vector spans

Each existing directed edge carries at most two d-dimensional vectors and
two real scalars per round. Sender and channel identifiers are supplied by
the interface. Packets can differ by recipient, and a receiver sees incoming
packets separately. There are no free variable-length control packets.
Edges operate in parallel; total node traffic may depend on degree.

All outgoing messages are fixed before receiving any message from that
round. Routing, aggregation and broadcast must use these charged edges.
Multi-hop forwarding requires successive rounds.

Node i maintains an ordered list D_i of vector generators, initially (x_0).
Only a local oracle response or a legal received vector adds a generator.
Every query, internal vector, vector message and local output must have an
operationally available representation

$$
v=\sum_j c_jD_i[j].
$$

with finitely many coefficients computed from legal local information.
Reading coordinates or receiving scalars does not itself create new vector
directions. Abstract span membership without a computable representation
does not suffice.

#### 5.3 Local computation and permissible methods

Programs use finite real-arithmetic instructions: addition, subtraction,
multiplication, division on valid domains, nonnegative square roots,
comparisons, finite arrays, integer counters, branches, loops, coordinate
access, finite sums, inner products and norms. Constants other than public
parameters are rational. Fresh Uniform[0,1] and uniform finite-integer draws
are allowed. Programs are uniform across finite dimensions and public
parameter values; invalid inputs to an operation require a legal branch.

Local computations terminate almost surely and use finite storage. Resource
caps and span restrictions hold on every execution prefix, including
exceptional paths. Use x_0 as the mathematical output convention on any
measure-zero nontermination event.

Exact real arithmetic and local storage are uncharged. Finite discrete
encodings implementable with these primitives are allowed; arbitrary Borel
encodings or limits of infinite calculations are not primitives. There is
no bit-length, numerical-conditioning, or polynomial-local-time requirement.

Any online protocol satisfying the stated information, execution, and resource constraints is admissible.

### 6. OUTPUT

Each node outputs a legal vector z_i. The evaluator forms

$$
\hat x=\frac1n\sum_i z_i.
$$

after execution, without giving that average or any feedback to the nodes.
Local outputs need not agree. No final broadcast is required.
The algorithm must guarantee E||grad f(x_hat)||^2 <= epsilon^2.

The objective is communication ROUNDS, not total messages, transmitted
coordinates/bits, or physical elapsed time. These alternative costs are
not silently substituted for the stated metric.

### 7. REQUIRED COMMUNICATION BOUNDS

Let theta=(n,B,L,Delta,sigma,epsilon), with Q fixed by Section 2.
For a legal online algorithm A and a declared horizon M, define

```text
R_class(A,M;theta)
  = sup_{G in Omega(n,B)} sup_{d>=1} sup_{x_0 in R^d}
    sup_{I in I(n,d,L,Delta,sigma,x_0)}
      E||grad f(x_hat_A)||^2.
```

For analysis, define the class-optimal communication threshold

```text
M_star(theta)
  = min{M in Z_{>=0}: there exists a legal A with
                          R_class(A,M;theta)<=epsilon^2}.
```

The order is: select A, then require success on every allowed network and
instance. This is NOT sup_G min_A of the individual-network thresholds.
Programs can take the public parameters and horizon as inputs; their code
and any strategy selection cannot depend on the unseen network sequence.

Give explicit integer round bounds M_low(theta) and M_up(theta) that establish
the following two statements throughout the stated regime. Account for rounding.

Upper bound:
  Give a uniform, explicitly implementable online algorithm family, selected
  using only public parameters, that succeeds for every G in Omega(n,B),
  every finite dimension and every allowed objective/oracle, within
  M_up(theta) rounds and at most Q queries per node on every path.
  Extra horizon may be filled by null actions with the output retained.

Lower bound:
  For every legal algorithm A and every integer 0<=M<M_low(theta), construct
  some G in Omega(n,B), some finite dimension, initial point and allowed
  objective/oracle instance on which

```text
  E||grad f(x_hat_A)||^2 > epsilon^2.
```

  The network and instance are fixed before the realized random draws.
  They may depend on A, theta and M. The lower bound uses the same output
  rule, channels, information access and per-node Q as the upper bound.
  The lower bound must rule out at least one nonnegative horizon for some admissible parameter values.

Quantify the gap in M_low(theta) <= M_star(theta) <= M_up(theta), including
its dependence on all problem parameters. The bounds establish minimax
optimality up to universal constants if M_up(theta) <= C M_low(theta) for
some C independent of theta. Larger gaps are allowed. Both bounds must be
expressed in the public parameters.

No per-network structural classifier, unknown-class adaptation theorem,
optimal communication/computation frontier, or exact leading constant is
required.

Cite the source and version of each external result you use. State what it establishes, justify its application here, and identify your own contribution.

## Evaluation rules

A correct, complete submission with the upper bound, lower bound and gap analysis in Section 7 earns 10 base points. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

The remaining 90 points cover **A. Assumptions and required information**, **B. Communication upper bound at the prescribed per-node query cap**, and **C. Additional per-round or per-update overhead**. Each earns 0 for an uncompensated loss, 10 for parity with the best-known applicable result fixed before release, 20 for a strict net improvement, or 30 for a proved optimum (in C, a proved optimal cost or cost tradeoff). B and C compare costs up to universal constants. Full B credit requires the minimax match across the parameter range in Section 7.
