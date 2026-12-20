"""A könyv nyitóoldalának (index.html) fejlécébe beírja a Google Scholar citation_* metaadatait.

A Quarto projekt post-render lépése futtatja. Csak a nyitóoldalt módosítja, mert a Scholar
egy művet egy oldalhoz köt; a metaadatok forrása az assets/scholar-meta.html fájl.
"""
import os
from pathlib import Path

gyoker = Path(__file__).resolve().parent.parent
kimenet = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", gyoker / "_book"))
oldal = kimenet / "index.html"
blokk = (gyoker / "assets" / "scholar-meta.html").read_text(encoding="utf-8")
if oldal.exists():
    s = oldal.read_text(encoding="utf-8")
    if "citation_title" not in s:
        s = s.replace("</head>", blokk + "\n</head>", 1)
        oldal.write_text(s, encoding="utf-8")
