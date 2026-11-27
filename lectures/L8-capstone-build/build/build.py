# -*- coding: utf-8 -*-
"""Build the two capstone decks from lecA.py and lecB.py.

    python3 lectures/L8-capstone-build/build/gen_figdata.py     # numbers, from capstone/runs
    python3 lectures/L8-capstone-build/build/build.py           # the two decks

Writes lectures/L8-capstone-build/index.html and lectures/L9-capstone-trust/index.html, and copies the shared
styles, figure code and VS Code screenshots (capstone/shots) into both folders."""
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import lecA  # noqa: E402
import lecB  # noqa: E402

VER = "20261127d"
DECKS = [(ROOT / "lectures" / "L8-capstone-build", "Lecture 8 · Build It From a Blank File", lecA.A),
         (ROOT / "lectures" / "L9-capstone-trust", "Lecture 9 · Make It Trustworthy", lecB.B)]

HEAD = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Google+Sans+Flex:opsz,wght@6..144,300..700&family=Google+Sans+Code:wght@300..700&family=IBM+Plex+Mono:wght@400;500;600&display=swap">
<link rel="stylesheet" href="../../engine/plates.css">
<link rel="stylesheet" href="l6.css?v=%s">
<link rel="stylesheet" href="cap.css?v=%s">
</head>
<body>
<div class="deck" id="deck">
'''
TAIL = '''
</div>
<script src="figdata.js?v=%s"></script>
<script src="l6figs.js?v=%s"></script>
<script src="capfigs.js?v=%s"></script>
<script>
(() => { let q = 0; document.querySelectorAll('.qnum').forEach((e) => { e.textContent = String(++q); }); if (window.FIGS && FIGS._fill) FIGS._fill(); })();
</script>
<script src="../../engine/plates.js"></script>
<script>/* the presenter's pre-class reminder on the title slide: gone on the first click, key or touch */
(() => { const n = document.getElementById('pnote'); if (!n) return;
  const hide = () => { n.remove(); ['keydown', 'click', 'touchstart'].forEach((e) => removeEventListener(e, hide, true)); };
  ['keydown', 'click', 'touchstart'].forEach((e) => addEventListener(e, hide, true)); })();</script>
</body>
</html>
''' % (VER, VER, VER)

src = DECKS[0][0]
shots = sorted((ROOT / "capstone" / "shots").glob("*.png"))
for deck, title, slides in DECKS:
    (deck / "figs" / "vscode").mkdir(parents=True, exist_ok=True)
    for f in ("l6.css", "l6figs.js", "capfigs.js", "cap.css"):
        if deck != src:
            shutil.copy(src / f, deck / f)
    html = "".join(f"<!-- #{i} -->\n{s.strip()}\n" for i, s in enumerate(slides, 1))
    used = set(re.findall(r'data-src="figs/vscode/([^"]+)\.png"', html))
    for p in shots:
        if p.stem in used:
            shutil.copy(p, deck / "figs" / "vscode" / p.name)
    (deck / "index.html").write_text(HEAD % (title, VER, VER) + html + TAIL)
    have = {p.stem for p in (deck / "figs" / "vscode").glob("*.png")}
    plates = [re.search(r'data-plate="([^"]*)"', s) for s in slides]
    (deck / "slides.txt").write_text("".join(f"{i:>3}  {(p.group(1) if p else 'title / divider / question')}\n" for i, p in enumerate(plates, 1)))
    print(f"{deck.name}: {len(slides)} slides · screenshots used {len(used)}, still to capture: {sorted(used - have) or 'none'}")
