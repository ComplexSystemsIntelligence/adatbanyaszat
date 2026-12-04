"""A kérdésbankok tömör, kézzel szerkeszthető szöveges formátuma (oktatas/kerdesek/NN.txt).

Formátum (soralapú, UTF-8):

    # megjegyzés
    @ sec-azonosito              a következő kérdések a tankönyv e szakaszához tartoznak
    E: kérdés                    egy helyes válasz
    + helyes válasz
    - rossz válasz
    = magyarázat

    T: kérdés                    több helyes válasz (minden „+” sor helyes)
    I+: állítás                  igaz állítás   (I-: hamis állítás)
    S: kérdés                    számolós kérdés
    > 42,4 ± 0,5 Ft              helyes érték, tűrés (abszolút; „%” után relatív) és mértékegység
    P: kérdés                    párosítás
    ~ bal oldal :: jobb oldal

A kérdéseket üres sor választja el. A számokban tizedesvessző és tizedespont is állhat.
"""
from __future__ import annotations

import re
from pathlib import Path


def _szam(s):
    return float(s.replace("−", "-").replace(" ", "").replace(",", "."))


def beolvas(path: Path, fejezet: str = "") -> dict:
    kerd = []
    szakasz = None
    akt = None
    sor_n = 0

    def lezar():
        nonlocal akt
        if akt:
            kerd.append(akt)
        akt = None

    for nyers in path.read_text(encoding="utf-8").splitlines():
        sor_n += 1
        s = nyers.strip()
        if not s:
            lezar(); continue
        if s.startswith("#"):
            continue
        if s.startswith("@"):
            lezar(); szakasz = s[1:].strip(); continue
        m = re.match(r"^(E|T|S|P|I\+|I-):\s*(.+)$", s)
        if m:
            lezar()
            t = m.group(1)
            if t == "E":
                akt = {"tipus": "egy", "kerdes": m.group(2), "valaszok": [], "helyes": None}
            elif t == "T":
                akt = {"tipus": "tobb", "kerdes": m.group(2), "valaszok": [], "helyes": []}
            elif t == "S":
                akt = {"tipus": "szam", "kerdes": m.group(2)}
            elif t == "P":
                akt = {"tipus": "par", "kerdes": m.group(2), "parok": []}
            else:
                akt = {"tipus": "igaz", "allitas": m.group(2), "helyes": t == "I+"}
            if szakasz:
                akt["szakasz"] = szakasz
            akt["_sor"] = sor_n
            continue
        if akt is None:
            raise ValueError(f"{path.name}:{sor_n}: kérdés nélküli sor: {s}")
        if s[0] in "+-" and akt["tipus"] in ("egy", "tobb"):
            v = s[1:].strip()
            if s[0] == "+":
                if akt["tipus"] == "egy":
                    if akt["helyes"] is not None:
                        raise ValueError(f"{path.name}:{sor_n}: egyválaszos kérdésben több helyes")
                    akt["helyes"] = len(akt["valaszok"])
                else:
                    akt["helyes"].append(len(akt["valaszok"]))
            akt["valaszok"].append(v)
        elif s.startswith("=") :
            akt["magyarazat"] = s[1:].strip()
        elif s.startswith(">") and akt["tipus"] == "szam":
            mm = re.match(r"^>\s*([−\-]?\d+(?:[  ]\d{3})*(?:[.,]\d+)?)\s*(?:±\s*(\d+(?:[.,]\d+)?)\s*(%?))?\s*(.*)$", s)
            if not mm:
                raise ValueError(f"{path.name}:{sor_n}: hibás számsor: {s}")
            akt["valasz"] = _szam(mm.group(1))
            if mm.group(2):
                akt["tures"] = _szam(mm.group(2))
                if mm.group(3):
                    akt["relativ"] = True
            if mm.group(4).strip():
                akt["egyseg"] = mm.group(4).strip()
        elif s.startswith("~") and akt["tipus"] == "par":
            bal, _, jobb = s[1:].partition("::")
            akt["parok"].append([bal.strip(), jobb.strip()])
        else:
            raise ValueError(f"{path.name}:{sor_n}: értelmezhetetlen sor: {s}")
    lezar()
    for i, q in enumerate(kerd, 1):
        q["id"] = f"{fejezet}-{i:02d}" if fejezet else f"{i:02d}"
        if q["tipus"] == "egy" and q["helyes"] is None:
            raise ValueError(f"{path.name}:{q['_sor']}: nincs helyes válasz")
        q.pop("_sor", None)
    return {"fejezet": fejezet, "kerdesek": kerd}
