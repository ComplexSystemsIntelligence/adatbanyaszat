"""Önellenőrző HTML-tesztek és az oktatási nyitóoldal előállítása a kérdésbankokból.

Használat (a tároló gyökeréből):
    python3 -m oktatas.teszt            (a generator mappából futtatva, lásd oktatas/README.md)

Bemenet:  oktatas/kerdesek/NN.json, oktatas/konyv.json
Kimenet:  oktatas/tesztek/NN.html (egyfájlos, külső függőség nélkül), oktatas/index.html
"""
from __future__ import annotations

import base64
import html
import json
import re
import sys
from pathlib import Path

from . import kerdesek
from .forras import Konyv

TIPUSOK = {"egy", "tobb", "igaz", "szam", "par"}

CSS = """
:root{--kek:#285780;--sotet:#1B3A57;--halvany:#E9F0F6;--kiemel:#E07B39;--zold:#2E7D5B;--zoldh:#E3F2EA;--piros:#B03A2E;--pirosh:#F8E3E0;--szurke:#5A6B7B;--szoveg:#1F2933}
*{box-sizing:border-box}
body{margin:0;font-family:'IBM Plex Sans','Segoe UI',system-ui,-apple-system,sans-serif;color:var(--szoveg);background:#F7F9FB;font-size:17px;line-height:1.5}
header{background:var(--kek);color:#fff;padding:12px 20px;position:relative;overflow:hidden;display:flex;align-items:center;gap:18px}
header::after{content:"";position:absolute;right:-50px;top:0;bottom:0;width:190px;background:var(--kiemel);transform:skewX(-20deg);opacity:.9}
header .pe-logo{flex:0 0 auto;position:relative;z-index:1;padding-right:16px;border-right:1px solid rgba(255,255,255,.35)}
header .pe-logo img{height:44px;display:block}
header .szoveg{position:relative;z-index:1;max-width:calc(100% - 170px)}
header h1{font-family:'Raleway','Segoe UI',sans-serif;font-weight:800;font-size:1.3rem;margin:0}
header p{margin:.15rem 0 0;font-size:.9rem;opacity:.92}
main{max-width:860px;margin:0 auto;padding:18px 18px 40px}
section{background:#fff;border:1px solid #dbe2ea;border-left:5px solid var(--kek);border-radius:6px;padding:16px 20px;margin:14px 0}
h2{font-family:'Raleway','Segoe UI',sans-serif;font-weight:700;font-size:1.15rem;color:var(--sotet);margin:.2rem 0 .8rem;line-height:1.35}
.allitas{font-style:italic;font-size:1.05rem}
.halado{height:6px;background:#dde5ee;border-radius:3px;overflow:hidden;margin:8px 0 4px}
.csik{height:100%;background:var(--kek)}
.qfej{display:flex;justify-content:space-between;font-size:.85rem;color:var(--szurke)}
.qfej .tipus{font-style:italic}
.opcio{display:flex;gap:10px;align-items:flex-start;padding:9px 12px;margin:6px 0;border:1px solid #d3dbe4;border-radius:5px;cursor:pointer;background:#fff}
.opcio:hover{background:var(--halvany)}
.opcio input{margin-top:.3rem}
.opcio .betu{font-weight:700;color:var(--kek);min-width:1.3rem}
.opcio.helyes{border-color:var(--zold);background:var(--zoldh)}
.opcio.rossz{border-color:var(--piros);background:var(--pirosh)}
.parsor{display:grid;grid-template-columns:1fr 1.3fr;gap:10px;align-items:center;padding:6px 8px;margin:5px 0;border-radius:5px;border:1px solid #e1e7ee}
.parsor.helyes{background:var(--zoldh);border-color:var(--zold)}.parsor.rossz{background:var(--pirosh);border-color:var(--piros)}
.parsor .bal{font-weight:600}
select,input[type=text]{font:inherit;font-size:1rem;padding:6px 8px;border:1px solid #b9c6d3;border-radius:4px;width:100%;background:#fff}
.szamsor{display:flex;gap:10px;align-items:center;max-width:360px}
.egyseg{white-space:nowrap;color:var(--szurke)}
.megj{font-size:.85rem;color:var(--szurke)}
.gombok{margin-top:14px;display:flex;gap:10px;flex-wrap:wrap}
button{font:inherit;font-size:.95rem;background:var(--kek);color:#fff;border:0;border-radius:4px;padding:8px 16px;cursor:pointer}
button.masodlagos{background:#fff;color:var(--kek);border:1px solid var(--kek)}
button:hover{filter:brightness(1.08)}
button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #9cc0e4;outline-offset:2px}
.visszajelzes{margin-top:14px;padding:12px 14px;border-radius:5px}
.visszajelzes p{margin:.4rem 0 0}
.visszajelzes.jo{background:var(--zoldh);border-left:4px solid var(--zold)}
.visszajelzes.nemjo{background:var(--pirosh);border-left:4px solid var(--piros)}
.visszajelzes.figyelem{background:#FFF4E5;border-left:4px solid var(--kiemel)}
.link a,a{color:var(--kek)}
.eredmeny{border-left-color:var(--zold)}
.osszesito{background:#fff;border:1px solid #dbe2ea;border-radius:6px;padding:12px 16px 12px 40px}
.osszesito li{margin:6px 0}
.osszesito .jel{display:inline-block;min-width:4.6rem;font-size:.78rem;font-weight:700;text-transform:uppercase;letter-spacing:.03em}
.osszesito li.jo .jel{color:var(--zold)}.osszesito li.nemjo .jel{color:var(--piros)}
.kis{font-size:.85rem}
footer{max-width:860px;margin:0 auto;padding:0 18px 30px;font-size:.82rem;color:var(--szurke)}
table{border-collapse:collapse;width:100%;font-size:.95rem}
th{background:var(--halvany);color:var(--sotet);text-align:left;padding:7px 8px;border-bottom:2px solid var(--kek)}
td{padding:7px 8px;border-bottom:1px solid #e3e8ee;vertical-align:top}
td.sz{white-space:nowrap;font-weight:700;color:var(--kek)}
@media (max-width:600px){header .szoveg{max-width:calc(100% - 60px)}header::after{width:80px}.parsor{grid-template-columns:1fr}body{font-size:16px}}
"""


