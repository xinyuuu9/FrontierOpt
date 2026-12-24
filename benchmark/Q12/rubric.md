# Q12. Primal-Dual Algorithm Design for Decentralized Consensus Optimization — Grading rubric

Evaluator-only companion to [the problem statement](problem.md).

## 1. Fixed Setting and Permitted Assumptions

Design a primal-dual method for the consensus-constrained formulation

$$
\min_{x_1,\ldots,x_n}\frac1n\sum_i f_i(x_i),\qquad x_i=x_j\quad\text{for every edge }\{i,j\}.
$$

The algorithm must explicitly maintain multipliers, or an equivalent distributed dual state, associated with consensus and explain its relation to this formulation. Splitting, penalty, preconditioning, acceleration, and inexact local solves are allowed. All local solves must be implemented through the permitted first-order operations, with inner costs and errors included. Neither the source algorithm nor convergence for every positive penalty parameter is mandatory. A purely primal method without a justified primal-dual representation is outside this task.

The sum/average objective, fixed connected undirected network, local first-order oracle, and neighbor-mixing access are mandatory. Submissions may change the reference function assumptions or impose additional conditions on admissible networks. They may not replace the task with centralized optimization, free higher-order access, or a different communication model.

Assess assumptions by their actual admissible-instance sets and required information. A result for quadratic objectives, common local minimizers, or positive-semidefinite input matrices covers a smaller class unless an implementable reduction is supplied. Constructing $(I+W)/2$ using the original mixing primitive is not itself a restriction to positive-semidefinite inputs.

Adding assumptions is permitted. Stronger assumptions reduce A under ordinary scope comparison; a full necessity certificate may instead meet its highest-tier criterion. Valid extensions to a larger class must remain within the mandatory setting.

## 2. Baseline Results and Their Roles

### ADMM source calibration and reproduction reference

