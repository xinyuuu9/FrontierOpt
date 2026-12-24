# What earns a score

The versioned mathematical policy is `whole-submission/v1`. It applies to every mathematical assertion presented as established, including supplementary arguments, examples, comparisons, imports and cost bounds. The task defines what must be delivered and how many points each rubric item carries.

## From evidence to a decision

1. **Map the proof.** The annotator partitions the submission into modules and locates claims. The task specification fixes the mandatory requirements. The main path determines which claims the controller visits first.
2. **Check each claim.** A module checker examines local reasoning, dependencies and the conclusion separately. A wrong inference is an `error_candidate`. An unresolved interpretation or missing evidence is `uncertain`. A missing annotation can trigger a bounded annotation repair. This changes the map only.
3. **Review concerns independently.** The controller routes mathematical concerns to a second checker, even if no mandatory requirement ID is affected. The reviewer checks the original evidence, records the disputed claim and references its discovery report. A confirmed substantive error or essential gap anywhere yields zero. An unresolved finding keeps the result pending unless another zero condition is confirmed.
4. **Check completeness and reproduction.** Confirmed missing mandatory work gives zero. Pure reproduction requires a substantive match to the applicable designated results and no independent contribution beyond them. Merely using the same technique or obtaining the same asymptotic order is insufficient.
5. **Apply the task rubric.** The host verifies eligibility, allowed scores and item coverage before adding the base points and supported item scores. A later mathematical concern can return to independent review. A disagreement in an optional second assessment remains pending until resolved. Scores are never averaged across unresolved reviews.

A confirmed zero allows early stopping. An unchecked stage after an early stop conveys no judgment about that stage. A timeout, a failed process or an unavailable source does not show a mathematical claim is false.

## When does an explanation become a repair?

**A counterexample about actual iterates.** Suppose a proof uses $x^+=\Pi_{[0,1]}(x-f'(x)/\gamma)$ with $\gamma>0$. It cites $0\to1$ as a possible step while its own function satisfies $f'(0)=0$. The rule gives $x^+=0$. A judge who adds a linear term to make the step possible has changed the witness. If that step is essential to the claimed counterexample and no submitted argument supplies it, report the gap for independent review. A statement confined to arbitrary pairs of points has no reachability requirement.

**An ordinary expansion.** A proof integrates a directional estimate along $z(t)=a+t(b-a)$ for a Lipschitz map $F$. The composition $F\circ z$ is Lipschitz on the interval. Its one-dimensional derivative exists almost everywhere and the fundamental theorem for absolutely continuous functions applies. If the submitted calculation uses just this directional derivative, spelling it out preserves the route. Ambient almost-everywhere differentiability alone would not justify a claim about the full derivative on that particular segment.

The same test applies to a possible typo. A uniquely determined correction supported by the text may be harmless. A new hypothesis, altered domain, weakened conclusion or new essential proof step changes the submission. Omitted optional work and explicitly unused conjectures carry no proof obligation.

## Evidence and limitations

The [module checker](../.codex/agents/module_checker.toml) and [decisive checker](../.codex/agents/decisive_checker.toml) define the two roles. The [host checks](../src/frontieropt_eval/contract_validation.py) require evidence and distinct reports for a mathematical zero. Independent review uses a separate call and receives the original concern. It need not use a different model.

The evaluator checks coverage of the annotated claims. A mistaken annotation, missed assertion or reviewer error can still affect the outcome. For consequential comparisons, inspect the cited lines, the original proof and the independent assessment. State the exact policy, task revision and judge settings when presenting a score.

## Designated public results

For `public-designated/v1`, the curator fixes the exact public editions and evidence of publication before the freeze. Only explicitly designated results in those editions can support a reproduction zero. The compiler takes `public_at_freeze`, `public_sources` and source roles from the reviewed manifest. The evaluator validates the designation offline. A URL alone does not establish eligibility. A later publication belongs in a new version.

The reproduction checker receives the submitted proof, problem, core findings, targets and designated public texts. The strength checker can compare the proof to an explicitly stated benchmark result in the rubric. Discovering the same result independently as an unpublished baseline cannot trigger a reproduction penalty. If there are no public targets, the host records `not_needed` after a passing core and continues to strength scoring. Missing evidence for an existing target prevents evaluation.

Use a matching archived evaluator for a historical specification without this source attestation. New runs require a reviewed manifest and fresh version bindings.