def logo_html(gy: Path, cfg: dict) -> str:
    for rel in cfg.get("logo_feher", []) + ["_shared/logo/pe-cimer-nevjel-fekvo-feher.svg", "assets/logo/pe-cimer-nevjel-fekvo-feher.svg"]:
        p = gy / rel
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            return (f'<a class="pe-logo" href="https://uni-pannon.hu/" target="_blank" rel="noopener" title="Pannon Egyetem">'
                    f'<img src="data:image/svg+xml;base64,{b64}" alt="Pannon Egyetem – University of Pannonia"></a>')
    return ""


def ellenoriz(bank: dict, refs: dict, fajl: str) -> list[str]:
    hibak = []
    ids = set()
    for q in bank.get("kerdesek", []):
        qid = q.get("id", "?")
        if qid in ids:
            hibak.append(f"{fajl}: ismétlődő azonosító {qid}")
        ids.add(qid)
        t = q.get("tipus")
        if t not in TIPUSOK:
            hibak.append(f"{fajl} {qid}: ismeretlen típus {t}"); continue
        if t in ("egy", "tobb", "szam", "par") and not q.get("kerdes"):
            hibak.append(f"{fajl} {qid}: hiányzó kérdés")
        if t == "igaz" and not q.get("allitas"):
            hibak.append(f"{fajl} {qid}: hiányzó állítás")
        if t == "egy" and not (isinstance(q.get("helyes"), int) and 0 <= q["helyes"] < len(q.get("valaszok", []))):
            hibak.append(f"{fajl} {qid}: hibás helyes-index")
        if t == "tobb" and not (isinstance(q.get("helyes"), list) and all(0 <= i < len(q["valaszok"]) for i in q["helyes"])):
            hibak.append(f"{fajl} {qid}: hibás helyes-lista")
        if t in ("egy", "tobb") and len(set(q.get("valaszok", []))) != len(q.get("valaszok", [])):
            hibak.append(f"{fajl} {qid}: ismétlődő válaszlehetőség")
        if t == "szam" and not isinstance(q.get("valasz"), (int, float)):
            hibak.append(f"{fajl} {qid}: a számolós kérdés válasza nem szám")
        if t == "par" and (len(q.get("parok", [])) < 3 or len({p[1] for p in q["parok"]}) != len(q["parok"])):
            hibak.append(f"{fajl} {qid}: a párosításhoz legalább három, különböző jobb oldali elem kell")
        if t == "igaz" and not isinstance(q.get("helyes"), bool):
            hibak.append(f"{fajl} {qid}: az igaz/hamis kérdés 'helyes' mezője logikai érték")
        if not q.get("magyarazat"):
            hibak.append(f"{fajl} {qid}: hiányzó magyarázat")
        if q.get("szakasz") and q["szakasz"] not in refs:
            hibak.append(f"{fajl} {qid}: ismeretlen szakaszhivatkozás {q['szakasz']}")
    return hibak


