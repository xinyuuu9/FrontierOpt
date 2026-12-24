---
name: compile-evaluation-spec
description: Extract and compile a reviewed evaluation_spec.toml from canonical problem.md and rubric.md sources.
---

# Compile an evaluation spec

A reproduction target requires a reviewed manifest entry with `public_at_freeze = true`, nonempty `public_sources` and the `reproduction` role. Draft references cannot grant public status. Record no targets when the designated public set is empty.

Use this workflow when a task needs a task-level `evaluation_spec.toml` for
correctness/completeness, pure reproduction, and conclusion-strength stages.

## Inputs

- A source manifest in TOML with one task entry.
- The canonical `problem.md`.
- The human-authored `rubric.md`.
- Optional designated reference files for reproduction and strength comparison.
- A JSON draft produced by the narrow `evaluation_spec_author` role.

## Workflow

1. Read the source manifest and resolve paths relative to the manifest.
2. Read the complete problem and rubric sources once.
3. Ask `evaluation_spec_author` for a structured draft. The role may extract
   explicit requirements, gates, reference registrations, reproduction targets,
   and strength items. It must preserve uncertainty as `pending`.
4. Run `spec_compiler.py compile` on the draft.
5. The compiler computes source hashes, checks IDs and source references, writes
   a stable `evaluation_spec.toml`, and writes a human-readable compile report.
6. Review the generated TOML. Keep `status = "draft"` until a human approves it.
7. Change the status to `reviewed` or `frozen` only through an explicit review
   step. The compiler never infers approval from a successful parse.

## Authority rules

- `problem.md` is authoritative for task content.
- `rubric.md` is authoritative for gates, scoring, and comparison rules.
- Reference files are authoritative for reproduction and strength baselines.
- The agent may not invent mandatory requirements, scoring items, or reference
  conclusions absent from the supplied sources.
- Missing source anchors, ambiguous applicability, and unresolved mapping stay
  pending and appear in the compile report.
- Preserve the original requirements, optional work and scoring tiers.
  Missing bibliographic metadata alone is advisory. Under the runtime
  whole-submission policy, check mathematical misapplications even in an
  optional comparison. Never encode an optional result as mandatory.

## Outputs

```text
evaluation_specs/<task_id>/
├── evaluation_spec.toml
└── compile_report.md
```

The final TOML is the task-level contract. Submission-specific files belong in
`evaluation_cases/<task_id>/<submission_id>/evaluation_case.toml`.
