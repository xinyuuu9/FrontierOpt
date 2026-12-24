"""Materialize a private runnable task pack from locally held, hash-matched sources."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "benchmark"
FILES = (
    "problem.md",
    "rubric.md",
    "evaluation_spec.toml",
    "scoring_policy.toml",
    "sources.toml",
)


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def read(path):
    return tomllib.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bindings(row):
    q = row["question"]
    require(re.fullmatch(r"Q(?:0[1-9]|[1-5][0-9]|6[0-3])", q), "Invalid public ID")
    folder = BANK / q
    require(
        row["path"] == f"{q}/evaluation_spec.toml"
        and row["source_manifest"] == f"{q}/sources.toml",
        f"{q} index paths differ",
    )
    for name in FILES:
        path = folder / name
        require(path.resolve() == path and path.is_file(), f"{q} invalid file {name}")
    require(
        digest(folder / "sources.toml") == row["source_manifest_sha256"],
        f"{q} source index",
    )
    data = read(folder / "sources.toml")
    for name in FILES[:-1]:
        stem = Path(name).stem
        require(
            data[f"{stem}_path"] == name
            and data[f"{stem}_sha256"] == digest(folder / name),
            f"{q} invalid {name} binding",
        )
    spec = read(folder / "evaluation_spec.toml")
    require(
        data["evaluation_spec_sha256"] == row["sha256"], f"{q} specification digest"
    )
    require(
        row["task_id"] == spec["task_id"] == data["task_id"]
        and q == data["question"] == spec["question"],
        f"{q} identity mismatch",
    )
    require(spec["references"] == data["references"], f"{q} reference metadata differs")
    for ref in spec["references"]:
        value = ref["sha256"]
        require(
            re.fullmatch("[a-f0-9]{64}", value)
            and ref["path"] == f"../references/{value}.txt",
            f"{q} invalid reference binding",
        )
    return spec


def matched_sources(source, needed, *, partial=False):
    if not needed:
        return {}
    require(
        source is not None and source.is_dir(),
        "Use --source with a local directory of authorized, frozen reference files",
    )
    matches = {}
    for folder, subdirs, names in os.walk(source, followlinks=False):
        subdirs[:] = [d for d in subdirs if not d.startswith(".")]
        for name in names:
            path = Path(folder) / name
            if name.startswith(".") or path.is_symlink() or not path.is_file():
                continue
            value = digest(path)
            if value in needed:
                matches[value] = path
                if matches.keys() == needed:
                    return matches
    if partial:
        return matches
    missing = sorted(needed - matches.keys())
    raise ValueError(
        f"Missing {len(missing)} frozen reference files. SHA-256\n" + "\n".join(missing)
    )


def prepare(source, output, question=None, candidate=None, *, available_only=False):
    output = output.expanduser().resolve()
    require(
        not output.is_relative_to(ROOT),
        "Choose an output directory outside the repository",
    )
    require(not output.exists(), "Choose a new output directory")
    require(
        not candidate or (question and candidate.is_file()),
        "Use --candidate FILE with --question Qnn",
    )
    original = (BANK / "current.toml").read_text(encoding="utf-8")
    rows = tomllib.loads(original)["tasks"]
    selected = [row for row in rows if question is None or row["question"] == question]
    require(not (available_only and question), "Choose --question or --available-only")
    if (
        question
        and not selected
        and re.fullmatch(r"Q(?:0[1-9]|[1-5][0-9]|6[0-3])", question)
    ):
        raise ValueError(
            f"{question} is statement-only in this release. No judge pack is published."
        )
    require(
        selected and (question is None or len(selected) == 1),
        "Unknown or duplicate question",
    )
    needed = {ref["sha256"] for row in selected for ref in bindings(row)["references"]}
    found = matched_sources(source, needed, partial=available_only)
    if available_only:
        ready = []
        for row in selected:
            if all(ref["sha256"] in found for ref in bindings(row)["references"]):
                ready.append(row)
            else:
                print(f"Skipped {row['question']} (missing exact reference)")
        require(ready, "No task has all its registered references")
        selected = ready
        used = {
            ref["sha256"] for row in selected for ref in bindings(row)["references"]
        }
        found = {h: p for h, p in found.items() if h in used}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / "pack"
        store = stage / "references"
        store.mkdir(parents=True)
        for h, original_path in found.items():
            raw = original_path.read_bytes()
            require(
                hashlib.sha256(raw).hexdigest() == h,
                f"Reference changed during copy ({h})",
            )
            raw.decode("utf-8")
            (store / f"{h}.txt").write_bytes(raw)
        for row in selected:
            q = row["question"]
            (stage / q).mkdir()
            for name in FILES:
                (stage / q / name).write_bytes((BANK / q / name).read_bytes())
        if len(selected) != len(rows):
            head, *parts = original.split("[[tasks]]")
            require(len(parts) == len(rows), "Unexpected index format")
            original = head + "".join(
                "[[tasks]]" + parts[rows.index(row)] for row in selected
            )
        (stage / "current.toml").write_text(original, encoding="utf-8")
        if candidate:
            row = selected[0]
            task = {
                "task_id": row["task_id"],
                "submission_id": f"{question}-local",
                "spec_path": row["path"],
                "spec_sha256": row["sha256"],
                "candidate_path": str(candidate.resolve()),
            }
            (stage / "evaluation_case.toml").write_text(
                "".join(
                    f"{key} = {json.dumps(value, ensure_ascii=False)}\n"
                    for key, value in task.items()
                ),
                encoding="utf-8",
            )
        stage.chmod(0o700)
        stage.rename(output)
    print(
        f"Prepared {len(selected)} tasks with {len(found)} distinct reference files in {output}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        help="Local directory scanned offline. Required only for tasks with registered files.",
    )
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="New private directory outside this repository",
    )
    parser.add_argument(
        "--question", help="Public ID such as Q22. Omit to prepare all published tasks"
    )
    parser.add_argument(
        "--candidate",
        type=Path,
        help="Also write a case pointing to this local submission",
    )
    parser.add_argument(
        "--available-only",
        action="store_true",
        help="Prepare only complete public tasks and list every omission",
    )
    args = parser.parse_args()
    try:
        prepare(
            args.source,
            args.output,
            args.question,
            args.candidate,
            available_only=args.available_only,
        )
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f"Cannot prepare task pack. {exc}\n")
