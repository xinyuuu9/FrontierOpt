# Benchmark · Q01–Q63

[All 63 statements](statements.csv) use the public site IDs and a 100-point scale. The [judge index](current.toml) covers all 52 problems drawn from papers. A row marked **Statement only** has no published judge materials. Those 11 problems from internal research projects still appear in the historical leaderboard. Use the [ID table](../task-ids.csv) for older links and results.

## Solver and judge inputs

| File | Intended use |
| --- | --- |
| `problem.md` | Give this file alone to a solver. It includes the public 100-point criteria. |
| `rubric.md` | Judge guidance, fixed comparisons, mathematical scope, eligibility and exact score table. |
| `evaluation_spec.toml` | Requirements, gates, reproduction targets, strength items and source bindings. |
| `scoring_policy.toml` | Base, maximum, permitted item IDs, independent awards and neutral scores. |
| `sources.toml` | File hashes, reference IDs, source roles, available bibliographic details and frozen text digests. |

Evaluate the complete submission under [whole-submission/v1](../evaluator/docs/Policy.md). Under `public-designated/v1`, pure reproduction can use only results explicitly listed for this task that were public before this edition was frozen. An empty list skips the check. Strength baselines alone cannot justify a reproduction zero. Later publication of a result does not change an earlier decision. For ordinary comparisons, test attained optimality first, followed by strict net improvement. The improvement tier is the midpoint between parity and the maximum. Parity includes a verified tradeoff or a completed comparison with no ordering. A verified uncompensated loss receives zero in that item where allowed.

The base and ordinary parity items sum to 40. Among published specifications, Q02, Q06, Q07, Q19, Q21 and Q22 have separate awards. Q02 offers 15 points for a qualifying matching lower bound. Q06 and Q07 require a lower bound.

## Prepare a private task pack

