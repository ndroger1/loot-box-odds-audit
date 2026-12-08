"""Build site/explainer.html from drafts/07_explainer.md.

The Markdown file is the single source for the explainer: the Word draft
(drafts/build_docx.py) and this web page are both built from it.
Run from the repository root:  python site/build_explainer.py
"""
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "drafts" / "07_explainer.md"
OUT = ROOT / "site" / "explainer.html"

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>What are the odds? A guide to loot boxes for players and parents</title>
  <meta name="description" content="A plain-language guide to loot boxes and their odds for parents and young players.">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header>
    <h1>What are the odds?</h1>
    <p class="lede">A guide to loot boxes for players and parents.</p>
    <nav><a href="index.html">Back to results</a></nav>
  </header>
  <main class="prose">
    <!-- Built by site/build_explainer.py from drafts/07_explainer.md. Edit the Markdown, not this file. -->
{body}
  </main>
</body>
</html>
"""


def build() -> Path:
    text = SRC.read_text(encoding="utf-8")
    # Drop the appendix heading and the horizontal rule after the intro note;
    # the page header already carries the title.
    lines = text.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    text = "\n".join(l for l in lines if l.strip() != "---")
    body = markdown.markdown(text, extensions=["tables"], output_format="html")
    body = body.replace(' href="http', ' rel="noopener" href="http')
    OUT.write_text(PAGE.format(body=body), encoding="utf-8")
    return OUT


if __name__ == "__main__":
    print(build())
