"""Fetch pinned public inputs and reconstruct only exact FrontierOpt reference files."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
import tomllib
from urllib.parse import urlparse
from rebuild import reconstruct

ROOT = Path(__file__).resolve().parent
HOSTS = {
    "arxiv.org",
    "optimization-online.org",
    "proceedings.mlr.press",
    "papers.neurips.cc",
    "www.tau.ac.il",
    "www.jmlr.org",
}


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check_bank(manifest, bank):
    idx = bank / "current.toml"
    if digest(idx) != manifest["bank_index_sha256"]:
        raise ValueError("Wrong bank revision")
    registered = {}
    for task in tomllib.loads(idx.read_text(encoding="utf-8"))["tasks"]:
        p = bank / task["source_manifest"]
        if digest(p) != task["source_manifest_sha256"]:
            raise ValueError("Changed source manifest")
        for r in tomllib.loads(p.read_text(encoding="utf-8"))["references"]:
            registered.setdefault(r["sha256"], []).append(task["question"])
    expected = {r["sha256"]: r["questions"] for r in manifest["references"]}
    if registered != expected:
        raise ValueError("Bank and reference inventory disagree")


def valid(path, source):
    if path.is_symlink() or not path.is_file():
        return False
    if "size" in source and path.stat().st_size != source["size"]:
        return False
    return digest(path) == source["sha256"]


def acquire(keys, sources, cache, offline):
    last_request = {}
    blocked = set()
    result = {}
    for k in sorted(keys, key=lambda key: (not key.startswith("src-"), key)):
        item = sources[k]
        url = item["url"]
        host = urlparse(url).hostname
        if (
            not re.fullmatch("[A-Za-z0-9.-]+", k)
            or k in (".", "..")
            or host not in HOSTS
            or not url.startswith("https://")
        ):
            raise ValueError("Unexpected key or host")
        path = cache / k
        if path.exists() or path.is_symlink():
            result[k] = "ok" if valid(path, item) else "invalid cache"
            continue
        if offline or host in blocked:
            result[k] = "absent" if offline else "deferred"
            continue
        delay = 3.2 if host == "arxiv.org" else 1.0
        if host in last_request:
            time.sleep(max(0, last_request[host] + delay - time.monotonic()))
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            new = Path(tmp) / "download"
            p = subprocess.run(
                [
                    "curl",
                    "-q",
                    "--silent",
                    "--location",
                    "--proto",
                    "=https",
                    "--proto-redir",
                    "=https",
                    "--max-redirs",
                    "5",
                    "--max-time",
                    "180",
                    "--connect-timeout",
                    "15",
                    "--max-filesize",
                    "32000000",
                    "--output",
                    str(new),
                    "--write-out",
                    "%{http_code}",
                    url,
                ],
                capture_output=True,
                text=True,
            )
            last_request[host] = time.monotonic()
            if p.stdout in ("403", "429"):
                blocked.add(host)
            if p.returncode != 0 or p.stdout != "200":
                result[k] = f"curl {p.returncode}, HTTP {p.stdout}"
            elif valid(new, item):
                new.chmod(0o600)
                os.link(new, path)
                result[k] = "ok"
            else:
                result[k] = "changed content"
        print(k, result[k], flush=True)
    return result


def run(args):
    import logging

    logging.getLogger("pypdf").setLevel(logging.ERROR)
    os.umask(0o077)
    m = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    check_bank(m, args.bank)
    if args.output.exists():
        raise ValueError("Choose a new output directory")
    if args.cache.is_symlink():
        raise ValueError("Cache must not be a symlink")
    if (
        args.output.resolve() == args.cache.resolve()
        or args.cache.resolve().is_relative_to(args.output.resolve())
    ):
        raise ValueError("Keep the download cache separate from the output directory")
    for p in [args.cache, args.output]:
        if p.resolve().is_relative_to(
            args.bank.resolve().parent
        ) or p.resolve().is_relative_to(ROOT.parents[1]):
            raise ValueError(
                "Keep downloaded and private files outside the release repository"
            )
    args.cache.mkdir(parents=True, exist_ok=True)
    refs = m["references"]
    keys = set()
    for a in refs:
        if args.mode in ("tex", "all"):
            keys.update(a.get("tex", []))
            if "alternate_tex" in a:
                keys.add(a["alternate_tex"])
        if args.mode in ("frozen", "all"):
            keys.update(a["inputs"])
    status = acquire(keys, m["sources"], args.cache, args.offline)
    out = args.output / "references"
    out.mkdir(parents=True)
    report = []
    for a in refs:
        h = a["sha256"]
        if not re.fullmatch("[a-f0-9]{64}", h):
            raise ValueError("Invalid hash")
        row = {
            "number": a["number"],
            "sha256": h,
            "questions": a["questions"],
            "basis": a["basis"],
        }
        report.append(row)
        keys = a["inputs"]
        data = None
        why = ""
        try:
            supplied = args.supplied / (h + ".txt") if args.supplied else None
            if supplied and (supplied.exists() or supplied.is_symlink()):
                if valid(supplied, a):
                    data = supplied.read_bytes()
                    why = "supplied"
                else:
                    why = "invalid supplied text"
            elif a.get("supplied_only") or a.get("reading_copy_only"):
                # Do not replace the frozen journal edition with a different version.
                key = a["registered_pdf_sha256"]
                if not re.fullmatch("[a-f0-9]{64}", key):
                    raise ValueError("Invalid PDF hash")
                authorized = args.supplied / (key + ".pdf") if args.supplied else None
                if authorized and valid(authorized, {"sha256": key}):
                    data = reconstruct(a, [authorized])
                    why = "supplied PDF"
                elif authorized and (authorized.exists() or authorized.is_symlink()):
                    why = "invalid supplied PDF"
                elif a.get("supplied_only"):
                    why = "supply the exact registered text or PDF"
                else:
                    why = "reading copy only, supply the exact registered text or PDF"
            elif args.mode == "tex" and keys and keys != a.get("tex"):
                why = "non-TeX edition"
            elif any(status.get(k) != "ok" for k in keys):
                why = "unavailable input"
            else:
                data = reconstruct(a, [args.cache / k for k in keys])
                why = m["sources"][keys[0]]["kind"]
        except Exception as e:
            why = "conversion failed: " + str(e)[:120]
        if data is not None and hashlib.sha256(data).hexdigest() != h:
            why = "digest mismatch"
            data = None
        if data is not None:
            with (out / (h + ".txt")).open("xb") as f:
                f.write(data)
        row.update(verified=data is not None, reason=why)
    tasks = {q for row in report for q in row["questions"]}
    missing = {q for row in report if not row["verified"] for q in row["questions"]}
    exact = sum(r["verified"] for r in report)
    total = sum(v == "ok" for v in status.values())
    summary = dict(
        mode=args.mode,
        verified=exact,
        total=len(refs),
        ready=sorted(tasks - missing),
        blocked=sorted(missing),
        inputs=status,
        files=report,
    )
    (args.output / "report.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        f"Inputs {total}/{len(status)}. Exact references {exact}/{len(refs)}. Tasks with all references {len(tasks - missing)}/{len(tasks)}."
    )
    if missing:
        print("Blocked:", ", ".join(sorted(missing)))
        if args.require_complete:
            return 2
    unexpected = any(
        not r["verified"]
        and r["reason"] not in ("non-TeX edition", "supply the exact registered text or PDF")
        and not r["reason"].startswith("reading copy only")
        for r in report
    )
    return 1 if total < len(status) or unexpected else 0


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--cache", type=Path, required=True, help="Private download directory"
    )
    p.add_argument(
        "--output",
        type=Path,
        required=True,
        help="New private directory for the report and exact files",
    )
    p.add_argument(
        "--mode",
        choices=("tex", "frozen", "all"),
        default="frozen",
        help="TeX archives only, current edition inputs (default), or both",
    )
    p.add_argument(
        "--bank",
        type=Path,
        default=ROOT.parents[1] / "benchmark",
        help="FrontierOpt/benchmark, checked against the pinned revision",
    )
    p.add_argument("--offline", action="store_true", help="No network requests")
    p.add_argument(
        "--supplied",
        type=Path,
        help="Authorized local copies named <sha256>.txt or registered Q20 and Q27 PDFs named <sha256>.pdf",
    )
    p.add_argument(
        "--require-complete",
        action="store_true",
        help="Exit 2 unless every registered text is verified",
    )
    try:
        raise SystemExit(run(p.parse_args()))
    except (ValueError, OSError) as e:
        p.exit(1, str(e) + "\n")
