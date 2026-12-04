"""Kiemelt egyenletek natív PowerPoint-képletként (OMML) és képi tartalékkal.

A szerkezet a Microsoft [MS-ODRAWXML] szerinti mc:AlternateContent: a Choice ágban a natív
a14:m/m:oMath képlet (PowerPointban szerkeszthető), a Fallback ágban ugyanannak a képletnek a
képe a nem OMML-képes megjelenítőknek (LibreOffice, régebbi nézők). Az OMML-t a Pandoc
PPTX-írója, a képi tartalékot XeLaTeX állítja elő, fejezetenként egyetlen futással.
"""
from __future__ import annotations

import copy
import hashlib
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

from lxml import etree
from pptx.util import Inches

from .forras import pandoc_bin

P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
A14 = "http://schemas.microsoft.com/office/drawing/2010/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
MC = "http://schemas.openxmlformats.org/markup-compatibility/2006"
NS = {"p": P, "a": A, "a14": A14, "m": M, "mc": MC}


def q(ns, local):
    return "{%s}%s" % (NS[ns], local)


def tisztit(tex: str) -> str:
    """A könyv képleteiben előforduló, a Pandoc/OMML számára fölösleges jelölések."""
    tex = re.sub(r"\\label\{[^}]*\}|\\tag\{[^}]*\}|\\nonumber|\\notag", "", tex)
    tex = tex.replace("\\begin{equation}", "").replace("\\end{equation}", "")
    tex = tex.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    return tex.strip()


def omml_elemek(kepletek: list[str]) -> list:
    """LaTeX-képletek -> a14:m elemek (sorrendhelyesen), egyetlen Pandoc-futással."""
    if not kepletek:
        return []
    md = []
    for i, t in enumerate(kepletek):
        md.append(f"# K{i}\n\n$$\n{tisztit(t)}\n$$\n")
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "k.md"; dst = Path(d) / "k.pptx"
        src.write_text("\n".join(md), encoding="utf-8")
        subprocess.run(pandoc_bin() + [str(src), "-o", str(dst)], check=True, capture_output=True)
        z = zipfile.ZipFile(dst)
        nevek = sorted((n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                       key=lambda n: int(re.search(r"(\d+)", n.split("/")[-1]).group(1)))
        out = {}
        for n in nevek:
            root = etree.fromstring(z.read(n))
            cim = "".join(root.xpath(".//a:t/text()", namespaces=NS)[:1])
            m = re.match(r"K(\d+)", cim or "")
            el = root.xpath(".//a14:m", namespaces=NS)
            if m and el:
                out[int(m.group(1))] = copy.deepcopy(el[0])
    return [out.get(i) for i in range(len(kepletek))]


LATEX_FEJ = r"""\documentclass[border=4pt,multi=ekv]{standalone}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\definecolor{peKek}{HTML}{1E3F5E}
\newenvironment{ekv}{\color{peKek}$\displaystyle}{$}
\providecommand{\argmax}{\operatorname*{arg\,max}}
\providecommand{\argmin}{\operatorname*{arg\,min}}
\providecommand{\E}{\mathbb{E}}
\providecommand{\Var}{\operatorname{Var}}
\providecommand{\Cov}{\operatorname{Cov}}
\providecommand{\R}{\mathbb{R}}
\providecommand{\diag}{\operatorname{diag}}
\providecommand{\sgn}{\operatorname{sgn}}
\begin{document}
"""


def tartalek_kepek(kepletek: list[str], cache: Path, dpi: int = 300) -> list:
    """LaTeX-képletek -> PNG-képek (tartalék), XeLaTeX-hel; hibás képletnél None."""
    cache.mkdir(parents=True, exist_ok=True)
    utak, hianyzo = [], []
    for t in kepletek:
        h = hashlib.sha1(("v2" + tisztit(t)).encode()).hexdigest()[:16]
        p = cache / f"ekv-{h}.png"
        utak.append(p)
        if not p.exists():
            hianyzo.append((t, p))
    if hianyzo:
        _fordit(hianyzo, dpi)
    return [p if p.exists() else None for p in utak]


def _fordit(tetelek, dpi):
    with tempfile.TemporaryDirectory() as d:
        dd = Path(d)
        test = LATEX_FEJ + "".join("\\begin{ekv}%s\\end{ekv}\n" % tisztit(t).replace("\n", " ") for t, _ in tetelek) + "\\end{document}\n"
        (dd / "k.tex").write_text(test, encoding="utf-8")
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "k.tex"], cwd=dd,
                           capture_output=True, text=True)
        if r.returncode != 0 and len(tetelek) > 1:
            # egyenként, hogy a hibás képlet ne vigye el a többit
            for t in tetelek:
                _fordit([t], dpi)
            return
        if r.returncode != 0:
            return
        subprocess.run(["pdftoppm", "-r", str(dpi), "-png", "k.pdf", "o"], cwd=dd, check=True)
        lapok = sorted(dd.glob("o-*.png"), key=lambda x: int(re.search(r"-(\d+)\.png$", x.name).group(1)))
        for (t, cel), lap in zip(tetelek, lapok):
            cel.write_bytes(lap.read_bytes())


