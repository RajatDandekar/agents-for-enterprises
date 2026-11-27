# -*- coding: utf-8 -*-
"""Helpers shared by the two capstone decks. Code on the slides is read from the real files in capstone/."""
import difflib
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[3]
CAP = ROOT / "capstone"
STEP = '<span class="step" style="display:none"></span>'
GHB = "https://github.com/RajatDandekar/agents-for-enterprises/blob/main/capstone/"
KW = r"\b(def|class|return|if|elif|else|for|while|in|not|and|or|is|import|from|as|try|except|finally|with|yield|raise|break|continue|pass|lambda|None|True|False)\b"


def K(path, f=""):
    return f'<span data-l6="{path}"' + (f' data-f="{f}"' if f else "") + "></span>"


def colour(line: str) -> str:
    """Very small Python colouring: comments, strings, keywords, def names."""
    code, sep, comment = line, "", ""
    m = re.search(r"(?<![\"'])\s#\s.*$|^\s*#.*$", line)
    if m and line[:m.start()].count('"') % 2 == 0 and line[:m.start()].count("'") % 2 == 0:
        code, comment = line[:m.start()], line[m.start():]
    out, pos = [], 0
    for s in re.finditer(r'(f?r?"(?:[^"\\]|\\.)*"|f?r?\'(?:[^\'\\]|\\.)*\')', code):
        out.append(("c", code[pos:s.start()]))
        out.append(("s", s.group(0)))
        pos = s.end()
    out.append(("c", code[pos:]))
    text = ""
    for kind, part in out:
        part = html.escape(part, quote=False)
        if kind == "s":
            text += f'<span class="s">{part}</span>'
        else:
            part = re.sub(KW, r'<span class="k">\1</span>', part)
            part = re.sub(r'(<span class="k">(?:def|class)</span> )(\w+)', r'\1<span class="f">\2</span>', part)
            text += part
    return text + (f'<span class="c">{html.escape(comment, quote=False)}</span>' if comment else "")


def lines_of(name: str) -> list[str]:
    return (CAP / name).read_text().splitlines()


def find(lines, marker, start=0):
    for i in range(start, len(lines)):
        if marker in lines[i]:
            return i
    raise KeyError(marker)


def code(name, first, last, style, hl=(), size="", label=None, dedent=0, cut=None):
    """A dark code block with real lines of capstone/<name>, from the line holding `first` to the line holding `last`.
    hl: substrings; a line containing one is highlighted. cut: max characters per line."""
    ls = lines_of(name)
    a = find(ls, first)
    b = find(ls, last, a) if last else len(ls) - 1
    body = []
    for line in ls[a:b + 1]:
        line = line[dedent:] if line[:dedent].strip() == "" else line
        if cut and len(line) > cut:
            line = line[:cut - 1] + "…"
        c = colour(line)
        body.append(f'<span class="h">{c}</span>' if any(h in line for h in hl) else c)
    tag = label or f"{name} · lines {a + 1} to {b + 1}"
    return f'<div class="code cap {size}" style="{style}"><span class="t">{tag}</span>' + "\n".join(body) + "</div>"


def diff(old, new, style, size="", keep=None, cut=None, context=0):
    """What changed between two step files: added lines green, removed lines struck out. keep: only hunks touching a line
    that contains one of these substrings."""
    a, b = lines_of(old), lines_of(new)
    a, b = a[find(a, "import "):], b[find(b, "import "):]          # the docstrings on top differ by design: skip them
    rows = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        block = [("-", l) for l in a[i1:i2]] + [("+", l) for l in b[j1:j2]]
        if keep and not any(any(k in l for k in keep) for _, l in block):
            continue
        if rows:
            rows.append(("…", ""))
        if context and j1 > 0:
            rows += [(" ", l) for l in b[max(0, j1 - context):j1]]
        rows += block
    while rows and rows[0][0] == "…":
        rows.pop(0)
    out = []
    for sign, line in rows:
        if sign == "…":
            out.append('<span class="x">    ⋮</span>')
            continue
        if line.strip().startswith('"""') or (sign == "-" and not line.strip()):
            continue
        if cut and len(line) > cut:
            line = line[:cut - 1] + "…"
        c = colour(line)
        out.append(f'<span class="a">+ {c}</span>' if sign == "+" else f'<span class="x">- {html.escape(line, quote=False)}</span>' if sign == "-" else f'  {c}')
    return f'<div class="code cap {size}" style="{style}"><span class="t">{old} → {new} · what changed</span>' + "\n".join(out) + "</div>"


def shot(name, style, crop=None, label="", cls=""):
    c = f' data-crop="{crop}"' if crop else ""
    return f'<div class="fig {cls}" data-fig="shot" data-src="figs/vscode/{name}.png"{c} data-label="{html.escape(label)}" style="{style}"></div>'


def task(label, style, note=""):
    """The VS Code task to run for this slide (Terminal → Run Task)."""
    return (f'<div class="cap-task" style="{style}"><span class="k">VS Code · Terminal → Run Task</span>{html.escape(label)}'
            + (f'<small>{note}</small>' if note else "") + '</div>')


def top(title, sub, size=46):
    return f'<div class="lec-top" style="top:84px"><h2 style="font-size:{size}px">{title}</h2><p class="sub" style="font-size:20px">{sub}</p></div>'


def slide(plate, *parts):
    return f'<section class="slide" data-plate="{plate}">\n  ' + "\n  ".join(parts) + "\n</section>"


def divider(num, kicker, recall_head, recall, title):
    return f'''<section class="slide part" data-plain="1" data-num="{num}">
  <div class="center"><span class="num">{kicker}</span>
    <div class="recall"><b>{recall_head}</b>{recall}</div>
    <h1 class="q2">{title}</h1></div>
</section>'''


def cards(style, *items, size=18.5):
    """A column of cards. An item is html, or (html, classes)."""
    out = []
    for it in items:
        text, cls = (it, "") if isinstance(it, str) else it
        out.append(f'<div class="card {cls}" style="font-size:{size}px">{text}</div>')
    return f'<div class="side" style="{style}">' + "".join(out) + "</div>"
