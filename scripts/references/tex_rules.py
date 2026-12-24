"""Pure, edition-specific TeX reconstruction. No TeX engine or archive extraction."""

from collections import Counter
from pathlib import PurePosixPath
import hashlib
import json
import re

EMPTY_CLOSERS = {"1912.03194v1": ("comment",)}
BRANCH = re.compile(r"\\(iffalse|iftrue|ifnum|ifdim|ifx|ifdefined|ifcase|if|else|fi)\b")
DISABLED = re.compile(r"\\iffalse\b|\\iftrue\b")
DRAFT = re.compile(r"\\begin\s*\{comment\}.*?\\end\s*\{comment\}", re.S)
END = re.compile(r"\\end\s*\{document\}")
DOC = re.compile(r"\\documentclass\b")
CALL = re.compile(
    r"\\(?P<kind>input|include|subfile|subimport|import)\b\s*(?:\{(?P<arg>[^{}]+)\}|(?P<bare>[^{}\s%]+))(?:\s*\{(?P<imported>[^{}]+)\})?"
)
HEADER = re.compile(
    r"\\begin\{tcbverbatimwrite\}\{([^{}]+)\}(.*?)\\end\{tcbverbatimwrite\}", re.S
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def strip_comments(s, stats):
    result = []
    for line in s.splitlines(keepends=True):
        for match in re.finditer("%", line):
            pos = match.start()
            left = line[:pos]
            slash_count = len(left) - len(left.rstrip("\\"))
            if slash_count % 2:
                continue
            stats["line_comments"] += 1
            # Blank control comments preserve TeX's line-ending/word spacing, without any draft text.
            line = (left + "%\n") if left.strip() else ""
            break
        result.append(line)
    return "".join(result)


def literal_branches(s, stats):
    while m := DISABLED.search(s):
        depth = 1
        alternate = None
        for node in BRANCH.finditer(s, m.end()):
            if node[1] == "fi":
                depth -= 1
            elif node[1] == "else":
                if depth == 1:
                    alternate = node
            else:
                depth += 1
            if depth == 0:
                break
        else:
            raise ValueError("Unclosed literal conditional")
        yes = m.group() == "\\iftrue"
        if yes:
            active = s[m.end() : alternate.start() if alternate else node.start()]
        else:
            active = s[alternate.end() : node.start()] if alternate else ""
        s = s[: m.start()] + active + s[node.end() :]
        stats["literal_conditional_branches"] += 1
    return s


def remove_empty_calls(s, edition, stats):
    for name in EMPTY_CLOSERS.get(edition, ()):
        call = re.compile(r"\\" + name + r"\s*\{")
        n = 0
        result = []
        for m in call.finditer(s):
            if m.start() < n:
                continue
            j = m.end()
            depth = 1
            while depth and j < len(s):
                if s[j] == "\\":
                    j += 2
                    continue
                if s[j] == "{":
                    depth += 1
                if s[j] == "}":
                    depth -= 1
                j += 1
            assert depth == 0, (edition, name)
            result.append(s[n : m.start()])
            n = j
            stats["inactive_macro_calls"] += 1
        result.append(s[n:])
        s = "".join(result)
    return s


def assemble(edition, binary):
    stats = Counter()
    generated = {}
    visited = []
    edges = []
    discarded = []
    texts = {
        p: b.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
        for p, b in binary.items()
        if p.lower().endswith(".tex")
    }
    official = json.loads(binary.get("00README.json", b"{}"))
    named = [
        p["filename"]
        for p in official.get("sources", [])
        if p.get("usage") == "toplevel"
    ]
    roots = [k for k, v in texts.items() if DOC.search(strip_comments(v, Counter()))]
    assert len(roots) == 1 and (not named or named == roots), (edition, named, roots)
    main = roots[0]

    def expand(path, stack):
        assert path not in stack, (edition, path, stack)
        visited.append(path)
        s = strip_comments(texts[path] if path in texts else generated[path], stats)
        s, n = DRAFT.subn("", s)
        stats["comment_environments"] += n
        s = literal_branches(s, stats)
        s = remove_empty_calls(s, edition, stats)
        if m := END.search(s):
            assert path == main, (edition, "unexpected child document end", path)
            if s[m.end() :].strip():
                discarded.append({"file": path, "characters": len(s[m.end() :])})
            s = s[: m.end()] + "\n"

        def store_generated(m):
            generated[m[1]] = m[2]
            return ""

        s = HEADER.sub(store_generated, s)
        # Read input, include, subfile, and the two-argument import commands without
        # consuming a following brace group of a different macro.
        chunks = []
        i = 0
        while m := CALL.search(s, i):
            kind = m["kind"]
            p = m["arg"] or m["bare"]
            pos = (
                m.start("imported") - 1
                if m["imported"] and kind not in ("import", "subimport")
                else m.end()
            )
            if kind in ("import", "subimport"):
                assert m["imported"]
                p = str(PurePosixPath(p) / m["imported"])
            candidates = [str(PurePosixPath(path).parent / p), p]
            if not p.lower().endswith(".tex"):
                candidates = [
                    suff for name in candidates for suff in (name + ".tex", name)
                ]
            chosen = next((c for c in candidates if c in texts or c in generated), None)
            assert chosen, (edition, path, kind, p)
            edges.append({"from": path, "command": kind, "to": chosen})
            chunks += [s[i : m.start()], "\n", expand(chosen, stack + (path,)), "\n"]
            i = pos
        return "".join(chunks) + s[i:]

    joined = expand(main, ())
    not_included = sorted(set(texts) - set(visited))
    assert not not_included, (edition, "untracked TeX components", not_included)
    assert (
        END.search(joined)
        and len(END.findall(joined)) == 1
        and not joined[END.search(joined).end() :].strip()
    ), edition
    assert (
        not CALL.search(joined)
        and not DRAFT.search(joined)
        and not DISABLED.search(joined)
    )
    return joined.encode()


def published_tex(text):
    # Drop unprinted comments. In particular, Li–Yan has an inactive journal
    # template containing sample theorems. It must not enter the reference set.
    visible = []
    in_template = False
    for line in text.splitlines():
        line = re.sub(r"(?<!\\)%.*", "", line).rstrip()
        if line.strip() == r"\iffalse":
            assert not in_template
            in_template = True
        elif in_template:
            if line.strip() == r"\fi":
                in_template = False
        elif line or (visible and visible[-1]):
            visible.append(line)
    assert not in_template
    return "\n".join(visible).strip() + "\n"


def published_lines(text):
    lines = (re.sub(r"(?<!\\)%.*", "", line).rstrip() for line in text.splitlines())
    return "\n".join(line for line in lines if line) + "\n"


def excerpt31(raw):
    lines = raw["suda_arxiv_v2.tex"].decode().splitlines()
    defs = raw["defs_sulaiman.tex"]
    spans = [
        (297, 316, "UDA initialization and notation"),
        (367, 428, "SUDA and the problem assumptions"),
        (441, 675, "Disagreement coordinates and stability"),
        (684, 704, "Theorem 1 through (35) and its definitions"),
        (1516, 1813, "Preliminary estimates and the proof of (35)"),
    ]
    parts = [
        "Alghunaim and Yuan, arXiv:2110.09993v2. Designated result: Theorem 1, equation (35).",
        "Source notation: defs_sulaiman.tex",
        published_lines(defs.decode()),
    ]
    for start, end, label in spans:
        parts.extend(
            [
                f"{label} | suda_arxiv_v2.tex, original lines {start}-{end}",
                published_lines("\n".join(lines[start - 1 : end])),
            ]
        )
    return "\n".join(parts).encode()


def excerpt32(raw):
    lines = raw["suda_arxiv_v2.tex"].decode().splitlines()
    defs = raw["defs_sulaiman.tex"]
    spans = [
        (297, 324, "UDA initialization, network and notation"),
        (367, 437, "SUDA iteration, oracle and PL assumptions"),
        (441, 661, "Disagreement coordinates and stability"),
        (700, 704, "Network and initialization definitions referenced by Theorem 2"),
        (801, 828, "Theorem 2, equations (39) and (40)"),
        (1516, 1710, "Initialization, descent and consensus estimates"),
        (1815, 2085, "Appendix C.3: proof of Theorem 2"),
    ]
    parts = [
        "Alghunaim and Yuan, arXiv:2110.09993v2. Designated result: Theorem 2, equation (40), under (39).",
        "Original source notation follows. Rubric §2 gives the proof-supported mean-square initialization and the explicit noise bound derived from the two-dimensional recursion.",
        "Source notation: defs_sulaiman.tex",
        published_lines(defs.decode()),
    ]
    for start, end, label in spans:
        parts.extend(
            [
                f"{label} | suda_arxiv_v2.tex, original lines {start}-{end}",
                published_lines("\n".join(lines[start - 1 : end])),
            ]
        )
    return "\n".join(parts).encode()


def excerpt33(raw):
    lines = raw["main.tex"].decode().splitlines()
    definitions = raw["math_commands.tex"]
    parts = [
        "Cheng, Huang, Wu and Yuan, arXiv:2306.16504v3. Fixed strength comparison: full-participation FedAvg-M.",
        "The original text below preserves the omitted cap in PDF equation (5). "
        "The approved rubric uses the absolute constant c, which appears in the original TeX comments at lines 399 and 906.",
        "Notation | math_commands.tex",
        published_lines(definitions.decode()),
    ]
    for start, end, label in (
        (49, 74, "Manuscript definitions and notation"),
        (316, 341, "Objectives and Assumptions 1–3"),
        (348, 414, "Algorithm 1, direction update, communication, Theorem 1"),
        (425, 426, "Local stepsize across horizons"),
        (694, 746, "Appendix A: definitions and common proof tools"),
        (773, 958, "Appendix B.1: Theorem 11, PDF equation (5) and proof"),
    ):
        parts.extend(
            [
                f"{label} | root main.tex, original lines {start}–{end}",
                published_lines("\n".join(lines[start - 1 : end])),
            ]
        )
    return "\n".join(parts).encode()


def excerpt38(raw):
    lines = raw["main.tex"].decode().splitlines()
    sections = [
        "He et al. | arXiv:2410.11289v2 | GoLore with momentum SGD and momentum projection",
        "Source spans refer to main.tex in the archived v2 source distribution.",
    ]
    for first, last, label in [
        (7, 133, "Notation"),
        (456, 493, "Stiefel matrices and Assumptions 1–3"),
        (662, 689, "Uniform draws and Theorem 8"),
        (1093, 1118, "Projection with a fresh random basis"),
        (1672, 1713, "Algorithm 5"),
        (1715, 1845, "Momentum contraction and error including reused bases"),
        (
            1847,
            1896,
            "Theorem 14, (72)–(73), Corollary 15 and the partial-period proof",
        ),
    ]:
        sections.extend(
            [
                f"{label} | original main.tex lines {first}–{last}",
                published_lines("\n".join(lines[first - 1 : last])),
            ]
        )
    return "\n".join(sections).encode()