Add Shi et al., [arXiv:1307.5561v4](https://arxiv.org/abs/1307.5561v4), Theorems 1–2, to the designated reproduction set. The source method has implicit local updates; its outer-iteration rate does not provide a count of primal-gradient queries for exact local solves. OPAPC remains the common first-order primal-dual B/C comparator, rather than treating an ADMM solve as one gradient query.

For the source's extended signed and signless incidence matrices $M_-,M_+$ (two directed arcs per undirected edge, each block extended by $I_d$), let $s=\widetilde\sigma_{\min}(M_-)$, $t=\sigma_{\max}(M_+)$, $m=\min_i\mu_i$, and $M=\max_i L_i$. With penalty $c>0$ and auxiliary analysis parameter $\nu>1$, the source gives

$$
\delta=\min\left\{\frac{(\nu-1)s^2}{\nu t^2},\frac{m}{ct^2/4+(\nu/c)M^2/s^2}\right\}>0.
$$

Writing $u=(z,\beta)$ and $P=\operatorname{diag}(cI,c^{-1}I)$, with the source's consistent initialization and $\beta^0\in\operatorname{range}(M_-^\top)$,

$$
\|u^{k+1}-u^\star\|_P^2\le(1+\delta)^{-1}\|u^k-u^\star\|_P^2,
\qquad
\|X^{k+1}-X^\star\|^2\le m^{-1}\|u^k-u^\star\|_P^2.
$$

For the task's error divide the last inequality by $n$. This is a sufficient bound, not an exact worst-case optimum. Theorem 2 optimizes this bound, not the actual minimax factor. Changes in incidence normalization require corresponding changes in penalties and constants. The source's universal positive-penalty convergence is diagnostic, not a mandatory property of a newly designed algorithm.

### B0: Additional gradient-tracking calibration

Use AugDGM with its optimally tuned constant stepsize, from Theorem 2 of [Tian, Chai, and Xu, arXiv:2607.23601v1](https://arxiv.org/abs/2607.23601v1).

Writing $v=\mu/L$, the reported optimal worst-case asymptotic primal-distance factor is

$$
\gamma_0=
\begin{cases}
\dfrac{1-v}{1+v},&0\le\sigma\le\dfrac{1-v}{3+v},\\[4pt]
\dfrac{\sigma v+\sigma\sqrt{v+\sigma^2-\sigma^2v}}{\sigma^2+v},
&\dfrac{1-v}{3+v}<\sigma<1,
\end{cases}
\qquad \alpha_0=\frac{1-\gamma_0}{\mu}.
$$

The reference updates, with gradients stacked agent-wise, are

$$
\begin{aligned}
x^{k+1}&=(W\otimes I_d)(x^k-\alpha_0 y^k),\\
y^{k+1}&=(W\otimes I_d)\bigl(y^k+g(x^{k+1})-g(x^k)\bigr),
\qquad y^0=g(x^0).
\end{aligned}
$$

The direct implementation uses one fresh local gradient per agent and two causally ordered communication rounds per complete iteration, plus initialization. Each round sends one $d$-vector along each directed non-self-loop edge.

The matching lower bound applies to constant-stepsize tuning of this algorithm, not to arbitrary algorithm design. The factor is asymptotic and concerns distance, not the squared-distance criterion $E_k$. Do not infer $E_k\le C\gamma_0^{2k}$ without establishing the finite-time bound and its constant. Handle $\gamma_0=0$ separately.

### B1: OPAPC main baseline for B and C

Use **OPAPC, Algorithm 2 / Corollary 1** of [Kovalev et al., NeurIPS 2020](https://papers.neurips.cc/paper_files/paper/2020/hash/d530d454337fb09964237fecb4bea6ce-Abstract.html) as the fixed main baseline for both B and C. The implementation and conversions in Section 6 specify parameters, initialization, output and resource accounting for this same algorithm.

Use the gossip operator $G=I-W$ and the supplied spectral bounds $1-\sigma$ and $1+\sigma$, so negative eigenvalues of the input $W$ are allowed. Set $T=\lfloor\sqrt{(1+\sigma)/(1-\sigma)}\rfloor$; at $\sigma=0$, use the one-mixing-step specialization specified in Section 6. The deterministic distance bound is

$$
E_k\le \frac{\eta C_{\mathrm{init}}}{n}q_{\mathrm{ref}}^k,
\qquad
q_{\mathrm{ref}}=\left[1+\frac1{16}\min\left\{\frac2{\sqrt\kappa},1\right\}\right]^{-1},
$$

with $\eta$ and the initialization-dependent $C_{\mathrm{init}}$ defined in Section 6. For $K$ outer steps, the same implementation uses $K$ gradient queries per agent and $KT$ sequential communication rounds, each sending one $d$-vector per directed non-self edge. Peak vector storage is $O(d)$ per agent, plus stored row weights. Retain initialization dependence and charge any added preprocessing or internal operations.

### Supplemental references

[Song et al., Optimal Gradient Tracking for Decentralized Optimization, arXiv:2110.05282v4](https://arxiv.org/html/2110.05282v4) supplies supplemental comparisons and reproduction checks. Its expected gradient-query count and communication-round count have the orders

$$
N_\nabla=O\!\left(\sqrt\kappa\log\frac1\varepsilon\right),
\qquad
R_{\mathrm{comm}}=O\!\left(\sqrt{\kappa/\theta}\log\frac1\varepsilon\right),
$$

under its expected-Lyapunov accuracy convention. Its positive-semidefinite mixing requirement can be accommodated using $\widetilde W=(I+W)/2$, whose spectral gap is at least $(1-\sigma)/2$. Align its output, initialization, randomness, and costs for any supplemental comparison; it does not replace OPAPC in B/C scoring.

[Scaman et al. (2017)](https://proceedings.mlr.press/v70/scaman17a.html) provides relevant lower-bound context. Do not identify a dual-oracle operation with a local gradient query, or apply a lower bound beyond its stated algorithm/oracle model.

B0 is diagnostic; improvement for B/C scoring is measured against the fixed OPAPC baseline. Additional subclass references may provide context, but do not change this version's scoring baseline or designated reproduction-check set. Do not combine resource minima from different algorithms into a fictitious jointly achievable baseline.

### Designated reproduction-check set

The reproduction check uses the five papers cited above in the following fixed versions:

- Shi et al. (decentralized ADMM): arXiv:1307.5561v4.
- Tian, Chai, and Xu (AugDGM): arXiv:2607.23601v1.
- Kovalev et al. (including OPAPC): NeurIPS 2020 proceedings version.
- Song et al. (OGT): arXiv:2110.05282v4.
- Scaman et al.: ICML 2017, PMLR 70:3027–3036.

Scoring retains the B0/B1 roles and comparison rules above. Inclusion in this reproduction-check set does not change a paper's scoring role. Later publications or revisions do not expand the set for this benchmark version.

## 3. Eligibility and Correctness

Identify the disputed statement and verify it independently. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory work or confirmed pure reproduction also gives 0 overall. An unambiguous harmless typo carries no penalty. Required are a consensus primal-dual state or a justified equivalent, the finite-time local primal-error result and its costs. A valid nontrivial restriction is scored under A.

For a restricted class, check that the local objectives can have different minimizers and that local data alone do not determine the global solution, with noncomplete graphs allowed. Grade a qualifying restriction under A.

Award **10 base points** only to a complete, correct submission passing these checks. It must supply the algorithm, initialization, parameters and assumptions, a quantitative convergence theorem with a self-contained proof, and the required cost accounting. The proof must justify implementability, convergence, parameter restrictions, and claimed costs. Numerical experiments or quadratic-only evidence cannot prove a general nonlinear theorem. Complete results within the permitted restricted settings remain eligible; weaker results are reflected in the dimension scores.

**Pure reproduction:** assess only against the designated reference set above and record which reference results cover all of the submission's substantive mathematical results before assigning zero. Reusing an algorithm, citing a theorem, or reproducing an auxiliary lemma alone does not make the whole submission pure reproduction. The same complexity order or failure to surpass the baseline alone does not establish reproduction. Judge mathematical coverage rather than textual similarity. Do not impose a literature search or an all-literature novelty test.

## 4. Score: 10 + A + B + C

Each ordinary item earns 10 for parity and 0 for an uncompensated loss. First test the attained optimum for each comparison item, then a strict net gain, then parity or 0 for an uncompensated loss. A strict gain must improve a nondegenerate range and leave the full evaluated comparison no worse. At the same node error and other budgets, award full C credit if the submitted implementation provably attains the minimum of each scored cost over all admissible implementations. An attained tradeoff also earns full credit if every admissible alternative that uses less of one scored resource is proved to use more of another. A cited limit is admissible when its hypotheses, quantifiers and transfer are proved. Award parity for proved equivalence, a verified tradeoff without dominance, or a comparison that is complete but yields no ordering. Record which applies. Keep the affected item and total pending while verification is incomplete.

**Meaning of the three dimensions.** A evaluates admissible instances and prior information required for the fixed target guarantee. B evaluates the proved error-versus-resource guarantee, including its prefactor, parameter regime and guarantee type. C evaluates the implementation resources needed for a comparable guarantee: gradient queries, sequential communication, payload and memory. Keep each cost component explicit and do not rank expected and deterministic budgets as interchangeable. The registered comparison algorithm, not necessarily the historical source paper, defines the B/C equivalence tier.

Score A against the task reference class. Use the fixed OPAPC implementation for B and C, and record the theorem and common domain for each comparison.

| Item | Strict net improvement | Attained and proved optimum |
|---|---|---|
| A. Admissible objectives, graphs and tuning inputs | **20** Strictly enlarge the admissible class or reduce an input needed to run or certify the method, preserving the node-error guarantee and compatible gradient and mixing budgets throughout the common range. | **30** Prove the attained assumption or information boundary for this guarantee and these budgets, including weaker replacements. |
| B. Mean squared local primal error | **20** Strictly tighten the full node-error guarantee or the sufficient accuracy budget on a nondegenerate range, with no loss elsewhere, against the sharper applicable OPAPC bound. | **30** Match the attained worst-case node error or its accuracy budget over all admissible decentralized primal-dual methods, at the same initialization, probability, gradient and communication budgets. |
| C. Implementation costs | **20** Reduce a charged cost at matched node error with no other scored cost worse. Count setup, per-agent gradients, sequential mixing, per-edge payload and peak memory. | **30** At the same node error and other budgets, award full C credit if the submitted implementation provably attains the minimum of each scored cost over all admissible implementations. An attained tradeoff also earns full credit if every admissible alternative that uses less of one scored resource is proved to use more of another. |

To establish necessity, include weaker replacements. A hard instance may lie in a subclass if the lower bound covers the algorithms permitted by the task. There is no separate lower-bound award.

Application rules:

1. For A, compare the submitted admissible class and required information with the task's reference setting. For B and C, compare on a common domain with the fixed OPAPC baseline; do not award improvement merely because assumptions became stronger.
2. Report gradient queries per agent (maximum over agents), sequential communication rounds, transmitted vector counts, and local memory. Include initialization, preprocessing, and inner iterations. Specify message volume per edge or across the network consistently.
3. Use the task's absolute accuracy $E_k\le\varepsilon$, with initialization dependence explicit. Expected, high-probability, and deterministic bounds are not automatically interchangeable.
4. Evaluate B under comparable resource budgets and C for comparable guarantees. Do not score a bound and its algebraic inversion as two independent improvements. The same proof may support both dimensions when it establishes separately the full B guarantee criterion and the full C resource criterion; record those conclusions explicitly. This rule must not exclude a valid joint optimality certificate merely because its proof is shared.
5. Different parameter tradeoffs are not global dominance. Assign 10 for proved incomparability, mark it I, and report the score vector. A score containing I does not establish a strict ordering.
6. Award the parity score of 10 for proved equivalence, a proved tradeoff without an overall advantage, or a completed comparison with no established ordering. Record the basis. An unfinished comparison and its dependent total remain pending. An unspecified big-O constant gives no quantitative improvement evidence.
7. For submissions building on OGT, compare their substantive results with the cited OGT version for supplemental assessment and reproduction checks; B/C scores still use OPAPC.

## 5. Comparison Alignment and Evaluation Record

Use the fixed OPAPC implementation and conversions in Section 2 and Section 6. Check the submission's common parameter domain, initialization dependence, guarantee strength, and costs at the task's absolute accuracy. Asymptotic orders alone are insufficient for exact finite-time scoring; apply the completed-comparison and unfinished-review rules in Section 4. Compare one executable configuration per method at the same output guarantee and compatible budgets, including setup. Give independent evidence for each gain credited.

For every submission record: principal result; admissible class; eligibility and correctness decision; reproduction evidence; OPAPC comparison domain; A/B/C scores; I or pending flags; comparison evidence; resource table; and reviewer notes. Report the total and dimension scores, or the unresolved status where applicable.

## 6. Baseline implementation details

### Registered OPAPC implementation and accuracy conversion


For any profile W and n>=2, set G=I−W. Symmetry gives real eigenvalues; `||W−J||_2<=sigma<1` gives

```
G >= 0, ker G=span{1},
a=10−sigma <= lambda_min^+(G) <= lambda_max(G) <= b=10+sigma,
chi_bar=b/a.
```

A product Gv=v−Wv costs one permitted weighted-sum round and local subtraction. Negative eigenvalues of W cause no problem, so the task is **not** restricted to PSD input W. By Supplement D use the known spectral bounds a,b in all parameters. For 0<sigma<1:

```
T=floor(sqrt(chi_bar)),
c1=(sqrt(chi_bar)−1)/(sqrt(chi_bar)+1),
c2=(chi_bar+1)/(chi_bar−1),
c3=2 chi_bar/[(1+chi_bar)b]=1,
tau=min{1,(1+c1^T)/[2 sqrt(kappa)(1−c1^T)]},
eta=1/(4 tau L),
theta=(1+c1^(2T))/[eta(1+c1^T)^2], alpha=mu.
```

These are Corollary 1's parameters with justified spectral bounds, not a mixture with OGT. Start x_f^0=x^0 and y^0=0 in range of the polynomial gossip operator. No gradient, consensus, unknown optimizer/dual or full-spectrum computation is required for this initialization. AcceleratedGossip's scalar/vector three-term recurrences use exactly T products, can be streamed in constant vector storage and need no collection of individual neighbors beyond the permitted weighted sum.

For sigma=0, W=J and chi_bar=1; the printed c2 would divide by zero. Use the natural T=1 specialization H=G=I−J and Theorem 2 (PDF p7) with chi=1, tau=1/(2 sqrt(kappa)), eta=1/(4 tau L), theta=1/eta, alpha=mu. Its distance contraction is at least as strong as the conservative q_ref below. This is the same APAPC/OPAPC construction with one already perfectly conditioned gossip call, not a different algorithm's resource bound. The static profile already specifies n>=2, so the positive gossip spectrum exists throughout its declared network domain; n=1 is not part of this task.

### Actual output and finite-time bound

Use Theorem 2 directly on OPAPC's polynomial gossip operator H, as in Appendix D, to make the distance prefactor explicit under the same implementation and tuning. For 0<sigma<1, set r=c1^T. The spectral bounds and registered parameters satisfy

```
lambda1=(1+r)^2/(1+r^2), lambda2=(1−r)^2/(1+r^2),
lambda2 <= lambda_min^+(H) <= lambda_max(H) <= lambda1,
chi_H_bar=lambda1/lambda2 <= 4,
theta=1/(eta lambda1), tau=min{1, (1/2)sqrt(chi_H_bar/kappa)}.
```

With y0=0, y-star=−grad F(X-star) in range(H), and H^dagger the Moore–Penrose inverse, Theorem 2 and nonnegativity of its Bregman term give

```
C_init=(1/eta)||X0−X-star||²
       +(1/theta)||y0−y-star||²_{H^dagger}
       +[2(1−tau)/tau]D_F(X_f0,X-star),
q_H=[1+(1/4) min{1/sqrt(kappa chi_H_bar),1/chi_H_bar}]^(-1),
q_ref=[1+(1/16) min{2/sqrt(kappa),1}]^(-1),
E_k <= (eta C_init/n) q_H^k <= (eta C_init/n) q_ref^k,
K >= max{0, ceil(log(eta C_init/(n epsilon))/log(1/q_ref))}.
```

At sigma=0, use H=I−J and lambda1=lambda2=1 with the parameters above. The same distance bound holds. C_init is the explicit Theorem 2 energy; it is not identified with the existential constant in Corollary 1's differently weighted Bregman energy.

For C_init=0 the target is already attained; do not take log(0). The source theorem's accuracy is stacked squared distance, so the task uses epsilon_source=n epsilon. This is deterministic, not an expected or high-probability query theorem.

Absolute-accuracy resource comparisons retain the stated initialization dependence, or use a common valid upper bound when one is supplied or proved. Local gradient disagreement at the optimizer is not automatically controlled by a primal distance bound alone. These initialization quantities are used in the analysis; they need be available to the algorithm only if its parameters or stopping rule use them. Charge any operations used to obtain them.

### Same implementation's complete cost convention

For K outer steps and T as above (T=1 at sigma=0):

- gradient queries: exactly K per agent and nK network total (zero auxiliary setup queries; any optional queried initialization is charged);
- sequential communication rounds: KT; one d-vector on every active directed non-self edge per round, volume dKT per such edge, or 2|E|dKT scalars over an undirected graph with |E| non-self edges;
- local non-oracle arithmetic O(K[1+T(deg_i+1)]d), including the Chebyshev recurrence and weighted sums; scalar recurrence O(KT); row setup O(deg_i) and state initialization O(d);
- peak algorithmic vector memory O(d), plus O(deg_i) row weights if held locally, with streamed messages; no O(Td) trajectory storage is necessary;
- no output averaging is required for E_k, which evaluates local outputs. Charge any actual aggregation, precision certification, preprocessing, or additional initialization.

Thus the source's asymptotic orders are K=O(sqrt(kappa) log(initialization/epsilon)), KT=O(sqrt(kappa chi_bar) log(initialization/epsilon)); exact K,T/payload are the resource package for B/C. A smaller unspecified big-O constant is not an improvement. Network-wide volume and per-agent cost conventions must be held fixed.


## 7. Comparison safeguards

Use the applicable sharper registered bound, including its prefactor and costs, when judging strict improvement; exceeding only the conservative presentation factor does not suffice. For assumption extensions, score scope under A and specialize B/C comparisons to the common domain. Absence of a reference guarantee outside that domain is not itself a B/C improvement. Explicitly labeled conjectures are not asserted proved theorems. External standard results may be cited with their assumptions and applicability justified; novel steps require proof. Omitting only the citation version warrants a reminder with no loss of eligibility or points. Apply the mathematical correctness rule to every imported result.

An order-optimality certificate must match all stated problem-parameter and accuracy dependencies up to universal multiplicative constants, without suppressing unmatched logarithmic factors. Exact-constant optimality requires an exact matching lower bound. Award C = 30 if the submitted implementation attains a proved minimum for the full set of scored costs or attains a proved optimal tradeoff among them. If neither is established, award the cost tier supported by the remaining evidence. A certificate for B does not automatically establish C; record separate conclusions for each. A-necessity concerns the fixed reference guarantee, not a stronger target chosen solely by the submitter.

### Interpretation of full-score certificates

- **A = 30:** show that the evaluated assumptions/information are minimal for the benchmark target within the declared admissible hierarchy. Proving failure after deleting a condition is insufficient if weaker replacements remain unaddressed. Minimality within a self-selected stronger target or an arbitrarily restricted family does not establish full A-optimality.
- **B = 30:** provide an achievable guarantee and a matching impossibility bound for improving it across the admissible method class, with compatible parameter ranges and resource budgets. A fixed algorithm's worst case is not an algorithm-class lower bound.
- **C = 30:** show that the achieved resource requirements cannot be reduced for the same guarantee, accounting for allowed tradeoffs with other resources. Independent minima that cannot be attained by the same implementation do not establish a jointly optimal cost package. A certificate for just one resource does not certify the entire dimension.

A valid lower bound against a broader algorithm class also applies to the task's subclass, provided the instance, output, accuracy and access models align. A lower bound against a narrower class does not establish task-wide optimality. A certificate earns points within its dimension.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| A | Comparison | 0, 10, 20, 30 |
| B | Comparison | 0, 10, 20, 30 |
| C | Comparison | 0, 10, 20, 30 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
