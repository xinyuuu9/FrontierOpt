"""Verify the public release offline with the evaluator installed. No reference texts needed."""

from collections import Counter
import csv
from fractions import Fraction
from html import unescape
import json
import math
import re

from frontieropt_eval.contract_validation import MATH_POLICY
from frontieropt_eval.final_scoring import derive_final_decision, load_scoring_policy
from frontieropt_eval.task_spec import TaskSpec
from prepare_benchmark import BANK, ROOT, FILES, bindings, digest, matched_sources, read, require

ARCHIVE = ROOT / "results/2026-12-09"
SCORES = "f70203cf94d27df684b85f19509b04467239c609ab99420dcba9196d34e6b71a"
QUESTIONS = [f"Q{n:02d}" for n in range(1, 64)]
STATEMENT_ONLY = set(
    "Q01 Q03 Q10 Q56 Q57 Q58 Q59 Q60 Q61 Q62 Q63".split()
)
INDEPENDENT = {
    "Q02": ("BONUS_LOWER", [0, 15]),
    "Q06": ("L", [10, 20]),
    "Q07": ("L", [10, 20]),
    "Q19": ("L_MATCH", [0, 10, 20]),
    "Q21": ("C_N", [0, 10, 20, 30]),
    "Q22": ("C_S", [0, 15, 22.5, 30]),
}


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def catalog(folder):
    script = (folder / "catalog.js").read_text(encoding="utf-8")
    return json.loads(
        script.removeprefix("window.FRONTIEROPT = ").strip().removesuffix(";")
    )["tasks"]


def archive():
    meta = json.loads((ARCHIVE / "manifest.json").read_text(encoding="utf-8"))
    for name, h in meta["files_sha256"].items():
        require(digest(ARCHIVE / name) == h, f"Historical file differs ({name})")
    require(
        digest(ARCHIVE / "results.json") == SCORES == digest(ROOT / "results.json"),
        "Published results changed",
    )
    require(
        digest(ARCHIVE / "task-ids.csv") == digest(ROOT / "task-ids.csv"),
        "ID table changed",
    )
    data = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    require(
        data["as_of"] == meta["as_of"] == "2026-12-09T20:31:58+08:00"
        and data["maximum_score"] == 100
        and len(data["models"]) == 8,
        "Wrong historical release",
    )
    records = {}
    for model in data["models"]:
        require(set(model["scores"]) == set(QUESTIONS), "Missing historical scores")
        for q, score in model["scores"].items():
            missing = q in model["non_submissions"]
            require(
                0 <= score <= 100 and (not missing or score == 0), f"Invalid score {q}"
            )
            records[model["model"], q] = missing
    csv_path = ARCHIVE.parent / "r1-versions.csv"
    require(
        digest(csv_path) == meta["version_bindings_sha256"], "R1 version table differs"
    )
    version_file = ARCHIVE.parent / "r1-tasks.csv"
    require(
        digest(version_file) == meta["task_versions_sha256"], "R1 task bindings differ"
    )
    versions = {row["question"]: row for row in csv_rows(version_file)}
    require(set(versions) == set(QUESTIONS), "Missing R1 rubric versions")
    statuses, search = Counter(), Counter()
    for row in csv_rows(csv_path):
        key = row["model"], row["question"]
        status = row["status"]
        require(
            row["round"] == "r1" and records.pop(key) == (status == "no_submission"),
            f"R1 version mismatch for {key}",
        )
        statuses[status] += 1
        if status != "no_submission":
            version = versions[row["question"]]
            for field in ("spec_sha256", "scoring_policy_sha256"):
                require(
                    row[field] == version["r1_" + field],
                    f"R1 binding differs for {key}",
                )
            require(
                row["original_spec_id"] == version["r1_spec_id"],
                f"Wrong R1 spec ID for {key}",
            )
            search[row["web_search"]] += 1
            for field in ("spec_sha256", "scoring_policy_sha256"):
                require(re.fullmatch("[0-9a-f]{64}", row[field]), f"Bad R1 {field}")
    require(
        not records
        and statuses == {"graded": 498, "graded_reviewed": 3, "no_submission": 3}
        and search == {"live": 56, "disabled": 445},
        "Incomplete R1 archive",
    )


def exact(value):
    return Fraction(value).limit_denominator(120)


