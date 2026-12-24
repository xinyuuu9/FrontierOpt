# Rebuilding the registered references

The [manifest](manifest.json) covers only the 45 published judge specifications. Each record identifies its public problem IDs, original URLs, source file hashes and target text hash. Numeric recipe IDs are internal to the converter. They are independent of question numbers.

Download only materials you are entitled to access. Each source retains its own terms. Keep downloaded documents and extracted text outside the repository. This tool makes HTTPS GET requests to the listed public sources. It never submits proofs, local documents or model requests. It does not execute LaTeX or unpack archives to disk.

## Quick start

Use Python 3.11 or newer and `curl`. Run from the repository root. To fetch only the 43 versioned TeX archives and build all texts that can be reproduced from TeX alone, use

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
| TeX-derived documents and excerpts | 41 | Restore versioned arXiv sources and apply the pinned assembly rules. |
| Q08 HTML-derived texts | 3 | Preserve original mathematical alt text and whitespace. TeX is available for reading. |
| Proceedings and journal texts for Q12, Q26, Q30 and Q46 | 4 | Extract the proceedings or journal PDFs. TeX preprints are available separately. |
| Q27 journal text | 1 | Supply an authorized matching file. The [public reading copy](https://www.tau.ac.il/~becka/FISTA.pdf) differs from the registered file. |

The 49 texts have 73 uses. Some papers support multiple tasks or yield more than one designated excerpt. The TeX-only mode does not replace historical HTML or PDF inputs with another representation. A match certifies the bytes used by the evaluator. It cannot guarantee that a new model judgment will agree with a previous one.

### Q27

Use `--supplied /path/to/authorized-files` with either the frozen UTF-8 text named `a0f599ca99521db86f8cdae55c030043f2ca5a5ba37ca08eb15467d26ff78c93.txt` or the registered PDF named `7266cad4e4e4939842c96fca1546b613d89dc93527dfb7e353d0757182d339fe.pdf`. The tool also accepts other matching text files named by SHA-256. Supplied files are read locally. No file with a different hash is accepted as a substitute.

## Inspect and use the output

`report.json` lists verified inputs, task IDs ready to run and blocked tasks. Only final texts matching the registered SHA-256 appear in `references/`. In release testing, public downloads reproduced 48/49 texts and covered 44/45 tasks. The [preparation command](../../benchmark/README.md#prepare-a-private-task-pack) makes a separate runnable pack from these files.

By default, a successful download and conversion can leave known unavailable inputs listed in the report. Exit code 1 signals a fetch, cache or conversion error. Add `--require-complete` to exit with code 2 whenever any registered text is missing. Never assign a zero to a task omitted for lack of source material.
