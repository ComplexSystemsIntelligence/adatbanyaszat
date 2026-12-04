# Órai anyagok – Adatbányászat

Ez a mappa a tankönyv fejezeteihez tartozó **órai diasorokat** és **önellenőrző teszteket**, valamint az előállításukhoz szükséges forrásokat tartalmazza. Az anyagok a tankönyv szövegéből, ábráiból és képleteiből készülnek, ezért a könyv változásait egy újrafuttatással követik.

**Elérés a webhelyen:** [https://complexsystemsintelligence.github.io/adatbanyaszat/oktatas/](https://complexsystemsintelligence.github.io/adatbanyaszat/oktatas/)

## Mit tartalmaz?

| Elem | Hol található | Leírás |
|:--|:--|:--|
| Áttekintő oldal | `oktatas/index.html` | fejezetenként a diasor (PPTX, PDF) és a teszt linkje |
| Önellenőrző tesztek | `oktatas/tesztek/NN.html` | egy önálló HTML-fájl fejezetenként, telepítés nélkül, böngészőben fut |
| Kérdésbankok | `oktatas/kerdesek/NN.txt` | 270 kérdés, fejezetenként 15–25; kézzel szerkeszthető szöveges formátum |
| Diasorok | `oktatas-anyagok` ág | 15 szerkeszthető PowerPoint-diasor és PDF-változatuk |
| Diasablon | `oktatas/sablon/` | a Pannon Egyetem hivatalos, ferde vonalas PowerPoint-sablonja |
| Beállítások | `oktatas/konyv.json` | a könyv címe, webcímei és a fejezetzáró szakaszok felismerése |
| Előállító program | `oktatas/generator/` | a diasorokat és a teszteket előállító Python-program |

A diasorok bináris fájljai nem a `main` ágon, hanem a különálló `oktatas-anyagok` ágon vannak, így a forrástároló kicsi marad. A webhely fordításakor a munkafolyamat a teszteket a `main` ágból, a diasorokat az `oktatas-anyagok` ágból másolja a webhely `oktatas/` mappájába.

## A diasorok felépítése

Minden fejezethez egy 90 perces órára szánt diasor tartozik, a tankönyv szakaszainak sorrendjében:

1. **Nyitás:** a fejezet kérdései, a tanulási eredmények és az óra menete (a szakaszok áttekintése).
2. **Szakaszonként:** szakasznyitó dia a szakasz fókuszával és kulcsfogalmaival, majd a tankönyv fogalmai, ábrái, táblázatai és képletei; a képletek szerkeszthető Office Math (OMML) objektumként szerepelnek.
3. **Ellenőrizd magad:** a szakaszok végén 2–3 rövid kérdés a kérdésbankból; a válasz és a magyarázat az előadói jegyzetben áll.
4. **Zárás:** a fejezet összefoglalása, a tankönyv önellenőrző kérdései, a kapcsolódó gyakorlati feladat, a források és a következő óra témája.

Minden diához részletes **előadói jegyzet** tartozik (magyarázat, a tankönyvi szakasz webcíme, a kérdések megoldása). Ahol a gyakorlati útmutató böngészős alkalmazást kínál, a „Próbáld ki!” dia QR-kóddal és linkkel mutat rá.

## Az önellenőrző tesztek

Egy-egy teszt minden indításkor 12 kérdést sorsol a fejezet kérdésbankjából, a szakaszok arányában. A kérdéstípusok: egy helyes válasz, több helyes válasz, igaz–hamis állítás, számolós feladat (tűréssel) és párosítás. Minden válasz után azonnali visszajelzés és magyarázat jelenik meg, a tankönyv megfelelő szakaszára mutató linkkel. Az eredmény csak a hallgató böngészőjében tárolódik; a teszt semmilyen adatot nem küld el.

## Újraelőállítás

A tároló gyökeréből:

```bash
python oktatas/generator/keszit.py teszt          # tesztek és áttekintő oldal a kérdésbankokból
python oktatas/generator/keszit.py diasor         # minden fejezet diasora az oktatas/diasorok/ mappába
python oktatas/generator/keszit.py diasor 3 7     # csak a megadott fejezeteké
python oktatas/generator/keszit.py kivonat 5      # egy fejezet szakaszainak kivonata (kérdésíráshoz)
```

A tesztekhez elég a Python 3.10+. A diasorokhoz ezek kellenek: Pandoc, `python-pptx`, `Pillow`, `lxml`, `PyYAML`, `segno`, valamint a képletek tartalék képeihez XeLaTeX és `pdftoppm`; a PDF-változat LibreOffice-szal készül (`soffice --headless --convert-to pdf`).

A diasorok közzététele: az elkészült PPTX- és PDF-fájlokat az `oktatas-anyagok` ágra kell feltölteni (az ág gyökerébe), majd a webhelyet a GitHub Actions „Könyvek fordítása és közzététele” munkafolyamatának kézi indításával kell frissíteni.

## A kérdésbankok formátuma

```text
# megjegyzés
@ sec-azonosito          a következő kérdések a tankönyv e szakaszához tartoznak
E: kérdés                egy helyes válasz („+” helyes, „-” rossz)
+ helyes válasz
- rossz válasz
= magyarázat (a válasz után jelenik meg)

T: kérdés                több helyes válasz (minden „+” sor helyes)
I+: állítás              igaz állítás (I-: hamis állítás)
S: kérdés                számolós kérdés
> 42,4 ± 0,5 Ft          helyes érték, abszolút tűrés és mértékegység („± 2 %”: relatív tűrés)
P: kérdés                párosítás (legalább három pár, különböző jobb oldallal)
~ bal oldal :: jobb oldal
```

A kérdéseket üres sor választja el. Az előállító program minden kérdést ellenőriz (szakaszazonosító, helyes válaszok száma, számformátum, párosítások), és hibás bank esetén megáll.

## Ismert korlátok

- A képletek a PowerPointban szerkeszthető OMML-objektumként, a LibreOffice és más megjelenítők számára tartalék képpel együtt kerülnek a diákra. A szerkeszthetőséget Microsoft PowerPointban még nem ellenőriztük.
- A diasor a tankönyv szövegéből készül; az órai hangsúlyokat, saját példákat az oktató a PowerPointban szabadon módosíthatja. Újraelőállításkor a kézi módosítások felülíródnak, ezért a saját változatot érdemes más néven menteni.

## Licenc

A diasorok és a tesztek a tankönyvvel azonos licenc alatt állnak: [CC BY-NC 4.0](../LICENSE). Az előállító program: [MIT](../LICENSE-CODE).
