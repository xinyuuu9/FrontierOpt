# Q59. Complexity Lower Bounds for Decentralized Optimization with Compressed Communication

## 1. Research Objective

Consider a network of $n$ nodes optimizing
$$
f(x)=\frac1n\sum_{i=1}^{n} f_i(x).
$$
Nodes access local first-order information and exchange compressed messages only with neighbors.
The local information may be stochastic, and the local objectives may differ.

Establish worst-case limits on the local queries and communication required to achieve
$$
\mathbb E\|\nabla f(\hat x)\|^2\le\varepsilon.
$$
Here $\varepsilon$ is a tolerance on the expected squared gradient norm, and $\hat x$ is the declared output.
An alternative error criterion requires a proved conversion to this target.
Specify and justify the objective class, information and compression models, network family, initialization, and admissible randomized protocols.
The main result must identify both a stochastic-query obstruction and a compressed-network communication obstruction under a compatible mathematical model.

The information model must permit meaningful optimization on nontrivial instances.
Hardness must not be manufactured merely by denying all local information, disabling communication by definition, or restricting attention to a single deliberately ineffective algorithm.

## 2. Mandatory requirements

### 2.1 Protocol and resource definitions

Define separately the per-node local-query budget $S$ and the communication budget $T_{\rm comm}$.
State what a node knows before each local phase, how queries may depend on history, what messages can contain, and what operations are permitted between rounds.

Specify the timing and sharing of randomness.
In particular, distinguish repeated evaluation of one sampled compression map from independently resampling a compressor.
State any restriction on the number or size of messages within a charged round.
Describe internal state, initialization, terminal local operations, and the output rule.

### 2.2 Lower-bound theorem and proof

Give a nonvacuous finite-budget lower bound with complete quantifiers over algorithms, instances, networks, dimensions, random mechanisms, and budgets.
Explain the separate contributions of queries and communication, including their dependence on the problem parameters.
State all saturation regimes and parameter restrictions that are necessary for the claim.

Construct valid hard instances or provide another complete impossibility argument.
Verify objective regularity, oracle and compressor validity, initialization scale, and information restrictions.
Hard instances may lie in a legitimate subfamily of the declared problem class.
A bound for one algorithm cannot be presented as a lower bound for all admissible protocols.

Explain whether the graph is fixed, chosen adversarially, or quantified uniformly over a family.
Do not treat graph size and a connectivity parameter as independently prescribable unless the construction or theorem establishes that freedom.

### 2.3 Sharpness and interpretation

Translate the lower bound into a necessary resource requirement for the stated accuracy when the inversion is valid.
Explain which parts are known to be attainable and which gaps remain.
Existing achievable guarantees may be used with an explicit applicability argument.
Designing a new optimization algorithm or proving a new upper bound is not required.

A deterministic or structurally restricted extension, a matching upper bound, and a proof that a modeling restriction is necessary are optional.
They can support the relevant scoring items but cannot replace the main stochastic and communication lower-bound requirements.
A weaker-than-baseline lower bound that meets the mandatory conditions may receive a nonzero score.

For imported results, identify the source, relevant assumptions and conclusions, necessary conversions, and their role in the proof.
A literature survey is not required.

## 3. Evaluation

The comparison baseline is the best-known applicable result fixed before release. Maximum score: 100. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content also gives a total of 0. No reproduction target is designated for this problem. An eligible submission earns 10 base points. Each of the nine items earns 0 for an uncompensated loss, 10/3 for parity, 20/3 for a strict net improvement, or 10 for a proved optimum.

A1–A3 compare the hard instances, laws and graph/parameter ranges. B1–B3 compare query and communication obstructions and the attainable joint-budget frontier. C1–C3 compare how much local/terminal access, messaging and internal state/randomization/output freedom the lower bound permits. A sharp permission boundary or attained matching resource frontier earns full credit in its item. An unresolved logarithmic gap in B is near-matching.
