#!/usr/bin/env python3
"""Az órai anyagok (diasorok és önellenőrző tesztek) előállítása a tankönyv forrásából.

Használat a tároló gyökeréből:

    python oktatas/generator/keszit.py teszt            # a kérdésbankokból a HTML-tesztek és az áttekintő oldal
    python oktatas/generator/keszit.py diasor           # minden fejezet diasora (oktatas/diasorok/*.pptx)
    python oktatas/generator/keszit.py diasor 3 7       # csak a 3. és a 7. fejezeté
    python oktatas/generator/keszit.py kivonat 5        # a 5. fejezet szakaszainak kivonata (kérdésíráshoz)

A diasorokhoz Pandoc, python-pptx, Pillow, segno, lxml, PyYAML, valamint a képletek
tartalék képeihez XeLaTeX és pdftoppm szükséges; a tesztekhez elég a Python.
"""
import sys
from pathlib import Path

GEN = Path(__file__).resolve().parent
GYOKER = GEN.parents[1]
sys.path.insert(0, str(GEN))


def main(argv):
    if not argv or argv[0] not in ("teszt", "diasor", "kivonat"):
        print(__doc__)
        return 1
    parancs, tobbi = argv[0], argv[1:]
    if parancs == "teszt":
        from oktatas.teszt import fo
        return fo(["--gyoker", str(GYOKER)] + tobbi)
    if parancs == "diasor":
        from oktatas.diasor import fo
        ki = [] if "--ki" in tobbi else ["--ki", str(GYOKER / "oktatas" / "diasorok")]
        return fo(tobbi + ["--gyoker", str(GYOKER)] + ki)
    import runpy
    sys.argv = ["kivonat", str(GYOKER)] + tobbi
    runpy.run_module("oktatas.kivonat", run_name="__main__")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) or 0)