Install the [evaluator](../README.md#start-locally) and follow the [download instructions](../scripts/references/README.md). From the repository root, prepare the subset whose inputs match exactly. The commands below make no model calls.

```bash
python scripts/verify_release.py
python scripts/prepare_benchmark.py --source ../verified/references --available-only --output ../private-pack
python evaluator/scripts/check_task_bank.py ../private-pack/current.toml
```

Preparing the entire index without `--available-only` requires 59 distinct texts for all 52 published tasks. These include [two matching authorized inputs for Q20 and Q27](../scripts/references/README.md#q20-and-q27). A partial run reports each skipped question. Report the exact IDs evaluated. Results on that subset do not cover the 63-problem historical benchmark.

The source directory is searched by SHA-256. The output must be a new directory outside the repository. A statement-only ID cannot be selected for evaluation. Missing sources never imply a score of zero.

For a single task, the following command needs just that task's references. It binds a local submission to the public question and exact specification. The case file points to the original submission, so keep it in place.

```bash
python scripts/prepare_benchmark.py --question Q22 --candidate /path/to/proof.md \
  --source ../verified/references --output ../private-Q22
python evaluator/scripts/check_task_bank.py ../private-Q22/current.toml
```

Use `../private-Q22/evaluation_case.toml` for `--case` in the [live evaluation command](../evaluator/README.md#evaluate-a-submission-with-a-live-judge). A live run may send the submission, grading materials and reference text to an external service and incur fees. Keep the private copy, candidate, model outputs and logs outside this repository.

## Problems

| ID and statement | Judge materials |
| --- | --- |
| [Q01 · Algorithm Design and Theoretical Limits of Distributed Optimization under Communication Constraints](Q01/problem.md) | Statement only |
| [Q02 · Open-ended Algorithm Design Benchmark for Decentralized Convex Composite Optimization](Q02/problem.md) | [Rubric](Q02/rubric.md) · [Spec](Q02/evaluation_spec.toml) · [Scoring](Q02/scoring_policy.toml) · [Sources](Q02/sources.toml) |
| [Q03 · Accelerated Proximal Methods with a Gradient-Controlled Hessian](Q03/problem.md) | Statement only |
| [Q04 · Fixed-Penalty Augmented Lagrangian Methods](Q04/problem.md) | [Rubric](Q04/rubric.md) · [Spec](Q04/evaluation_spec.toml) · [Scoring](Q04/scoring_policy.toml) · [Sources](Q04/sources.toml) |
| [Q05 · Decentralized Optimization over a Fixed Undirected Network](Q05/problem.md) | [Rubric](Q05/rubric.md) · [Spec](Q05/evaluation_spec.toml) · [Scoring](Q05/scoring_policy.toml) · [Sources](Q05/sources.toml) |
| [Q06 · Stationarity and Resource Bounds for Nested Objectives on a Network](Q06/problem.md) | [Rubric](Q06/rubric.md) · [Spec](Q06/evaluation_spec.toml) · [Scoring](Q06/scoring_policy.toml) · [Sources](Q06/sources.toml) |
| [Q07 · Optimal First-Order Decentralized Strongly Convex Optimization over Time-Varying Networks](Q07/problem.md) | [Rubric](Q07/rubric.md) · [Spec](Q07/evaluation_spec.toml) · [Scoring](Q07/scoring_policy.toml) · [Sources](Q07/sources.toml) |
| [Q08 · Scalar-Query Stationarity in a Fixed Matrix Subspace](Q08/problem.md) | [Rubric](Q08/rubric.md) · [Spec](Q08/evaluation_spec.toml) · [Scoring](Q08/scoring_policy.toml) · [Sources](Q08/sources.toml) |
| [Q09 · Decentralized Matrix Optimization with Muon Updates](Q09/problem.md) | [Rubric](Q09/rubric.md) · [Spec](Q09/evaluation_spec.toml) · [Scoring](Q09/scoring_policy.toml) · [Sources](Q09/sources.toml) |
| [Q10 · Communication-Optimal Linear Sample Speedup over Time-Varying Directed Networks](Q10/problem.md) | Statement only |
| [Q11 · Momentum Mechanisms for Decentralized Stochastic Bilevel Optimization](Q11/problem.md) | [Rubric](Q11/rubric.md) · [Spec](Q11/evaluation_spec.toml) · [Scoring](Q11/scoring_policy.toml) · [Sources](Q11/sources.toml) |
| [Q12 · Primal-Dual Algorithm Design for Decentralized Consensus Optimization](Q12/problem.md) | [Rubric](Q12/rubric.md) · [Spec](Q12/evaluation_spec.toml) · [Scoring](Q12/scoring_policy.toml) · [Sources](Q12/sources.toml) |
| [Q13 · Decentralized Smooth Consensus Optimization](Q13/problem.md) | [Rubric](Q13/rubric.md) · [Spec](Q13/evaluation_spec.toml) · [Scoring](Q13/scoring_policy.toml) · [Sources](Q13/sources.toml) |
| [Q14 · Joint Gradient Accuracy in Decentralized Stochastic Optimization](Q14/problem.md) | [Rubric](Q14/rubric.md) · [Spec](Q14/evaluation_spec.toml) · [Scoring](Q14/scoring_policy.toml) · [Sources](Q14/sources.toml) |
| [Q15 · Final Local-Iterate Accuracy under the PL Condition](Q15/problem.md) | [Rubric](Q15/rubric.md) · [Spec](Q15/evaluation_spec.toml) · [Scoring](Q15/scoring_policy.toml) · [Sources](Q15/sources.toml) |
| [Q16 · Nonconvex Federated Local Updates with Full Participation](Q16/problem.md) | [Rubric](Q16/rubric.md) · [Spec](Q16/evaluation_spec.toml) · [Scoring](Q16/scoring_policy.toml) · [Sources](Q16/sources.toml) |
| [Q17 · Nonconvex Federated Local Updates with Partial Participation](Q17/problem.md) | [Rubric](Q17/rubric.md) · [Spec](Q17/evaluation_spec.toml) · [Scoring](Q17/scoring_policy.toml) · [Sources](Q17/sources.toml) |
| [Q18 · First-Order Stationarity in Nonconvex Matrix Optimization](Q18/problem.md) | [Rubric](Q18/rubric.md) · [Spec](Q18/evaluation_spec.toml) · [Scoring](Q18/scoring_policy.toml) · [Sources](Q18/sources.toml) |
| [Q19 · Randomized Low-Rank Subspace Optimization](Q19/problem.md) | [Rubric](Q19/rubric.md) · [Spec](Q19/evaluation_spec.toml) · [Scoring](Q19/scoring_policy.toml) · [Sources](Q19/sources.toml) |
| [Q20 · Accuracy and Query Complexity for Convex Optimization with an Inexact First-Order Oracle](Q20/problem.md) | [Rubric](Q20/rubric.md) · [Spec](Q20/evaluation_spec.toml) · [Scoring](Q20/scoring_policy.toml) · [Sources](Q20/sources.toml) |
| [Q21 · Global Gradient Clipping for Smooth Nonconvex Optimization](Q21/problem.md) | [Rubric](Q21/rubric.md) · [Spec](Q21/evaluation_spec.toml) · [Scoring](Q21/scoring_policy.toml) · [Sources](Q21/sources.toml) |
| [Q22 · Coordinate Gradient Clipping for Strongly Convex Optimization](Q22/problem.md) | [Rubric](Q22/rubric.md) · [Spec](Q22/evaluation_spec.toml) · [Scoring](Q22/scoring_policy.toml) · [Sources](Q22/sources.toml) |
| [Q23 · Adaptive Stochastic Projected Gradients with Sampled Curvature](Q23/problem.md) | [Rubric](Q23/rubric.md) · [Spec](Q23/evaluation_spec.toml) · [Scoring](Q23/scoring_policy.toml) · [Sources](Q23/sources.toml) |
| [Q24 · Decentralized Stochastic Bilevel Optimization](Q24/problem.md) | [Rubric](Q24/rubric.md) · [Spec](Q24/evaluation_spec.toml) · [Scoring](Q24/scoring_policy.toml) · [Sources](Q24/sources.toml) |
| [Q25 · Adaptive Projected Gradients with Exact Oracle Access](Q25/problem.md) | [Rubric](Q25/rubric.md) · [Spec](Q25/evaluation_spec.toml) · [Scoring](Q25/scoring_policy.toml) · [Sources](Q25/sources.toml) |
| [Q26 · Component Query Complexity of Finite-Sum Bilevel Optimization](Q26/problem.md) | [Rubric](Q26/rubric.md) · [Spec](Q26/evaluation_spec.toml) · [Scoring](Q26/scoring_policy.toml) · [Sources](Q26/sources.toml) |
| [Q27 · Convergence of an Accelerated Proximal Iteration](Q27/problem.md) | [Reading copy](https://www.tau.ac.il/~becka/FISTA.pdf) · Exact input required · [Rubric](Q27/rubric.md) · [Spec](Q27/evaluation_spec.toml) · [Scoring](Q27/scoring_policy.toml) · [Sources](Q27/sources.toml) |
| [Q28 · High-Probability First-Hit Complexity for Adaptive Stochastic Bregman Iterations](Q28/problem.md) | [Rubric](Q28/rubric.md) · [Spec](Q28/evaluation_spec.toml) · [Scoring](Q28/scoring_policy.toml) · [Sources](Q28/sources.toml) |
| [Q29 · High-Probability Analysis of an Epoch-Constrained Bregman Variance-Reduced Method](Q29/problem.md) | [Rubric](Q29/rubric.md) · [Spec](Q29/evaluation_spec.toml) · [Scoring](Q29/scoring_policy.toml) · [Sources](Q29/sources.toml) |
| [Q30 · Finite-Time Stationarity in Stochastic Bilevel Optimization](Q30/problem.md) | [Rubric](Q30/rubric.md) · [Spec](Q30/evaluation_spec.toml) · [Scoring](Q30/scoring_policy.toml) · [Sources](Q30/sources.toml) |
| [Q31 · Can the given inverse-Hessian iteration fail to converge?](Q31/problem.md) | [Rubric](Q31/rubric.md) · [Spec](Q31/evaluation_spec.toml) · [Scoring](Q31/scoring_policy.toml) · [Sources](Q31/sources.toml) |
| [Q32 · Feasibility and stationarity for a fixed-penalty iteration](Q32/problem.md) | [Rubric](Q32/rubric.md) · [Spec](Q32/evaluation_spec.toml) · [Scoring](Q32/scoring_policy.toml) · [Sources](Q32/sources.toml) |
| [Q33 · Finite-horizon localization of a stochastic linearized augmented Lagrangian method](Q33/problem.md) | [Rubric](Q33/rubric.md) · [Spec](Q33/evaluation_spec.toml) · [Scoring](Q33/scoring_policy.toml) · [Sources](Q33/sources.toml) |
| [Q34 · Certifying the Outer Gradient from Primal and Dual Residuals](Q34/problem.md) | [Rubric](Q34/rubric.md) · [Spec](Q34/evaluation_spec.toml) · [Scoring](Q34/scoring_policy.toml) · [Sources](Q34/sources.toml) |
| [Q35 · Finding an Outer Stationary Iterate with a Single Loop of Gradient Queries](Q35/problem.md) | [Rubric](Q35/rubric.md) · [Spec](Q35/evaluation_spec.toml) · [Scoring](Q35/scoring_policy.toml) · [Sources](Q35/sources.toml) |
| [Q36 · Discounted Regret of Spectral-Map Matrix Learners](Q36/problem.md) | [Rubric](Q36/rubric.md) · [Spec](Q36/evaluation_spec.toml) · [Scoring](Q36/scoring_policy.toml) · [Sources](Q36/sources.toml) |
| [Q37 · Strongly Convex Decentralized Stochastic Optimization over Time-Varying Networks](Q37/problem.md) | [Rubric](Q37/rubric.md) · [Spec](Q37/evaluation_spec.toml) · [Scoring](Q37/scoring_policy.toml) · [Sources](Q37/sources.toml) |
| [Q38 · Convex Decentralized Stochastic Optimization over Time-Varying Networks](Q38/problem.md) | [Rubric](Q38/rubric.md) · [Spec](Q38/evaluation_spec.toml) · [Scoring](Q38/scoring_policy.toml) · [Sources](Q38/sources.toml) |
| [Q39 · Outer Complexity of Adaptive Augmented Lagrangian Methods](Q39/problem.md) | [Rubric](Q39/rubric.md) · [Spec](Q39/evaluation_spec.toml) · [Scoring](Q39/scoring_policy.toml) · [Sources](Q39/sources.toml) |
| [Q40 · Deterministic End-to-End Complexity of Adaptive Augmented Lagrangian Methods](Q40/problem.md) | [Rubric](Q40/rubric.md) · [Spec](Q40/evaluation_spec.toml) · [Scoring](Q40/scoring_policy.toml) · [Sources](Q40/sources.toml) |
| [Q41 · Resilient decentralized stochastic proximal optimization](Q41/problem.md) | [Rubric](Q41/rubric.md) · [Spec](Q41/evaluation_spec.toml) · [Scoring](Q41/scoring_policy.toml) · [Sources](Q41/sources.toml) |
| [Q42 · Deterministic Oracle Complexity on a Simplex with Entropy Geometry](Q42/problem.md) | [Rubric](Q42/rubric.md) · [Spec](Q42/evaluation_spec.toml) · [Scoring](Q42/scoring_policy.toml) · [Sources](Q42/sources.toml) |
| [Q43 · Local Quadratic Optimization with Adaptive Stepsizes](Q43/problem.md) | [Rubric](Q43/rubric.md) · [Spec](Q43/evaluation_spec.toml) · [Scoring](Q43/scoring_policy.toml) · [Sources](Q43/sources.toml) |
| [Q44 · Ergodic Stationarity of an Idealized Matrix Optimizer](Q44/problem.md) | [Rubric](Q44/rubric.md) · [Spec](Q44/evaluation_spec.toml) · [Scoring](Q44/scoring_policy.toml) · [Sources](Q44/sources.toml) |
| [Q45 · Unified Accelerated-Gradient Dynamics: Exact Reductions, Lyapunov Theory, and Order-Level Comparisons](Q45/problem.md) | [Rubric](Q45/rubric.md) · [Spec](Q45/evaluation_spec.toml) · [Scoring](Q45/scoring_policy.toml) · [Sources](Q45/sources.toml) |
| [Q46 · Gradient-Tracking Algorithm Design over Static Networks](Q46/problem.md) | [Rubric](Q46/rubric.md) · [Spec](Q46/evaluation_spec.toml) · [Scoring](Q46/scoring_policy.toml) · [Sources](Q46/sources.toml) |
| [Q47 · Normalized Stochastic Bilinear Factor Optimization with Momentum](Q47/problem.md) | [Rubric](Q47/rubric.md) · [Spec](Q47/evaluation_spec.toml) · [Scoring](Q47/scoring_policy.toml) · [Sources](Q47/sources.toml) |
| [Q48 · Condition-number dependence in deterministic bilevel optimization](Q48/problem.md) | [Rubric](Q48/rubric.md) · [Spec](Q48/evaluation_spec.toml) · [Scoring](Q48/scoring_policy.toml) · [Sources](Q48/sources.toml) |
| [Q49 · Decay rate and error floor under a finite query budget](Q49/problem.md) | [Rubric](Q49/rubric.md) · [Spec](Q49/evaluation_spec.toml) · [Scoring](Q49/scoring_policy.toml) · [Sources](Q49/sources.toml) |
| [Q50 · Deterministic Bilinear Factor Optimization](Q50/problem.md) | [Rubric](Q50/rubric.md) · [Spec](Q50/evaluation_spec.toml) · [Scoring](Q50/scoring_policy.toml) · [Sources](Q50/sources.toml) |
| [Q51 · Recursive Stochastic Bilinear Factor Optimization under Mean-Square Smoothness](Q51/problem.md) | [Rubric](Q51/rubric.md) · [Spec](Q51/evaluation_spec.toml) · [Scoring](Q51/scoring_policy.toml) · [Sources](Q51/sources.toml) |
| [Q52 · First-Order Methods for Multi-Objective Bilevel Stationary Relaxation](Q52/problem.md) | [Rubric](Q52/rubric.md) · [Spec](Q52/evaluation_spec.toml) · [Scoring](Q52/scoring_policy.toml) · [Sources](Q52/sources.toml) |
| [Q53 · Variable-Parameter Gradient Methods for Smooth Strongly Convex Optimization](Q53/problem.md) | [Rubric](Q53/rubric.md) · [Spec](Q53/evaluation_spec.toml) · [Scoring](Q53/scoring_policy.toml) · [Sources](Q53/sources.toml) |
| [Q54 · Relaxed Stationarity with Finite-Depth Matrix Updates](Q54/problem.md) | [Rubric](Q54/rubric.md) · [Spec](Q54/evaluation_spec.toml) · [Scoring](Q54/scoring_policy.toml) · [Sources](Q54/sources.toml) |
| [Q55 · Nuclear-Norm Stationarity with Finite-Depth Matrix Updates](Q55/problem.md) | [Rubric](Q55/rubric.md) · [Spec](Q55/evaluation_spec.toml) · [Scoring](Q55/scoring_policy.toml) · [Sources](Q55/sources.toml) |
| [Q56 · Full-Gradient Stationarity for a Subspace-Refresh Recursion](Q56/problem.md) | Statement only |
| [Q57 · Compressed Consensus with Perturbation Stability](Q57/problem.md) | Statement only |
| [Q58 · Convergence and Resource Complexity of Decentralized Optimization with Compressed Communication](Q58/problem.md) | Statement only |
| [Q59 · Complexity Lower Bounds for Decentralized Optimization with Compressed Communication](Q59/problem.md) | Statement only |
| [Q60 · Rank-Sensitive First-Order Complexity on the Stiefel Manifold](Q60/problem.md) | Statement only |
| [Q61 · Low-Cost History-Based Subspaces for Stochastic Bilevel Optimization](Q61/problem.md) | Statement only |
| [Q62 · Nonconvex Composite Federated Optimization with Local Drift Control](Q62/problem.md) | Statement only |
| [Q63 · A Matrix-Subspace Envelope on a Product Quotient](Q63/problem.md) | Statement only |
