# Q57. Compressed Consensus with Perturbation Stability

## 1. Research Objective

A network of $n$ agents exchanges messages only along its communication edges.
Agent $i$ initially holds a vector $a_i\in\mathbb R^d$.
The agents must reach the arithmetic average of their initial vectors using compressed neighbor messages.

The communication method must also accommodate local innovations $r_i^k$.
Write $R^k$ for the matrix whose rows are $(r_i^k)^\top$, and define the moving reference
$$
m^k=\frac1n\sum_{i=1}^n a_i
+\frac1n\sum_{t=0}^{k-1}\sum_{i=1}^n r_i^t.
$$
For local estimates $x_i^k$, the tracking error is
$$
\mathcal E_k=\sum_{i=1}^n\|x_i^k-m^k\|^2.
$$

Formulate a nontrivial network and compression model, design an implementable communication method, and prove a quantitative bound on $\mathbb E\mathcal E_k$.
The bound must include both convergence without innovations and stability under nonzero innovations.
It must cover deterministic forcing and conditionally centered random forcing, with their contributions identifiable.

Choose and justify the assumptions needed for the result.
The problem class must include arbitrary initial data and genuinely compressed communication; restricting the task to initially identical vectors or exact communication alone is insufficient.

## 2. Mandatory requirements

### 2.1 Model and information

Specify the graph assumptions, permitted local operations, message contents, compression guarantees, and information available to each agent.
Define one communication round and state whether different message evaluations within a round share a random map or use fresh randomness.
State the admissible innovation processes, their moment bounds, and their dependence on the history and current communication randomness.

Identify any graph or compression parameters used by the method.
If a parameter is estimated rather than given, count its estimation cost.

### 2.2 Communication method

Provide complete pseudocode or recurrences, including local state, initialization, the timing of innovations, message exchanges, updates, and the reported estimates.
Explain how the arithmetic average is preserved or tracked.
If the average is not preserved exactly, include the resulting mean error in $\mathcal E_k$.

Initialization must be locally implementable under the declared communication rules.
Any initial exchange, preprocessing, or final aggregation must be included in the resource count.

### 2.3 Convergence and stability

Prove all of the following:

1. A nontrivial finite-time bound for the unperturbed case $R^k=0$, including the communication required to achieve a stated mean-square accuracy.
2. A finite-time stability bound under admissible deterministic innovations.
3. A finite-time stability bound under admissible conditionally centered random innovations.

A single theorem may establish all three results.
The error bounds must retain the network, compression, initialization, innovation-size, and time dependencies.
If an auxiliary energy is used, prove its relation to $\mathcal E_k$ and bound its initial value in terms of the actual input and initialization.
Rescaling an auxiliary energy does not by itself constitute a stronger tracking guarantee.

A slower but meaningful and correctly proved rate, or a larger but finite stability gain, can satisfy the mandatory requirements.
Matching the comparison baseline is a strength target, not an additional eligibility condition.

### 2.4 Resources

At the same target accuracy, report communication rounds, messages and effective payload per round, compression evaluations, additional local arithmetic, and necessary persistent and temporary storage.
Include initialization and any parameter-estimation costs.
Claims about bits must state an encoding model; a distortion parameter alone does not determine a bit count.
All reported guarantees and costs must be achieved by compatible parameter choices of the same method.

## 3. Optional work and submission

Lower bounds, necessity results for assumptions, and proofs of minimal resource requirements are optional.
They may support the highest scoring tier, but do not replace the mandatory method and stability analysis.

Include the model and assumptions, method and parameters, convergence and stability proofs, resource table, and comparison scope in any clear order.
For an imported result, identify its source and version, state the relevant hypotheses and conclusion, and justify its application.
No literature survey is required.

## 4. Evaluation

The comparison baseline is the best-known applicable result fixed before release. Maximum score: 100. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content also gives a total of 0. No reproduction target is designated for this problem. An eligible submission earns 10 base points. Each of the nine items earns 0 for an uncompensated loss, 10/3 for parity, 20/3 for a strict net improvement, or 10 for a proved optimum.

A1–A3 compare network, compression/randomness, and initialization/innovation assumptions. B1–B3 compare unperturbed convergence and the deterministic and centered-random responses. C1–C3 compare payload, computation and storage separately. A proved boundary, a matching protocol-wide limit on the physical tracking error, or an attained minimum of the scored cost earns 10 in its item. The bound must match up to universal constants for B optimality. A proved optimal tradeoff also earns full credit within a jointly measured cost item. Exact cost savings are assessed in the declared units.
