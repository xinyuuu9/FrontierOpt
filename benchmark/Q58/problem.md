# Q58. Convergence and Resource Complexity of Decentralized Optimization with Compressed Communication

## 1. Research Objective

Consider
$$
\min_{x\in\mathbb R^d} f(x),
\qquad
f(x)=\frac1n\sum_{i=1}^{n}f_i(x).
$$
Node $i$ accesses local stochastic information about $f_i$ and communicates only with its network neighbors.
Local objectives may differ, and transmitted messages are compressed.
There is no central aggregation server.

Formulate a nontrivial problem class, design an implementable decentralized algorithm, and prove a finite-budget convergence upper bound.
The main result must accommodate stochastic local information, heterogeneous objectives, and nontrivial compressed communication.
Choose and justify the mathematical assumptions and information model.
The objective is to characterize how optimization accuracy depends jointly on sampling, network propagation, compression, and initialization.

The primary accuracy criterion is
$$
\mathbb E\|\nabla f(\hat x)\|^2\le\varepsilon,
$$
where $\varepsilon$ measures the expected squared gradient norm.
Another criterion is acceptable only with a proved conversion to this target under the stated assumptions.

## 2. Mandatory requirements

### 2.1 Model and information

Specify the objective class, initialization, network model, local oracle, compression mechanism, and all parameters needed by the algorithm.
State conditional independence requirements, the order in which randomness is sampled, and whether different messages in one communication round reuse the same random map.
Explain whether parameters are known or estimated.
The assumptions must define a nonempty problem class and support a finite, nonvacuous guarantee.

Define the output and establish that the primary accuracy criterion is well defined.
Distinguish a network-average quantity used for theoretical evaluation from a point that a particular node must actually produce.
Charge any communication needed to produce the latter.

### 2.2 Algorithm and proof

Provide pseudocode or equivalent recurrences, including initialization, all local queries and messages, parameter choices, and output selection.
Prove a finite-budget upper bound for the stated stochastic problem.
For fixed admissible problem parameters, the bound must tend to zero under the algorithm's stated growing-budget scheme.
Account for disagreement, compression errors, stochastic errors, and initialization effects wherever they enter the proof.

State the valid parameter and budget ranges and identify all dependencies hidden by asymptotic notation.
Report both an error-versus-budget bound and the resources sufficient for a requested accuracy.
A multi-round or mini-batch method must use its actual query and communication budgets; different terms of one error bound are not automatically separately achieved resource budgets.

### 2.3 Resource accounting

Report per-node and network-wide oracle calls, communication rounds, messages and payload per round, extra local computation, and necessary memory.
Include initialization, parameter estimation, internal operations, and output construction.
State the encoding model before claiming a bit complexity.
Reuse of stored historical quantities is permitted, but recomputing them requires charging the corresponding queries.

### 2.4 Required deliverables and optional results

Submit the model, algorithm, upper-bound theorem and proof, resource table, and an explicit account of the theorem's scope.

A matching lower bound, an optimality certificate, deterministic specializations, and stronger-structure extensions are optional.
They may support the relevant scoring items but do not replace the stochastic upper-bound task.
Reaching the baseline rate or proving optimality is a research objective, not a condition for receiving a nonzero score.

For any imported result, identify its source and relevant hypotheses, justify applicability, and separate the imported statement from the submitted argument.
A literature survey is not required.

## 3. Evaluation

The comparison baseline is the best-known applicable result fixed before release. Maximum score: 100. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content also gives a total of 0. No reproduction target is designated for this problem. An eligible submission earns 10 base points. Each of the nine items earns 0 for an uncompensated loss, 10/3 for parity, 20/3 for a strict net improvement, or 10 for a proved optimum.

A1–A3 compare objectives/initialization, oracle/compression and network/information. B1–B3 compare query accuracy, actual communication rounds, and initialization/finite-budget range in one executable configuration. C1–C3 compare payload per round, extra computation and storage separately. Full credit requires the boundary, attained bound limit, or minimum of that item. A residual logarithmic gap does not establish an exact order limit for B. A proved optimal tradeoff also earns full credit within a jointly measured cost item. Exact cost savings are assessed in the declared units.
