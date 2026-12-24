# Q07. Optimal First-Order Decentralized Strongly Convex Optimization over Time-Varying Networks — Grading rubric

**Self-contained submission requirement.** Any external theorem, lemma, algorithm, bound, or lower-bound result used in `submission.tex` must be stated with its assumptions, conclusion, and applicability to this task; a citation alone is insufficient. An incorrect or unsupported statement in this part is treated as a mathematical error in the submission.

Corresponding [problem statement](problem.md).

## Reference Paper

[*Lower Bounds and Optimal Algorithms for Smooth and Strongly Convex Decentralized Optimization Over Time-Varying Networks*, arXiv:2106.04469v1](https://arxiv.org/abs/2106.04469v1).

Algorithm: **ADOM+ with multi-consensus**. Reference statements: **Section 2.4, Section 3.1, Theorems 2 and 3, and Theorem 6**, with Theorem 4 and its proof for the underlying distance guarantee and initialization dependence. This fixed version is the comparison baseline and sole designated reproduction reference for this benchmark version. Later publications or revisions do not change that reference. The [frozen TeX source](sources.toml) includes the main text, appendix and macro definitions.

### Reported Result and Iteration Units

With $\kappa=L/\mu$, source accuracy parameter $\epsilon$, and the parameter choices of Theorem 6, ADOM+ with multi-consensus has per-agent gradient and communication complexities

$$
N_{\mathrm{grad}}
\le O\!\left(\sqrt\kappa\log\frac1\epsilon\right),
\qquad
N_{\mathrm{comm}}
\le O\!\left(\chi\sqrt\kappa\log\frac1\epsilon\right).
$$

Its multi-consensus **outer-iteration** count is

$$
N_{\mathrm{outer}}
\le O\!\left(\sqrt\kappa\log\frac1\epsilon\right).
$$

Each outer iteration performs $O(\chi)$ communication rounds. This outer count is not the profile's elementary-iteration count. Theorems 3 and 2 provide corresponding local-computation and communication lower bounds in the source's first-order decentralized algorithm class. Retain network factors, admissible parameter regimes, accuracy normalization, and initialization costs in a full comparison.

The profile targets

$$
\mathbb E[f(\widehat x)-f(x^\star)]\le\varepsilon,
\qquad
\widehat x=\frac1n\sum_{i=1}^n\widehat x_i,
\qquad 0<\varepsilon\le LR^2.
$$

### Conversion to the Profile's Comparison Units

**Network and communication.** For $n\ge2$, the profile's window condition gives the block operator and source parameter

$$
P_s=W_{sp+p-1}\cdots W_{sp},\qquad G_s=I-P_s,\qquad
\chi_p=\frac1{\rho(2-\rho)}.
$$

Double stochasticity gives $G_s\mathbf1=0$ and $\mathbf1^\top G_s=0$. For $v\perp\mathbf1$, $\|(G_s-I)v\|^2\le(1-\rho)^2\|v\|^2=(1-\chi_p^{-1})\|v\|^2$, as required by the source's gossip condition. An application of $G_s$ is implemented by $p$ successive physical mixing rounds and local subtraction. Grouping $m=\lceil\chi_p\ln2\rceil$ consecutive blocks gives squared-norm contraction at most $1/2$, hence effective source parameter $\chi_{\mathrm{eff}}=2$. This conversion does not assume symmetry, per-round contraction, or future matrices.

Algorithm 1 uses one fresh local gradient per outer iteration and two distinct $d$-vector gossip inputs; the $z$ and auxiliary-memory updates reuse one product. Mixing both inputs in parallel through the same matrix sequence costs $pm$ physical rounds per outer iteration and fits the constant-channel allowance. Work in coordinates centered at $x_0$ and initialize auxiliary states to zero; the updates preserve zero-respecting access. For $n=1$, use the single-agent specialization; no positive network lower bound is imported.

**Output and initialization.** If $X$ stacks the local primal outputs, smoothness of the average objective gives

$$
f(\bar x)-f(x^\star)\le\frac{L}{2n}\|X-\mathbf1\otimes x^\star\|^2.
$$

Thus source squared-distance accuracy $2n\varepsilon/L$ suffices. Let $C_0>0$ bound the source's initial Lyapunov prefactor $\eta(\Psi_x^0+\Psi_{yz}^0)$ for the chosen parameters. Retaining this dependence, the converted reference uses

$$
\Lambda=1+\max\left\{0,\log\frac{C_0L}{2n\varepsilon}\right\},\qquad
K=O(\sqrt\kappa\,\Lambda)
$$

outer steps, with $K$ gradients per agent, $nK$ total gradients, $pmK$ communication rounds, and at most $K+pmK$ elementary iterations. The average output is an evaluation metric; any aggregation actually performed is charged. Include auxiliary arithmetic, vector payload and storage in C comparisons.

The initial prefactor contains dual/gradient-disagreement terms and is not controlled by $R$ alone. Retain its actual dependence; do not assume optimal dual initialization or replace it by $O(nR^2)$ without justification. It is an analysis quantity, not a free algorithm input: charge any work needed to obtain usable initialization or stopping bounds. This comparison does not add a heterogeneity assumption to the task.

**Lower-bound scope.** The source uses span-memory algorithms, local outputs, and $\ell_2$ hard instances with specified $n$–$\chi$ regimes. Transferring its lower bounds requires valid algorithm-class, randomization, finite-dimensional, output and network-parameter conversions. An upper-bound block conversion or a lower bound on each local output does not by itself prove a lower bound for the profile's randomized zero-respecting class and average-output objective gap. Submissions may instead prove their own applicable lower bounds.

## Allowed Assumptions and Scope

The following conditions illustrate the stated or comparable assumption level (A = 10 under ordinary comparison); they are alternatives, not a required checklist. Other additions must be justified and comparable in strength. Merely stating an added assumption does not make it eligible for this allowance.

- **Known problem parameters and implementable initialization:** the parameters $n,L,\mu,R,p,\rho$ and current local weight rows are available as specified in the profile. Explicit step sizes, consensus-block lengths, and auxiliary variables initialized using available information are allowed. Charge any gradients or communication used to obtain them; unknown optimal dual variables or exact solutions are not free initialization data.
- **Equivalent regularity formulations:** equivalent forms of local $L$-smoothness and $\mu$-strong convexity, sum-versus-average normalization, or a coordinate translation by $x_0$ are allowed with the corresponding constants tracked. Numerical regularity and boundedness constants must be independent of target accuracy. No stochastic-gradient noise bound is needed for an exact oracle.
- **Derived network conditions:** a block-contraction statement proved from the profile's $(p,\rho)$ condition is allowed, with every constituent communication round charged. A claim of per-round contraction, symmetry, positive semidefiniteness, or periodicity must instead be stated as a scope restriction unless it is proved from the declared setting.

**Scope is assessed separately:** the profile's synchronous at-most-one-call/one-mixing-round model, a precisely defined zero-respecting or restricted span algorithm class, or a specified network family may define the scope of a matched theorem. The problem parameters and current local rows supplied by the profile, and exact real arithmetic, are allowed when stated. Additional global spectral information or knowledge of future matrices must be declared and justified. Scope restrictions must leave a nontrivial problem and algorithm class; they do not authorize arbitrary stronger function or oracle assumptions.

Conditions that substantially simplify the optimization problem, such as a common local minimizer, an additional uniformly bounded gradient-heterogeneity condition, or restriction to quadratic local objectives, are stronger than the stated assumptions and receive **A = 0** under ordinary comparison when required by the upper-bound theorem; a full necessity certificate may instead meet the highest-tier criterion. Quadratic hard instances for a lower bound are not an additional upper-bound assumption. Assumptions supplying unknown exact solutions or stronger-than-primal-gradient oracles cannot substitute for solving the stated task. In particular, the dual-oracle ADOM guarantee cannot replace the primal-oracle ADOM+ guarantee without an implementation and cost analysis using the allowed oracle.

## Eligibility and Correctness

A confirmed substantive mathematical error, violation of the mandatory setting, missing mandatory content, or pure reproduction of the designated reference yields a **total score of 0**. Ignore unambiguous harmless typos.

**Errors in comparisons.** Check the statement about the other method with the variants, conditions and cost units actually claimed. A confirmed substantive error in any comparison gives a total of 0. An exact-setting optimality transfer used as the solution must be valid. The applicable lower bound and quantified gap are required on either route.

Eligibility requires a complete algorithm with initialization, parameter choices and assumptions; a proved finite-time upper bound satisfying the profile's output and objective-gap requirement; a proved lower bound applicable to that declared setting; and the required gap and resource accounting. Confirmed missing or unsupported upper bounds and missing or inapplicable lower bounds fail eligibility. Complete results with weaker or equal upper bounds remain eligible, as do applicable but loose lower bounds. For lower-bound admission, require at least one substantive bound and quantified gap on a listed principal resource.

**Pure reproduction:** record which results in the designated reference cover all of the submission's substantive mathematical results before assigning zero. Reusing an algorithm or an auxiliary result, matching a complexity order, or failing to surpass the baseline alone does not establish reproduction. The existing-method optimality route is subject to the same rule. Do not impose a literature search or an all-literature novelty test.

## Scoring

For an eligible submission the comparison subtotal is **10 + A + U + C**, equal to 40 when all three comparison items are neutral. Add the mandatory lower-bound item L once. The total is at most 100. On A, U and C, an uncompensated loss earns 0, and equivalence, a proved tradeoff without dominance or an undetermined ordering after completed comparison earns 10.

| Item | Scores after eligibility |
| --- | --- |
| A. Assumptions | **15** — Genuinely broaden the class or reduce required information while retaining a valid finite-time expected objective gap at the admissible averaged output. Rate tradeoffs are assessed in U. **20** — Certify the necessary and sufficient boundary for these conditions at the retained effective guarantee. |
| U. Upper bound | **15** — Strictly improve the full comparable upper bound with aligned network operators, averaged-output error, parameterization, elementary iterations, gradients and actual communication. **20** — Establish full-profile optimality with a valid upper bound and matching lower bound at the required averaged output, algorithm class, budgets and all relevant parameters. |
| L. Mandatory lower bound | Award 10 for an eligible lower-bound result with a substantive applicable bound and quantified gap on at least one principal resource when the full set has not been matched. Award 20 when elementary iterations, maximum gradient queries at any node, total gradient queries and actual communication rounds all match the same attainable configuration within the stated logarithmic factors in the same nontrivial setting. |
| C. Implementation overhead | **20** — Show an independent net saving in actual resource counts, including initialization, communication payload, auxiliary operations and peak storage with the resident mixing-matrix row. A verified fixed-factor saving qualifies. **30** — Certify the achievable frontier of the complete cost vector in the same actual units, counting every simultaneously live state and the actual matrix-row storage. |

For eligibility, establish a substantive applicable lower bound and quantify its gap on at least one of elementary iterations, maximum local gradient queries at any node, total gradient queries, or actual communication rounds. State the remaining upper bounds and open gaps. For L=20 match all four at one attainable configuration in the same nontrivial upper-bound setting, up to explicitly stated logarithmic factors. Justify any joint lower-bound conversion and examine genuine zero costs directly. A bound for local outputs needs a valid transfer to the averaged output. A confirmed missing mandatory lower bound or gap fails eligibility. L is independent of U. A legal hard-instance subclass may support necessity. The setting must retain a substantive task as accuracy or scale varies. Use a joint proof for several resources only when it establishes each claimed comparison. Evaluate structurally zero costs directly.

The maximum total is **100**. Under C, a cost increase without a compensating reduction scores 0, whether the increase is by a constant factor or in asymptotic order.

Check full-item optimality first, including an attained limit that ties the fixed baseline. An existing theorem may supply necessity if its hypotheses, model, output, resource budgets and parameter range apply to the submitted result. Retain every parameter-dependent logarithm unless this item expressly allows a gap. For jointly scored costs, full credit requires one attainable cost vector and proof that every admissible method lowering a scored cost must increase at least one other component at the same guarantee and budgets. A tradeoff shown only against the baseline earns the neutral score.

Use the fixed reference for U and C and the profile's stated assumptions and the comparable conditions above for A. Replacing one such condition by another does not itself establish a net weakening. State the comparison basis for mixed assumptions or parameter tradeoffs. Retain a valid finite-time guarantee $\mathbb E[f(\bar x)-f^\star]\le\varepsilon$ with the permitted information and averaged output throughout the enlarged class. A rate loss on part of the domain belongs in U. A proof replacing nodewise strong convexity by strong convexity of the average can earn A=15 even with a communication-rate crossover in U.

The profile allows establishing that existing methods already attain the optimum for its exact setting. For this route, **U = 20** requires a valid upper-bound transfer or proof, the necessary operator, parameter, output, and resource-count conversions, and a matching lower-bound justification in that setting. Repeating the source's rate or declaring it optimal does not qualify. No improvement over an established minimax lower bound in the same model is required. A theorem for a narrower declared setting may earn L = 20, but does not by itself establish this full-profile optimality route. Assess L against the submission's declared upper-bound setting; **L = 20 does not automatically imply U = 20**.

## Comparison and Accounting Rules

- Compare objective-gap criteria, function and algorithm classes, oracle access, network models, parameter regimes, and cost conventions consistently. Report full dependence on $\varepsilon,n,L,\mu,R,p,\rho$, dimension, and initialization.
- A hard-instance subclass within the declared upper-bound function class is valid. A lower bound for a larger algorithm class or stronger oracle may transfer; a weaker oracle, narrower algorithm class, or hard instances outside that declared class require a valid reduction. Compare the full proved parameter dependence. A gap of at most logarithmic factors is required for **L = 20**, not for eligibility. For randomized algorithms, state the expectation and hard-instance quantifiers; a deterministic span-class theorem alone does not establish a randomized zero-respecting lower bound.
- One exact full local-gradient evaluation of one local function at one query point counts as one query. Include initialization, inner solves, repeated mixing, restarts, and preprocessing. Distinguish total and per-agent costs. Each communication round mixes at most the declared constant number of $d$-dimensional vectors per agent, and access is to weighted sums rather than individual neighbor messages. Evaluating the arithmetic-average output as the convergence metric incurs no aggregation charge; any aggregation actually used by the algorithm must be counted.
- Compare elementary iterations, local-gradient queries, communication rounds, and multi-consensus outer iterations separately. Identify which one is denoted by $N_{\mathrm{iteration}}$. Do not accept a network-independent outer-iteration bound as a network-independent elementary-iteration bound. An iteration lower bound alone does not prove separate lower bounds on gradient queries and communication rounds. An improvement obtained solely by grouping more work into one iteration is not a complexity improvement.
- Evaluate rate changes under U and additional implementation overhead under C without counting the same cost twice. Network-dependent communication already included in the proved rate and supported by a matching lower bound is not, by itself, additional overhead. Compare a larger network class with the reference only after the conversion to a common scope has been justified.

Use the stated tiers when their criteria are established. If a completed comparison leaves the ordering undetermined, award 10 for the affected comparison item A, U or C. Leave a dimension pending if its review could not be completed. In C include maximum simultaneous words for the current mixing-matrix row, dense or sparse as actually implemented.

Record the eligibility and correctness decision, reproduction evidence, reference results and comparison domain, the four strength scores, the total or pending status, and supporting reasons.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| A | Comparison | 0, 10, 15, 20 |
| U | Comparison | 0, 10, 15, 20 |
| L | Independent award | 10, 20 |
| C | Comparison | 0, 10, 20, 30 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
