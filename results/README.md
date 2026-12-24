# Historical results

The [9 December 2026 release](2026-12-09/) preserves the original public website, rubric summaries, [protocol](2026-12-09/index.html#/protocol), [ID mapping](2026-12-09/task-ids.csv) and [results](2026-12-09/results.json). [File hashes](2026-12-09/manifest.json) identify the exact snapshot. Serve the repository over HTTP to use the archived site's navigation.

GPT-6.2-astra at maximum reasoning effort evaluated 501 submissions under the original required-conclusion rule. Three explicit non-submissions contributed zero. Each of the eight means uses all 63 public IDs. The root `results.json` is a byte-identical copy for existing links.

The current benchmark uses `whole-submission/v1`. No score in this snapshot was recomputed or relabeled. Report the edition with every result. A new evaluation belongs in a separate directory with its own manifest. The historical release preserves the published data and procedure. It does not include private submissions, review traces or an executable replay of the historical judge.

## R1 version bindings

[Per-result bindings](r1-versions.csv) identify the original specification, scoring policy digest and result protocol for each graded submission. IDs in the first column use the public numbering. The judge used a 10-point internal maximum. The search setting was disabled for 445 evaluations and live for 56. The historical site already displays these scores on a 100-point scale. Do not multiply the published JSON again. The three marked `graded_reviewed` entries use the final reviewed score from the historical release. The bindings identify the underlying judge version. The three non-submissions have no judge artifact.

[Task versions](r1-tasks.csv) retain the original R1 rubric versions and hashes of the historical problem, rubric, specification and scoring policy. Historical identifiers are preserved within those version strings. Use the first column for the public ID.