def check_scoring(q, policy, tiers):
    regular = set(policy["comparison_item_ids"])
    awards = set(policy["independent_award_ids"])
    require(
        regular.isdisjoint(awards) and regular | awards == set(tiers),
        f"{q} item partition",
    )
    require(
        awards == ({INDEPENDENT[q][0]} if q in INDEPENDENT else set()),
        f"{q} independent award",
    )
    for k in awards:
        require(tiers[k] == INDEPENDENT[q][1], f"{q} independent tiers changed")
    for k in regular:
        values = list(map(exact, tiers[k]))
        neutral = exact(policy["neutral_points"][k])
        top = values[-1]
        expected = [0] + [neutral, (neutral + top) / 2, top]
        require(values == expected and 0 < neutral < top, f"{q}/{k} comparison tiers")
    require(
        sum(exact(policy["neutral_points"][k]) for k in regular) == 30, f"{q} parity"
    )

    passing = {
        "decision": {
            "math_status": "pass",
            "completion_status": "pass",
            "zero_eligible": "not_eligible",
        }
    }
    reproduction = {
        "decision": {"gate_status": "pass", "zero_eligible": "not_eligible"}
    }
    strength = {
        "decision": {"strength_status": "completed", "zero_eligible": "not_eligible"},
        "task_validity": {"status": "pass"},
        "review_requests": [],
    }
    # Enumerate feasible aggregate tiers, including every independent-award level.
    for level in (0, -3, -2, -1):
        for bonus in INDEPENDENT[q][1] if awards else [0]:
            chosen = {k: v[level] if k in regular else bonus for k, v in tiers.items()}
            strength["items"] = [
                {"item_id": k, "status": "scored", "score": v}
                for k, v in chosen.items()
            ]
            result = derive_final_decision(passing, reproduction, strength, policy)
            total = 10 + sum(map(exact, chosen.values()))
            require(
                result["status"] == "scored" and math.isclose(result["score"], total),
                f"{q} grade aggregation",
            )
    require(result["score"] == 100, f"{q} maximum")
    zero = {"decision": {"zero_eligible": "eligible"}}
    for idx in range(3):
        stages = [passing, reproduction, strength]
        stages[idx] = zero
        require(
            derive_final_decision(*stages, policy)["score"] == 0, f"{q} zero precedence"
        )
    strength["review_requests"] = [{"affects_eligibility": True}]
    pending = derive_final_decision(passing, reproduction, strength, policy)
    require(
        pending["status"] == "pending" and "score" not in pending,
        f"{q} pending decision",
    )


def check_text(q, task, previous, folder):
    text = (folder / "problem.md").read_text(encoding="utf-8")
    rubric = (
        (folder / "rubric.md").read_text(encoding="utf-8")
        if q not in STATEMENT_ONLY
        else None
    )
    require(
        text.startswith(f"# {q}. {task['title']}\n")
        and (rubric is None or rubric.startswith(f"# {q}. ")),
        f"{q} title",
    )
    require(
        task["sections"][:-1] == previous["sections"][:-1],
        f"{q} changed website problem",
    )
    section = task["sections"][-1]
    require(section["kind"] == "scoring", f"{q} scoring section")
    sentence = "A confirmed substantive mathematical error or essential proof gap anywhere in the submission"
    require(
        sentence in text
        and sentence in section["html"]
        and (rubric is None or MATH_POLICY in rubric),
        f"{q} policy",
    )
    require(
        "](sources.toml)" not in text and "references/" not in text,
        f"{q} solver separation",
    )
    new_html = section["html"]
    old_html = previous["sections"][-1]["html"]
    public_rule = sentence + " gives a total of 0, even in an optional claim. "
    public_rule += (
        "Missing mandatory content also gives a total of 0. No reproduction target is designated for this problem."
        if q in ("Q01", "Q03", "Q56", "Q57", "Q58", "Q59", "Q62")
        else "Missing mandatory content or pure reproduction also gives a total of 0."
    )
    prior = "A substantive mathematical error, missing mandatory content, or pure reproduction gives a total of 0."
    expected = old_html.replace(prior, public_rule).replace(
        "The base point and three parity scores",
        "The base score and three parity scores",
    )
    require(
        new_html == expected and public_rule in text, f"{q} inconsistent public rubric"
    )
    # Compare all non-formula numbers in the two public renderings, including exact thirds.
    html = unescape(
        re.sub(r"<[^>]+>", "", re.sub(r"<math\b.*?</math>", "", new_html, flags=re.S))
    )
    headings = list(re.finditer(r"(?im)^## [^\n]*(?:evalua|scor).*$", text))
    start = (
        headings[-1].end() if headings else text.rindex("The comparison baseline is")
    )
    md = re.sub(
        r"\$\$.*?\$\$|\$.*?\$|\\\(.*?\\\)|\\\[.*?\\\]", "", text[start:], flags=re.S
    )

    def numbers(s):
        return re.findall(r"(?<!\w)\d+(?:\.\d+|/\d+)?(?!\w)", s)

    require(numbers(html) == numbers(md), f"{q} website and Markdown scores differ")


