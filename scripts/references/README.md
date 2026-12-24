# Rebuilding the registered references

The [manifest](manifest.json) covers all 52 published judge specifications. Each record identifies the relevant problems, sources, hashes and conversion rules. Numeric recipe IDs are independent of question numbers.

Download only materials you are entitled to access. Each source retains its own terms. Keep downloaded documents and extracted text outside the repository. This tool makes HTTPS GET requests to the listed public sources. It never submits proofs, local documents or model requests. It does not execute LaTeX or unpack archives to disk.

## Quick start

Use Python 3.11 or newer and `curl`. Run from the repository root. To fetch only the 49 versioned TeX sources and build all texts that can be reproduced from TeX alone, use

```bash
python scripts/references/download_references.py --mode tex --cache ../reference-cache --output ../tex-check
```

For the full set of current inputs, two PDF extraction versions are needed to reproduce the original mathematical symbols and whitespace. Install each in its own environment. The first command uses the active environment. The second environment runs only the legacy proceedings converter.

```bash
python -m pip install "pypdf==6.21.4"
python -m venv ../layout-venv
../layout-venv/bin/python -m pip install "pypdf==6.12.0"
export FRONTIEROPT_LEGACY_PYTHON="$PWD/../layout-venv/bin/python"
python scripts/references/download_references.py --mode all --cache ../reference-cache --output ../verified
```

Use a fresh output directory each time. Reuse the cache across runs. Add `--offline` to prohibit downloads. The default mode `frozen` requests just the inputs used for current judging and the Q27 reading copy. Mode `all` also caches the optional TeX sources. The tool downloads serially with a delay between requests and stops requesting a host after HTTP 403 or 429. Changed downloads fail closed. A mismatched cache entry is left untouched.

## What the hashes establish

| Registered inputs | Count | How to reproduce |
| --- | ---: | --- |
| TeX-derived documents and excerpts | 49 | Restore versioned arXiv sources and apply the pinned assembly rules. |
| Q08 HTML-derived texts | 3 | Preserve original mathematical alt text and whitespace. TeX is available for reading. |
| PDF-derived texts for Q05, Q12, Q20, Q26, Q30 and Q46 | 5 | Extract the registered public PDFs. Some problems share a reference. |
| Q20 and Q27 journal texts | 2 | Supply one authorized matching file for each problem as described below. |

The 59 texts have 86 uses. Some papers support multiple tasks or yield more than one designated excerpt. The TeX-only mode preserves the distinction between TeX, HTML and PDF editions. A match certifies the bytes used by the evaluator. It cannot guarantee that a new model judgment will agree with a previous one.

### Q20 and Q27

Q20 requires the [2014 journal edition](https://doi.org/10.1007/s10107-013-0677-5) of Devolder, Glineur and Nesterov. The earlier manuscript differs from that edition. For Q27 the [public reading copy](https://www.tau.ac.il/~becka/FISTA.pdf) differs from the registered file. The downloader leaves both problems incomplete unless a matching local copy is available.

Place the authorized PDF or the exact UTF-8 text for each problem in a private directory such as `../authorized-files`. Use the file's SHA-256 digest as its name, followed by `.pdf` or `.txt`. The tool checks the contents and reads these files locally.

| Problem | Registered PDF filename | Registered text filename |
| --- | --- | --- |
| Q20 | `427cee6f790a9dba259592cf1e104a27a810945ce66629092962c7a0275eb901.pdf` | `6ab641fda062b9f9e5079403759f697b8dcdeca0c006bc7241aa04c05f147de0.txt` |
| Q27 | `7266cad4e4e4939842c96fca1546b613d89dc93527dfb7e353d0757182d339fe.pdf` | `a0f599ca99521db86f8cdae55c030043f2ca5a5ba37ca08eb15467d26ff78c93.txt` |

With the Python environments configured above, run the full check and build the task pack in fresh directories.

```bash
python scripts/references/download_references.py --mode frozen --cache ../reference-cache --supplied ../authorized-files --output ../verified-full --require-complete
python scripts/prepare_benchmark.py --source ../verified-full/references --output ../private-pack-full
python evaluator/scripts/check_task_bank.py ../private-pack-full/current.toml
```

## Inspect and use the output

`report.json` lists verified inputs, task IDs ready to run and blocked tasks. Only final texts matching the registered SHA-256 appear in `references/`. In release testing, TeX alone covered 44 tasks. All public downloads together reproduced 57 of 59 texts, covering 50 tasks. Supplying the two matching PDFs completed all 52 tasks. Use [partial preparation](../../benchmark/README.md#prepare-a-private-task-pack) to build a runnable pack with the available inputs.

By default, a successful download and conversion can leave known unavailable inputs listed in the report. Exit code 1 signals a fetch, cache or conversion error. Add `--require-complete` to exit with code 2 whenever any registered text is missing. Never assign a zero to a task omitted for lack of source material.