def oldal(cim: str, alcim: str, torzs: str, logo: str, extra_head: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="hu"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(cim)}</title><style>{CSS}</style>{extra_head}<script data-goatcounter="https://complexsystemsintelligence.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>
<body><header>{logo}<div class="szoveg"><h1>{html.escape(cim)}</h1><p>{html.escape(alcim)}</p></div></header>
{torzs}
</body></html>
"""


def fo(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Önellenőrző HTML-tesztek a kérdésbankokból")
    ap.add_argument("--gyoker", default=".")
    a = ap.parse_args(argv)
    gy = Path(a.gyoker).resolve()
    cfg = json.loads((gy / "oktatas" / "konyv.json").read_text(encoding="utf-8"))
    k = Konyv(cfg, gy)
    js = (Path(__file__).parent / "teszt.js").read_text(encoding="utf-8")
    logo = logo_html(gy, cfg)
    kimenet = gy / "oktatas" / "tesztek"
    kimenet.mkdir(parents=True, exist_ok=True)
    hibak = []
    sorok = []
    diasor_web = cfg.get("oktatas_web", "") + "diasorok/"
    for i, (f, resz) in enumerate(k.fejezetfajlok):
        n = i + 1
        nn = f"{n:02d}"
        stem = Path(f).stem
        fej = k.fejezet(i)
        bp = gy / "oktatas" / "kerdesek" / f"{nn}.txt"
        teszt = None
        if bp.exists():
            try:
                bank = kerdesek.beolvas(bp, nn)
            except ValueError as e:
                hibak.append(str(e)); continue
            hibak += ellenoriz(bank, k.refs, bp.name)
            hiv = {}
            for q in bank["kerdesek"]:
                s = q.get("szakasz")
                if s and s in k.refs:
                    cimsz = next((x.cim for x in fej.szakaszok if x.azon == s), fej.cim)
                    hiv[s] = {"szam": k.refs[s] + ".", "cim": cimsz, "url": k.urls.get(s, fej.url)}
            kon = {"rovid": cfg["rovid"], "hivatkozasok": hiv}
            torzs = (f'<main><section id="bevezeto"><h2>{n}. fejezet: {html.escape(fej.cim)}</h2></section>'
                     f'<div id="tartalom"></div></main>'
                     f'<footer><a href="../index.html">Az összes óra anyagai</a> · <a href="{html.escape(fej.url)}">A fejezet a tankönyvben</a> · '
                     f'{html.escape(cfg["konyvcim"])} – {html.escape(cfg["szerzo"])}, Pannon Egyetem</footer>'
                     f'<script>window.BANK={json.dumps(bank, ensure_ascii=False)};window.KONYV={json.dumps(kon, ensure_ascii=False)};</script>'
                     f'<script>{js}</script>')
            (kimenet / f"{nn}.html").write_text(oldal(f"Önellenőrző teszt – {n}. {fej.cim}", cfg["konyvcim"], torzs, logo), encoding="utf-8")
            teszt = (f"tesztek/{nn}.html", len(bank["kerdesek"]))
        sorok.append((n, fej.cim, resz, stem, teszt))
    # nyitóoldal
    tabla = []
    akt_resz = None
    for n, cimsz, resz, stem, teszt in sorok:
        if resz and resz != akt_resz:
            tabla.append(f'<tr><th colspan="3">{html.escape(resz)}</th></tr>')
            akt_resz = resz
        dl = f'<a href="diasorok/{stem}.pptx">PPTX</a> · <a href="diasorok/{stem}.pdf">PDF</a>'
        tt = f'<a href="{teszt[0]}">teszt ({teszt[1]} kérdés)</a>' if teszt else "–"
        tabla.append(f'<tr><td class="sz">{n}.</td><td>{html.escape(cimsz)}</td><td>{dl}<br>{tt}</td></tr>')
    torzs = (f"""<main><section><h2>Órai diasorok és önellenőrző tesztek</h2>
<p>A <a href="{html.escape(cfg['web'])}">{html.escape(cfg['konyvcim'])}</a> című nyílt tankönyv minden fejezetéhez tartozik egy órai diasor és egy önellenőrző teszt.</p>
<p><strong>Diasorok.</strong> Szerkeszthető PowerPoint-fájlok a Pannon Egyetem arculatában: nyitóhelyzet, tanulási eredmények, az óra menete,
a tankönyv ábrái, natív (szerkeszthető) képletek, fogalmak, példák, buktatók, interaktív kísérletek QR-kóddal, szakaszonkénti ellenőrző kérdések,
összefoglalás és önellenőrző kérdések. Az <em>előadói jegyzetek</em> a tankönyv megfelelő szövegrészét, tanítási javaslatokat és a kérdések
megoldását tartalmazzák. A PDF-változat a diák képe, a jegyzetek nélkül.</p>
<p><strong>Tesztek.</strong> Fejezetenként egy kérdésbank; minden indításkor tizenkét kérdés kerül sorsolásra, a fejezet szakaszait arányosan lefedve.
Minden válasz után magyarázat és a tankönyv megfelelő szakaszára mutató hivatkozás jelenik meg. Az eredmény csak a böngészőben tárolódik.</p>
</section>
<section><table><thead><tr><th></th><th>Fejezet</th><th>Anyagok</th></tr></thead><tbody>
{''.join(tabla)}
</tbody></table></section></main>
<footer>{html.escape(cfg['konyvcim'])} – {html.escape(cfg['szerzo'])}, Pannon Egyetem · A diasorok a tankönyvvel azonos licenc alatt használhatók.</footer>""")
    (gy / "oktatas" / "index.html").write_text(oldal(f"{cfg['konyvcim']} – órai anyagok", "Diasorok és önellenőrző tesztek", torzs, logo), encoding="utf-8")
    for h in hibak:
        print("HIBA:", h, file=sys.stderr)
    print(f"tesztek: {sum(1 for s in sorok if s[4])} / {len(sorok)} fejezet, {sum(s[4][1] for s in sorok if s[4])} kérdés")
    return 1 if hibak else 0


if __name__ == "__main__":
    sys.exit(fo())