def main():
    require(matched_sources(None, set()) == {}, "Empty reference set needs no files")
    require(MATH_POLICY == "whole-submission/v1", "Wrong evaluator policy")
    archive()
    tasks = catalog(ROOT)
    prior = catalog(ARCHIVE)
    ids = {r["current_id"]: r for r in csv_rows(ROOT / "task-ids.csv")}
    index = read(BANK / "current.toml")
    require(
        index["math_policy"] == MATH_POLICY and index["maximum_score"] == 100
        and index["reproduction_policy"] == "public-designated/v1",
        "Index policy",
    )
    visible = [q for q in QUESTIONS if q not in STATEMENT_ONLY]
    statements = csv_rows(BANK / "statements.csv")
    require(
        [t["question"] for t in index["tasks"]] == visible
        and [t["id"] for t in tasks] == [t["id"] for t in prior] == QUESTIONS
        and [r["question"] for r in statements] == QUESTIONS
        and len({r["task_id"] for r in index["tasks"]}) == len(visible) == 52
        and set(ids) == set(QUESTIONS),
        "Incomplete or duplicate ID mapping",
    )
    require(
        {p.name for p in BANK.iterdir()}
        == set(QUESTIONS) | {"current.toml", "README.md", "statements.csv"},
        "Unexpected bank files",
    )
    for item, task, historical in zip(statements, tasks, prior, strict=True):
        q = item["question"]
        folder = BANK / q
        only = q in STATEMENT_ONLY
        expected = {"problem.md"} if only else set(FILES)
        require(
            not folder.is_symlink()
            and {p.name for p in folder.iterdir()} == expected
            and all(p.is_file() and not p.is_symlink() for p in folder.iterdir()),
            f"{q} unexpected files",
        )
        require(
            item["judge_materials"] == ("statement_only" if only else "public")
            and item["path"] == f"{q}/problem.md"
            and item["sha256"] == digest(folder / "problem.md"),
            f"{q} changed statement or scope",
        )
        require(
            task["title"] == item["title"] == ids[q]["title"]
            and task["legacyId"] == ids[q]["previous_id"],
            f"{q} public mapping",
        )
        check_text(q, task, historical, folder)
    hashes = []
    registered = {}
    total = 0
    for row in index["tasks"]:
        q = row["question"]
        s = bindings(row)
        require(s["title"] == ids[q]["title"], f"{q} specification title")
        for ref in s["references"]:
            registered.setdefault(ref["sha256"], []).append(q)
        labels = set(re.findall(r"(?<![A-Za-z0-9])Q\d{2}(?!\d)", json.dumps(s)))
        require(labels == {q}, f"{q} stale or inconsistent ID")
        for ref in s["references"]:
            require(
                ref.get("title")
                and ref.get("url", "https://").startswith(("https://", "http://")),
                f"{q} invalid reference metadata",
            )
        hashes.extend(ref["sha256"] for ref in s["references"])
        # Validate metadata without creating placeholder texts. Real runs use TaskSpec.load
        # on the materialized copy, which also rechecks the actual frozen reference bytes.
        metadata = dict(
            s,
            references=[
                {k: v for k, v in r.items() if k != "path"} for r in s["references"]
            ],
        )
        spec = TaskSpec(BANK / row["path"], metadata, row["sha256"])
        spec.validate()
        require(
            s["reproduction_policy"] == index["reproduction_policy"]
            and bool(spec.reproduction_targets)
            and {r["id"] for r in s["references"] if "reproduction" in r["roles"]}
            == {t["reference_id"] for t in spec.reproduction_targets},
            f"{q} invalid public target set",
        )
        _, policy = load_scoring_policy(spec)
        require(
            s["math_policy"]
            == policy["math_policy"]
            == s["correctness"]["policy"]
            == MATH_POLICY
            and policy["base_points"] == 10
            and policy["max_points"] == 100,
            f"{q} policy",
        )
        tiers = {i["id"]: sorted(i["allowed_scores"]) for i in spec.strength_view()}
        total += len(tiers)
        check_scoring(q, policy, tiers)
    downloads = json.loads(
        (ROOT / "scripts/references/manifest.json").read_text(encoding="utf-8")
    )
    require(
        downloads["bank_index_sha256"] == digest(BANK / "current.toml")
        and len(downloads["references"]) == len(registered)
        and {a["sha256"]: a["questions"] for a in downloads["references"]}
        == registered,
        "Download inventory differs from the public index",
    )
    used = set()
    local_pdfs = {}
    for a in downloads["references"]:
        require(a["basis"] == "external", "Unpublished reference")
        require(bool(a["inputs"]) != bool(a.get("supplied_only")), "Invalid input mode")
        if a.get("supplied_only") or a.get("reading_copy_only"):
            require(
                re.fullmatch("[a-f0-9]{64}", a["registered_pdf_sha256"]),
                "Missing registered PDF hash",
            )
            local_pdfs[a["number"]] = a["questions"]
        used.update(a["inputs"])
        used.update(a.get("tex", []))
        if "alternate_tex" in a:
            used.add(a["alternate_tex"])
    require(local_pdfs == {40: ["Q20"], 53: ["Q27"]}, "Unexpected manual inputs")
    require(used == set(downloads["sources"]), "Unbound download input")
    require(
        (total, len(hashes), len(set(hashes))) == (181, 86, 59), "Registration counts"
    )
    print(
        f"Verified {len(QUESTIONS)} statements, {len(visible)} public grading specifications, "
        f"{total} rubric items, {len(hashes)} registrations for {len(registered)} source digests and 504 R1 results."
    )
    print(
        "Offline checks only. Run check_task_bank.py on a private pack to verify source text bytes."
    )


if __name__ == "__main__":
    main()
