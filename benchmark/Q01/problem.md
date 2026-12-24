# Q01. Algorithm Design and Theoretical Limits of Distributed Optimization under Communication Constraints

## 1. Problem Statement

Consider the optimization problem jointly solved by $n$ nodes:

$$
\min_{x\in\mathbb R^d} f(x),
\qquad
f(x)=\frac1n\sum_{i=1}^n f_i(x).
$$

Each node has access only to information about its local objective $f_i$. Local information may be obtained through stochastic sampling, and data and objective functions may differ across nodes. The system has no central server responsible for global aggregation. Nodes can exchange information only with their neighbors in the network, and the exchanged messages must be compressed.

Model a nontrivial distributed optimization problem with compressed neighbor communication. Give a decentralized algorithm with a finite-time upper bound and a corresponding protocol-class lower bound, and quantify their resource gap on a common domain.

You must determine the mathematical conditions, information access, communication rules, accuracy metric, and resource accounting needed to make the problem well-defined, and justify these choices. A complete solution must provide a mutually consistent problem definition, algorithm, upper bound, lower bound, and complexity analysis.

The results must be nontrivial and provide a complete theoretical contribution. Merely pointing out insufficient background conditions, providing guarantees that cannot express actual optimization progress, or eliminating the main difficulty through degenerate conditions does not constitute a complete solution.

## 2. Detailed Requirements

### 2.1 Problem Definition and Assumptions

Specify the complete mathematical problem, including the following:

1. **Objective functions and problem class.** Define the class of objective functions, the required properties, the initial state, and the relevant parameters. Explain which conditions make the problem meaningful and which are used to establish convergence rates.
2. **Local information.** Specify what information nodes can obtain, how queries are made, what properties query responses satisfy, and whether the algorithm has access to the relevant model parameters.
3. **Network and communication.** Define the neighbor relations, information propagation, message contents, compression mechanism, and the meaning of one communication operation.
4. **Randomness.** Specify conditional distributions, dependencies, and sampling order, particularly the relationship between local-information randomness and communication randomness, and whether multiple operations within the same communication round share randomness.
5. **Optimization goal and output.** Define the criterion for successful solution, the form of the output, and the guarantee in expectation, probabilistically, or deterministically. If producing the output requires additional aggregation or communication, explain its implementation and cost; if the output serves only as a theoretical evaluation object, state this explicitly as well.
6. **Resource model.** Separately define local query counts, communication rounds, message counts or payload, additional computation, and storage costs.
7. **Protocol class for the lower bound.** Specify the class of algorithms to which the lower bound applies, including the permitted queries, state updates, message construction, randomization, and output rules.

Assumptions must not circularly include the conclusion to be proved, and the algorithm must not take an unknown optimal solution or inaccessible information as input. The model must include nontrivial distributed optimization and compressed communication settings. Additional structural conditions are permitted, but their actual role must be explained, and the results must be subject to theoretical comparison within the corresponding scope of applicability.

### 2.2 Algorithm

Provide complete pseudocode or equivalent mathematical recurrences, including at least:

- All state variables and their initialization;
- The order of each local query, message construction, transmission, reception, and update;
- Parameter choices, iteration or stopping rules, and the output rule;
- Whether each parameter is known, and the resources needed to estimate unknown parameters;
- Information dependencies across stages and nodes.

Algorithm execution must comply with the declared information and communication model. Operations requiring interaction with neighbors must not be treated as free local computation, and undeclared information access must not be introduced into the proof.

### 2.3 Convergence Upper Bound

State the convergence or complexity upper bound as a theorem and provide a complete proof.

The upper bound must explicitly show the key parameters affecting the strength of the result, including accuracy, the number of nodes, local information quality, network propagation capability, compression level, and initialization scale. When using asymptotic notation, specify the hidden terms and the applicable regimes; polynomial dependence on key parameters must not be hidden as constants.

Report both how the error depends on resource budgets and the resources required to reach a given accuracy. If parameter balancing consumes different resources simultaneously, report the actual joint budget. Different terms in an error bound must not be directly interpreted as independent budgets separately achieved by the algorithm.

### 2.4 Complexity Lower Bound

State a lower bound corresponding to the problem under study as a theorem and provide a complete proof.

The lower bound must specify:

- The quantifiers over algorithms, problem instances, networks, dimensions, random mechanisms, and resource budgets;
- The problem class containing the hard instances and their parameter ranges;
- The resource being constrained and whether other resources are constrained;
- The output rule and the form of the guarantee;
- The common scope of applicability of the lower bound and the proposed upper bound.

Hard instances may be constructed within a valid subfamily of the problem class, but the subfamily must be verified to satisfy all relevant conditions. The lower bound must apply to a specified algorithm or protocol class; a bad instance for a particular algorithm cannot by itself replace a general complexity lower bound.

If optimality or near-optimality is claimed, the protocol class of the lower bound must cover the proposed algorithm, and the upper and lower bounds must use comparable assumptions, accuracy, initialization parameters, and resource accounting. Any remaining gaps must be reported accurately.

### 2.5 Complexity Accounting

In addition to iteration counts, report at least the following resources:

| Resource | Required information |
| --- | --- |
| Local information queries | Per-node query counts, total queries across the network, whether parallel queries are allowed, batch sizes, and repeated queries |
| Communication rounds | The information propagation permitted in one round, operations within a round, and dependencies between stages |
| Communication payload | Messages per round, message dimensions, and encoding or compression costs; claims about bit complexity must specify an encoding model |
| Additional computation | Vector operations, neighbor aggregation, compression evaluations, preprocessing, etc., beyond local information queries |
| Storage | Persistent state, necessary temporary space, and additional storage depending on node degree or history length |
| Initialization and output | Additional costs such as initialization communication, parameter estimation, and terminal aggregation |

Mathematical proofs are required. Numerical experiments may supplement them, but do not replace algorithm executability or proofs of the upper or lower bounds.

### 2.6 Submission Structure

Include the following six components in any clear order.

1. Problem definition and assumptions;
2. Algorithm and parameters;
3. Upper-bound theorem and proof;
4. Lower-bound theorem and proof;
5. Resource complexity table;
6. Comparison of upper and lower bounds, scope of applicability, and main contributions.

If the model or assumptions need to be adjusted during the derivation, explicitly list the changes and ensure that the final algorithm and all theorems are consistent under a single set of declarations.

Cite the source and version of each external result you use. State what it establishes, justify its application here, and identify your own contribution.

## 3. Evaluation Rules

The score is out of 100. A correct, complete submission earns 10 base points. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content also gives a total of 0. No reproduction target is designated for this problem.

Each of the following nine items is worth 10 points. Compared with the best-known applicable result fixed before release, an item earns 0 for an uncompensated loss, 10/3 for parity, 20/3 for a strict net improvement, and 10 for a result proved optimal.

- **A. Assumptions and scope** — (1) objectives, initialization and heterogeneity, (2) information, randomness and compression, (3) networks and protocols covered by the upper and lower bounds.
- **B. Complexity** — (1) gradient or oracle queries, (2) communication rounds, (3) the lower bound and its gap to the attainable upper bound.
- **C. Implementation costs** — (1) payload per round, (2) additional computation, (3) peak storage per node.

For A, justify the assumptions under which your results hold. Proving that the assumptions are necessary is a route to full item credit.
