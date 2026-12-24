"""Rebuild the exact registered text. Raw sources are already hash checked."""

import re
import subprocess
import tarfile
import os
import sys
from pathlib import PurePosixPath

if __name__ != "__main__":
    import tex_rules as tr


def unpack(path):
    files = {}
    budget = 48_000_000
    with tarfile.open(path) as tf:
        for m in tf:
            if not m.isfile() or not m.name.lower().endswith(
                (".tex", ".bbl", "00readme.json")
            ):
                continue
            name = PurePosixPath(m.name)
            if name.is_absolute() or ".." in name.parts or str(name) in files:
                raise ValueError("invalid archive path")
            budget -= m.size
            if budget < 0:
                raise ValueError("oversize")
            files[str(name)] = tf.extractfile(m).read()
    return files


def blocks(names, resources):
    return "".join(
        f"\nSOURCE FILE: {name}\nSHA256: {tr.sha(content)}\n\n"
        + content.decode().replace("\r\n", "\n")
        + "\n"
        for name, content in zip(names, resources, strict=True)
    ).encode()


def extra(n, raw):
    main = "EXTRA_submitted_R1" if n == 27 else "Linear_convergence_v2"
    text = raw[main + ".tex"].decode()
    if n == 28:
        text = text.replace(r"\input{macros}", raw["macros.tex"].decode())
    return tr.published_tex(
        re.sub(
            r"(?m)^\\bibliography\{[^}]+\}\s*$",
            lambda _: raw[main + ".bbl"].decode(),
            text,
        )
    )


def tex_text(a, paths):
    n = a["number"]
    if n == 29:
        return "\n".join(
            label + extra(j, unpack(p))
            for j, p, label in zip([27, 28], paths, a["headings"], strict=True)
        ).encode()
    p = paths[0]
    raw = unpack(p)
    if "member" in a:
        return raw[a["member"]]
    if a.get("assemble"):
        return tr.assemble(p.name.removeprefix("src-"), raw)

    def read(k):
        return raw[k].decode()

    if n == 12:
        return "".join(
            "===== " + k + " =====\n" + read(k).replace("\r\n", "\n") + "\n"
            for k in ("main.tex", "appendix.tex", "cmd.tex")
        ).encode()
    if n in (27, 28):
        return extra(n, raw).encode()
    if n in (31, 32, 33, 38):
        return getattr(tr, f"excerpt{n}")(raw)
    if n == 30:
        t = (
            read("suda_arxiv_v2.tex")
            .replace(r"\input{defs_sulaiman}", read("defs_sulaiman.tex"))
            .replace(r"\bibliography{myref}", read("suda_arxiv_v2.bbl"))
        )
    elif n == 34:
        t = (
            read("main.tex")
            .replace(r"\input{math_commands.tex}", read("math_commands.tex"))
            .replace(r"\bibliography{iclr2024_conference}", read("main.bbl"))
        )
    elif n == 39:
        t = read("main.tex").replace(r"\bibliography{main}", read("main.bbl"))
    else:
        raise ValueError("unsupported TeX edition")
    return tr.published_lines(t).encode()


def pdf_text(a, paths):
    n = a["number"]
    if n in (7, 9):
        # The 2020 and 2017 proceedings layouts use a different parser revision.
        helper = __file__
        python = os.environ.get("FRONTIEROPT_LEGACY_PYTHON", sys.executable)
        return blocks(
            a["names"],
            [
                subprocess.check_output(
                    [python, "-I", helper, "layout", str(n), str(p)], timeout=120
                )
                for p in paths
            ],
        )
    if n in (52, 53, 55):
        import pypdf

        if pypdf.__version__ != "6.21.4":
            raise ValueError("Use pypdf 6.21.4")
        from pypdf import PdfReader

        pdf = PdfReader(paths[0])
        return re.sub(
            r"\n{4,}", "\n\n\n", "\n\f\n".join(p.extract_text() for p in pdf.pages)
        ).encode()
    raise ValueError("no verified PDF conversion")


def reconstruct(a, paths):
    if not paths:
        raise ValueError("requires an authorized copy")
    if paths[0].name.startswith("src-"):
        return tex_text(a, paths)
    if paths[0].name.startswith("html-"):
        from html_rules import legacy_html

        return legacy_html(a, paths[0].read_bytes())
    return pdf_text(a, paths)


if __name__ == "__main__":
    import logging
    import pypdf

    logging.getLogger("pypdf").setLevel(logging.ERROR)
    _, command, number, path = sys.argv
    if command != "layout" or number not in ("7", "9") or pypdf.__version__ != "6.12.0":
        raise SystemExit(
            "Use pypdf 6.12.0 for these proceedings. Set FRONTIEROPT_LEGACY_PYTHON."
        )
    sep = "\n\n" if number == "7" else "\n"
    pdf = pypdf.PdfReader(path)
    sys.stdout.buffer.write(
        sep.join(
            f"===== PDF PAGE {i} =====\n" + p.extract_text(extraction_mode="layout")
            for i, p in enumerate(pdf.pages, 1)
        ).encode()
    )