def beilleszt(slide, math_el, kep: Path | None, box, meret_pt: int = 26, nev: str = "képlet"):
    """Natív OMML-alakzat + képi tartalék mc:AlternateContent szerkezetben.

    box: (x, y, w, h) hüvelykben; a tartalékkép a dobozba arányosan, középre kerül.
    """
    x, y, w, h = box
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    shape.name = "OMML / " + nev
    choice_shape = shape._element
    tf = shape.text_frame
    tf.clear()
    body = choice_shape.find(q("p", "txBody"))
    bpr = body.find(q("a", "bodyPr"))
    bpr.set("anchor", "ctr"); bpr.set("wrap", "square")
    for ch in list(bpr):
        bpr.remove(ch)
    etree.SubElement(bpr, q("a", "normAutofit"))
    ap = body.find(q("a", "p"))
    ppr = etree.Element(q("a", "pPr")); ppr.set("algn", "ctr")
    dr = etree.SubElement(ppr, q("a", "defRPr")); dr.set("sz", str(meret_pt * 100))
    sf = etree.SubElement(dr, q("a", "solidFill")); etree.SubElement(sf, q("a", "srgbClr")).set("val", "1E3F5E")
    etree.SubElement(dr, q("a", "latin")).set("typeface", "Cambria Math")
    ap.insert(0, ppr)
    if math_el is not None:
        ap.append(copy.deepcopy(math_el))
    if kep is None:
        return shape
    from PIL import Image
    with Image.open(kep) as im:
        iw, ih = im.size
    # a kép 300 dpi-s; a képlet természetes mérete meret_pt-hez skálázva, de a dobozba szorítva
    skala = meret_pt / 11.0  # LaTeX alap 10 pt + tartalék
    fw, fh = iw / 300 * skala, ih / 300 * skala
    k = min(1.0, w / fw, h / fh)
    fw, fh = fw * k, fh * k
    fx, fy = x + (w - fw) / 2, y + (h - fh) / 2
    pic = slide.shapes.add_picture(str(kep), Inches(fx), Inches(fy), Inches(fw), Inches(fh))
    fb = copy.deepcopy(pic._element)
    slide.shapes._spTree.remove(pic._element)
    fsp = etree.Element(q("p", "sp"))
    nv = etree.SubElement(fsp, q("p", "nvSpPr"))
    cnv = copy.deepcopy(fb.find(q("p", "nvPicPr")).find(q("p", "cNvPr")))
    cnv.set("id", choice_shape.find(q("p", "nvSpPr")).find(q("p", "cNvPr")).get("id"))
    cnv.set("name", "OMML tartalék / " + nev)
    nv.append(cnv); etree.SubElement(nv, q("p", "cNvSpPr")); etree.SubElement(nv, q("p", "nvPr"))
    spr = etree.SubElement(fsp, q("p", "spPr"))
    spr.append(copy.deepcopy(fb.find(q("p", "spPr")).find(q("a", "xfrm"))))
    g = etree.SubElement(spr, q("a", "prstGeom")); g.set("prst", "rect"); etree.SubElement(g, q("a", "avLst"))
    abf = etree.SubElement(spr, q("a", "blipFill"))
    for ch in fb.find(q("p", "blipFill")):
        abf.append(copy.deepcopy(ch))
    parent = choice_shape.getparent(); idx = parent.index(choice_shape)
    parent.remove(choice_shape)
    ac = etree.Element(q("mc", "AlternateContent"), nsmap={"mc": MC})
    choice = etree.SubElement(ac, q("mc", "Choice"), nsmap={"a14": A14}); choice.set("Requires", "a14")
    choice.append(choice_shape)
    fbe = etree.SubElement(ac, q("mc", "Fallback")); fbe.append(fsp)
    parent.insert(idx, ac)
    return shape
