# NutriLens – projektdokumentáció

**AI-alapú ételfelismerő és ajánló • Mesterséges intelligencia alapjai**

Csapattagok: **Gaál Péter, Nagy Zsolt, Szarvas Attila**.

Változat: 2026. december 4. A dokumentum a saját alkalmazás működését és az elvégzett fejlesztést mutatja be. A közölt teszteredmények a 2026. november 23-i dokumentált ellenőrzésből származnak; vizsgált Git-verzió: `2628eb1`. A dokumentum összeállítása nem jelent új tesztfuttatást.

## 1. A megoldandó probléma és a projekt célja

Egy ételfotó önmagában nem ad közvetlenül használható tápértékadatot vagy ételajánlást. Először azonosítani kell az ételt, majd értelmezni a jellemzőit, kezelni az adag méretét és összehasonlítható alternatívákat keresni. A NutriLens ezeket a lépéseket fogja össze egy helyben futtatható, magyar nyelvű alkalmazásban.

A felhasználó feltölt egy fényképet, megadja az étel tömegét grammban, és kiválasztja az ajánlási módot. A program megjeleníti a felismert ételt, az összetevőkre vonatkozó tipikus leírást, a számított tápértéket és legfeljebb öt alternatívát. A bizonytalan vagy hibás felismerés kézzel javítható. A feldolgozás lépései külön nézetben ellenőrizhetők, az étkezés pedig kérésre elmenthető.

![1. ábra – A valódi Streamlit-felület induló nézete. Korábbi dokumentált bemutatófuttatás; nem látványterv.](kepek/01b_felulet_vagott.png)

### Mit készítettünk el?

- Három egymásra épülő, előre tanított AI-modellből álló működő feldolgozási láncot.
- Saját adatkezelést, receptadatbázist, tápértékszámítást és mód szerint szűrt ajánlómotort.
- Kép- és kimenetellenőrzést, hibakezelést, lépésnaplót és magyar felhasználói felületet.
- Automatizált teszteket, felismerésmérést és működési próbákat.

**A projekt határa:** nem általános táplálkozási szakértőt készítettünk, és nem tanítottunk új modellt. A megoldás értékét a modellek tényleges összekapcsolása és a köréjük épített saját alkalmazáslogika adja. Az eredmény oktatási demonstráció, nem orvosi vagy allergénbiztonsági tanácsadás.

<!-- PAGEBREAK -->

## 2. Rendszerfelépítés, modellek és technológiák

A rendszer Python-modulokból és egy helyi SQLite-adatbázisból áll. A Streamlit fogadja a felhasználói műveleteket, az `orchestrator.py` pedig meghívja a modelleket és továbbadja az eredményeket. Nem három különálló AI-bemutatóról van szó: a következő modell bemenete az előző feldolgozott kimenete.

![2. ábra – A feldolgozási lánc és az adatbázis kapcsolata. Saját szerkesztés a projekt forráskódja alapján.](kepek/08_architektura.png)

| Modell | Bemenet → kimenet a rendszerben |
| --- | --- |
| ViT – `nateraw/food` | RGB ételfotó → Food-101 ételkulcs, pontszám és top-3 jelölt. |
| Qwen – `Qwen/Qwen2.5-1.5B-Instruct` | Megerősített felismerés → ellenőrzött, strukturált ételleírás. Ollamában: `qwen2.5:1.5b`. |
| MiniLM – `sentence-transformers/all-MiniLM-L6-v2` | A Qwen elemzésének mezői → 384 dimenziós vektor → rangsorolt ételalternatívák. |

### A felhasznált eszközök szerepe

- **Python 3.11+:** az alkalmazás és a feldolgozó szkriptek nyelve.
- **Streamlit, pandas:** feltöltés, beállítások, eredménykártyák, táblázatok és diagramok.
- **Transformers, PyTorch, Sentence Transformers:** modellbetöltés és következtetés; **Ollama:** a Qwen alternatív helyi futtatása.
- **Pillow:** képbetöltés és előfeldolgozás; **Pydantic:** egységes, ellenőrzött adatmodellek.
- **SQLite, CSV, JSON, NumPy:** adatbázis, receptadatok, strukturált eredmények és vektorműveletek.
- **pytest, Ruff:** működésellenőrzés, kódminőség és egységes formázás.

A felismerő és az ajánló CPU-n fut. A nyelvi modell hardverhasználatát a választott backend kezeli. A modellek első letöltése hálózatot igényel; a helyi mérés nem volt hálózatleválasztásos offline teszt.

<!-- PAGEBREAK -->

## 3. Képfelismerés és a feldolgozás összekapcsolása

**Felelősségi terület: Gaál Péter – A modul.** A cél az volt, hogy a feltöltött képből egységes, továbbadható felismerés készüljön, és a teljes feldolgozás ellenőrizhető lépésekre bomoljon.

### Képellenőrzés és felismerés

1. A `pipeline/recognizer.py` ellenőrzi a fájlt. JPG, PNG és WEBP fogadható, legfeljebb 10 MB méretben; az üres, sérült vagy nem támogatott bemenet hibát ad.
2. A betöltés figyelembe veszi az EXIF-elforgatást, és RGB-képet készít. A fájl SHA-256 lenyomata az előzménykezelést is segíti.
3. A ViT a Food-101 101 ételosztályára ad pontszámot. Ebből a program kiválasztja a három legjobb jelöltet.
4. A `Recognition` objektum tartalmazza az ételkulcsot, a magyar és angol nevet, a pontszámot, a jelölteket és a kézi választás állapotát.

Az alapértelmezett bizonyossági küszöb 50%. Ez alatt a felület megerősítést kér; a felhasználó a top-3 vagy a teljes Food-101-lista egyik ételét választhatja. A javítás megőrzi az eredeti jelölteket, és külön naplózott művelet. A küszöb nem biztosít hibamentes felismerést: magas pontszám mellett is lehet téves ételnév.

### A saját integráció működése

Az `orchestrator.py` először a `recognize_image()` függvényt futtatja, majd a felhasználói megerősítés után a `continue_pipeline()` folytatja az elemzést, a tápértékszámítást és az ajánlást. Így a hibás felismerés nem kerül automatikusan a következő modellhez.

| Közös adat vagy hívás | Mire használjuk? |
| --- | --- |
| `Recognition` → `analyze()` | A Qwen ugyanazt a kiválasztott ételt és felismerési adatot kapja, amelyet a felület mutat. |
| `DishAnalysis` → `recommend()` | A MiniLM az elemzés strukturált mezőiből dolgozik, nem egy független, kézzel megadott keresésből. |
| `compute_nutrition(dish_key, grams)` | Az étel adatbázisértékeit arányosítja a kért adagra. |
| `StepLog` → Pipeline fül | Lépésnév, bemenet, kimenet, időtartam, hiba és megjegyzés jelenik meg. |

### Hiba esetén sem hallgatjuk el az állapotot

Sérült képnél a felismerés nem folytatható érdemben. Elemzési hibánál jelölt tartalék elemzés készülhet; ajánlóhibánál üres lista és hibaüzenet keletkezik. Hiányzó tápérték csak ténylegesen rendelkezésre álló AI-becsléssel pótolható, külön címkével.

A fejlesztést segítő stubok a kódban megmaradtak. Ezért a bemutatáskor nem elég egy általános sikerjelzés: a napló megjegyzését és az elemzés `llm`, `cache` vagy `fallback` forrását is ellenőrizni kell. Az A modulhoz tartozik továbbá a modellletöltő és a felismerést kiértékelő szkript.

<!-- PAGEBREAK -->

## 4. Qwen-elemzés, validálás és magyar megjelenítés

**Felelősségi terület: Nagy Zsolt – B modul.** Ez a rész a felismerésből géppel továbbfeldolgozható ételleírást készít. A Qwen nem magát a képet látja, hanem az ételkulcsot, az ételnevet, a bizonyosságot, a top-3 jelölteket és a kézi választás jelzését.

### Saját prompt és strukturált válasz

A prompt egyetlen JSON-objektumot kér, angol mezőkkel és meghatározott kategóriákkal. Meg kell őrizni a kiválasztott ételkulcsot. Két few-shot példa – palacsinta és grillezett lazac – segíti a kis modellt a kért szerkezet követésében. Ezek promptminták, nem saját modelltréning.

Az alábbi részlet a rögzített pizzapélda tényleges elemzésének néhány mezője; nem a teljes séma:

```json
{
  "dish": "pizza",
  "category": "main course",
  "cuisine": "Italian",
  "main_ingredients": ["dough", "tomato sauce", "cheese", "vegetables"],
  "allergens": ["gluten", "milk"],
  "source": "llm"
}
```

A `pipeline/llm_backends.py` két futtatási utat biztosít: Transformers és Ollama. A dokumentált helyi próbák Ollamával történtek. Az Ollama-kérés JSON-sémát is kap; a Transformers-út a prompt és az utólagos ellenőrzés segítségével állítja elő ugyanazt az alkalmazásszintű eredményt.

### Mi történik a modell válasza után?

- A parser kinyeri a JSON-t, szükség esetén a kódkerítésből is; egyes listamezőket egységesít.
- A Pydantic-séma ellenőrzi a struktúrát. A program normalizálja az ételkulcsot és a kategóriát, más ételről szóló választ nem fogad el egyszerűen helyesként.
- Hibás válasznál javító instrukcióval újrapróbálkozik. Végső esetben külön jelölt tartalék elemzés adható.
- Az összetevőkkel ellentmondó diétás címkéket kiszűri; például egy csirkés étel nem maradhat vegán címkéjű.

### Allergének, gyorsítótár és nyelv

A modell saját allergénfelsorolása helyett az összetevőkből szabályokkal képezzük az EU 14 fő allergénjét. A sajt tejre, a búzaliszt gluténre utal; kivételszabályok kezelik például a kókusztejet. A hiányzó összetevőket ez sem képes pótolni, tehát az eredmény nem biztonsági garancia.

Az elemzést ételkulcs, backend, modell és promptverzió szerint gyorsítótárazzuk. Az `llm` friss generálást, a `cache` korábbi elemzés felhasználását, a `fallback` tartalékot jelez. A cache tipikus ételleírást tárol, nem képspecifikus összetételvizsgálatot.

Az ajánló számára az elemzés angol marad. A magyar felülethez ellenőrizhető szótár készült a `pipeline/hungarian.py` modulban; az ismeretlen kifejezések angolul maradnak. Ez nem külön AI-fordítómodell.

<!-- PAGEBREAK -->

## 5. Saját adatbázis és adagra számított tápérték

**Felelősségi terület: Szarvas Attila – C modul.** A saját adatfeldolgozás alapja 201 étel: a Food-101 mind a 101 osztálya és 100 további ajánlható mintarecept. Magyar és angol név, összetevők, allergének, címkék, keresési leírás és tápértékforrás tartozik hozzájuk.

![3. ábra – A helyi SQLite-adatbázis három táblája. Saját szerkesztés a megvalósított adatkezelés alapján.](kepek/09_adatbazis.png)

### Mi saját adat, és mi származik külső forrásból?

Az alapanyagok kcal-, fehérje-, szénhidrát- és zsírértékeit USDA SR28 rekordokból vettük át. A receptek összetétele és arányai saját, egyszerűsített oktatási összeállítások. A forrásmezőben az alapanyag NDB-azonosítója és a 100 g receptben felhasznált tömege is szerepel. Nem 201 hitelesített készételmérést tárolunk.

A `scripts/generate_seed.py` az alapanyagértékek súlyozásával készíti a receptadatokat. A `scripts/build_db.py` ellenőrzi a CSV-t, előállítja a MiniLM-vektorokat, majd tranzakcióban feltölti a `foods` táblát. Az újraépítés nem törli az előzményeket és az elemzéscache-t.

| Tábla | Tárolt adat |
| --- | --- |
| `foods` | Ételadatok, 100 g-ra vonatkozó tápértékek, források és 384 elemű beágyazások. |
| `analysis_cache` | Korábbi ellenőrzött elemzés, ételkulcs és modell-/promptazonosító. |
| `history` | Időpont, képhash, ételkulcs, bizonyosság, gramm és számított tápérték. |

### Tápértékszámítás és ellenőrizhető példa

**Adagérték = 100 g-ra tárolt érték × gramm / 100.** A kcal egészre, a makrotápanyagok egy tizedesre kerekülnek. A számítás a tárolt alapértéket használja, nem a korábban kerekített kijelzőértéket.

A rögzített pizzapéldában 250 g-ra **590 kcal, 20,7 g fehérje, 70,3 g szénhidrát és 24,7 g zsír** adódott. 500 g energiája 1180 kcal. Az `is_estimate=false` azt jelenti, hogy nem LLM-becslés történt; a mintarecept ettől még közelítő jellegű. Ezt a felület külön jelzi.

<!-- PAGEBREAK -->

## 6. MiniLM-ajánló: keresés, szűrés és indoklás

**Felelősségi terület: Szarvas Attila – C modul.** Az ajánló a Qwen `DishAnalysis` mezőiből keresési szöveget állít össze. Ebbe az ételnév, kategória, konyha, összetevők, elkészítés, ízprofil és diétás címkék kerülnek. A magyar kifejezéseket szótár egységesíti angolra.

A MiniLM az aktuális keresést 384 dimenziós vektorrá alakítja. Az adatbázis leírásainak vektorai már az építéskor elkészülnek. A saját keresési logika koszinusz-hasonlósággal rangsorol, azonos pontszámnál következetes ételkulcssorrendet használ, kizárja az eredeti ételt, és legfeljebb öt találatot ad.

### A három ajánlási mód tényleges feltételei

| Mód | Saját szűrés és az eredmény jelentése |
| --- | --- |
| Hasonló | Az eredeti étel kivételével a szemantikailag legközelebbi jelöltek. |
| Egészségesebb | Csak szigorúan kisebb kcal/100 g értékű jelöltek. Ez energiasűrűségi feltétel, nem teljes egészségességi értékelés. |
| Allergénmentes | Kizárjuk az elemzés és a felismert étel adatbázis-allergénjeinek unióját. Ez a mintareceptekre vonatkozó szűrés, nem allergénbiztonsági garancia. |

A rendszer ellenőrzi a vektorok méretét, végességét, nemnulla jellegét és modellazonosítóját. Hibás vagy hiányzó beágyazásnál újraépítést kér. Ismeretlen allergénnél hibával megáll; tartalék elemzésből nem enged allergénmentes módot. Ha kevés találat marad, nem lazítja a feltételeket.

### Ugyanannak a pizzának a rögzített ajánlásai

| Hasonló mód – 250 g pizza elemzéséből | kcal/100 g | Hasonlóság |
| --- | --- | --- |
| Paradicsomos tészta | 144,85 | 75,2% |
| Zöldséges lasagne | 128,55 | 74,3% |
| Fokhagymás kenyér | 327,80 | 73,9% |
| Ravioli | 117,75 | 73,5% |
| Spenótos tészta | 150,80 | 73,1% |

Ugyanazt a rögzített Qwen-elemzést mindhárom módnak átadtuk. **Egészségesebb** módban a fokhagymás kenyér kiesett, mert a pizza kb. 236,05 kcal/100 g értékénél energiadúsabb; a listába lasagne került. **Allergénmentes** módban töltött paprika, lencsével töltött paprika, steak, quinoasaláta és citromos csirke szerepelt az első öt helyen.

Az indoklás közös összetevőket/címkéket és 100 g-ra vonatkozó energiaeltérést mutat. A hasonlósági százalék nem valószínűség. Az allergénszűrés nem garantál kevesebb kalóriát vagy vegetáriánus ételt. A részletes értékek: `docs/meresi_adatok/pizza_pelda.json`.

<!-- PAGEBREAK -->

## 7. Felhasználói folyamat, felület és helyi indítás

**Felelősségi terület: Szarvas Attila – C modul.** Az `app.py` három nézetet valósít meg: **Elemzés**, **Pipeline**, **Előzmények**. A felület elválasztja a hétköznapi használatot, a technikai ellenőrzést és a mentett étkezések áttekintését.

### A használat lépései

1. Feltöltünk egy ételfotót; például a projekt `samples/pizza.jpg` fájlját.
2. Beállítjuk az adagot, az ajánlási módot és a backendet. Az alapadag 250 g, a megengedett tartomány 10–2000 g.
3. Elindítjuk a felismerést, ellenőrizzük a jelölteket, és szükség esetén javítjuk az ételnevet.
4. Külön gombbal kérjük az elemzést és az ajánlást. Megjelenik a tápérték, az ételleírás és az ajánláslista.
5. A Pipeline fülön ellenőrizzük a bemeneteket és kimeneteket. Az étkezést csak kifejezett mentéssel rögzítjük.

![4. ábra – Mentett demonstrációs étkezés és napi összesítés. Korábbi, elkülönített bemutató-adatbázisból származó képernyőkép.](kepek/07_elozmenyek.png)

A napi összesítő a kiválasztott dátum összes mentett étkezéséből számol, nem csak a felületen listázott utolsó 200 sorból. A séma a kép hash-ét tárolja, nem a képfájlt. Az előzmények helyi SQLite-adatok; a program nem teljes többfelhasználós vagy jogosultságkezelő rendszer.

A kép, adag, mód, ételválasztás vagy backend változásakor a korábbi eredmény megfelelő része érvényét veszti. Egy eredmény új elemzés nélkül nem menthető kétszer. Hiányzó adatbázis vagy elérhetetlen Ollama esetén érthető útmutatás jelenik meg.

### Indítás az előkészített környezetben

```powershell
# A projekt gyökerében, futó Ollama mellett:
$env:NUTRILENS_LLM_BACKEND = "ollama"
.\.venv\Scripts\python.exe -m streamlit run app.py
```

A cím: `http://localhost:8501`. Új gépen virtuális környezet, a `requirements.txt` telepítése, modellletöltés és a `scripts/build_db.py` futtatása kell; a pontos telepítési parancsokat a README tartalmazza.

<!-- PAGEBREAK -->

## 8. Tesztelési módok, eredmények és talált hiba

A gyors pytest-tesztek modellhelyettesítőkkel és ideiglenes adatbázissal vizsgálják a logikát. A `slow` tesztek valódi modelleket futtatnak. Külön felismerésmérés, Streamlit AppTest és élő felületi próba is készült. Az alábbi számok a **2026. november 23-i dokumentált ellenőrzés** eredményei, nem új, decemberi mérések.

| Ellenőrzés | Eredmény |
| --- | --- |
| Gyors tesztek, Python 3.11.9 | 195 sikeres, 1 hibás; 4 valódi modelles teszt nem ebben a körben futott. Futásidő: 4,40 s. |
| Valódi modelles integráció, Ollama | Mind a 4 teszt sikeres; 19,89 s. A teljes ViT–Qwen–MiniLM lánc működött. |
| Újrafuttatott felismerésmérés | 60 kép: 54 ismert osztályú és 6 Food-101-en kívüli példa. Az 54 ismert képen top-1: 92,6%; top-3: 98,1%. |
| Friss pizzapélda | `source=llm`, öt ajánlás, minden lépés sikeres. A részletes JSON-ban rögzített futás naplózott ideje 9267,2 ms. |
| Felület | Streamlit AppTest: 0 kivétel, három fül, nincs adatbázishiány-jelzés. Az élő szerver egészségellenőrzése HTTP 200. |
| Kódminőség | Ruff-ellenőrzés és formázás sikeres a vizsgált 35 forrásfájlon. |

A tesztek hibás képeket, közös sémákat, JSON-feldolgozást, cache-t, ajánlási szűrőket, rangsorolást, kerekítést, adatbázis-tranzakciókat, előzményeket és felületi állapotváltásokat is ellenőriznek. A valódi modelles siker a működést igazolja, nem minden ajánlás tartalmi helyességét.

### Konkrét hiba és a mérés tanulsága

A `test_seed_is_reproducible` tesztben az újragenerált CSV 44 tápértékmezője egyenként 0,001-del tért el a tárolttól Python 3.11.9 alatt. Egy csak memóriában végzett `math.fsum` próba egyező eredményt adott, ami összegzési/kerekítési verzióérzékenységre utal. A dokumentált állapotban a forráskód javítása és az újratesztelés még hátravolt.

A felismerésnél magas pontszám mellett is volt tévedés: a nachos hummuszként, a bibimbap pekingi kacsaként jelent meg. Az 50%-os küszöb az osztályon kívüli képek felét jelezte bizonytalannak; ez nem teljes ismeretlenétel-detektor.

A banánfagylalt és a párolt brokkoli mintareceptjénél a 4/4/9 kcal-közelítés 15%-nál nagyobb eltérésre figyelmeztetett. A program nem írja felül az USDA-alapértékeket a közelítő képlet kedvéért. Az ajánló **50 tételes emberi relevanciaértékelése még nem készült el**, ezért precision@5 eredményt nem állítunk.

### A tesztek megismétlése

```powershell
.\.venv\Scripts\python.exe -m pytest -m "not slow" -q
$env:NUTRILENS_LLM_BACKEND = "ollama"
.\.venv\Scripts\python.exe -m pytest -m slow -q
```

<!-- PAGEBREAK -->

## 9. Munkamegosztás és a megoldás korlátai

A feladatfelosztás a README-ben rögzített A/B/C moduloknak felel meg. A külön részek közös Pydantic-adatmodelleken kapcsolódnak, így a csapattagok eredményei egy működő alkalmazásban használhatók együtt.

| Csapattag | Feladat és dokumentált eredmény |
| --- | --- |
| Gaál Péter – A | Képvalidálás, ViT-felismerés, top-3 lista, kézi javítás, közös sémák, orchestrator és lépésnapló. Modellletöltés és felismerésmérés. Fő fájlok: `pipeline/recognizer.py`, `pipeline/orchestrator.py`, `pipeline/schemas.py`. |
| Nagy Zsolt – B | Qwen-prompt, Transformers/Ollama-backend, JSON-parser és validálás, újrapróba, allergénszabályok, címkeellenőrzés és magyar szótár. Fő fájlok: `pipeline/analyzer.py`, `pipeline/llm_backends.py`, `pipeline/hungarian.py`. |
| Szarvas Attila – C | Saját mintareceptadatok, SQLite-elérés, MiniLM-beágyazások, ajánlási szűrők és indoklás, tápértékszámítás, Streamlit-felület, előzmények és napi összeg. Fő fájlok: `data/db.py`, `pipeline/recommender.py`, `nutrition.py`, `app.py`. |

**Kapcsolódás:** Gaál Péter modulja `Recognition` eredményt ad át Nagy Zsolt elemzőjének. Az ebből készülő `DishAnalysis` alapján Szarvas Attila ajánlója alternatívákat keres; a felület a teljes lánc eredményét jeleníti meg. A felosztás nem utólag becsült munkaórákat jelent. A név szerinti leírást a tagoknak leadás előtt jóvá kell hagyniuk; az egyéni társértékelést nem helyettesíti.

### Amit az alkalmazás nem garantál

- **Teljes ételfelismerés:** csak 101 ismert osztály van; az eltérő fotó, tálalás vagy ismeretlen étel félrevezető találatot adhat.
- **A konkrét adag összetétele:** a Qwen tipikus receptet ír le. A kihagyott összetevőket a szabályok sem tudják biztosan visszaállítani.
- **Pontos tápértékmérés:** a mintarecept eltérhet a valódi terméktől, szósztól és főzési veszteségtől. A tömeget nem a képből becsüljük.
- **Allergénbiztonság:** nincs keresztszennyeződés-kezelés vagy személyre szabott allergiaprofil. Az eredmény nem egészségügyi tanács.
- **Általános minőségi garancia:** a felismerési mintakészlet kicsi, az ajánló kézi értékelése hiányzik. A hasonlóság nem valószínűség, a kisebb kcal pedig nem teljes egészségességi mutató.

### Következő, konkrét javítások

Elsőként a CSV újragenerálásának numerikus reprodukálhatóságát kell javítani és újratesztelni, majd elvégezni az 50 ajánlás emberi értékelését. Hasznos továbblépés a többféle ételfotó, a receptarányok pontosítása, külön vegetáriánus/vegán szűrő és allergiaprofil. A lényeges tapasztalat: a modellek mellé látható ellenőrzések és hibakezelés szükséges, nem elég önmagában a modellhívás.

<!-- PAGEBREAK -->

## 10. Felhasznált források és ellenőrizhető mellékletek

### Projektforrás és modellek

1. **Projektkód és README:** https://github.com/GPeter1987/nje-ai-basics-1 – a vizsgált változat `2628eb1`. A saját alkalmazáslogika a dokumentumban név szerint hivatkozott Python-modulokban ellenőrizhető.
2. **ViT ételfelismerő:** https://huggingface.co/nateraw/food – előre tanított Food-101-osztályozó.
3. **Qwen2.5-1.5B-Instruct:** https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct – strukturált ételleírás.
4. **Ollama-változat:** https://ollama.com/library/qwen2.5:1.5b – a dokumentált helyi próbák nyelvimodell-backendje.
5. **MiniLM:** https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 – az ajánló szövegbeágyazó modellje.

### Külső adatok, képek és kódkönyvtárak

6. **USDA SR28 alapanyagadatok:** https://fdc.nal.usda.gov/download-datasets/ ; az alkalmazott SR28-tükör: https://github.com/alyssaq/usda-sqlite/tree/master/data . A helyi részhalmaz `data/usda_ingredients.json`; a saját receptarányok `scripts/generate_seed.py`.
7. **Teszt- és demófotók:** tételes szerző-, forrás- és licencadatok a `samples/ATTRIBUTION.csv` és `eval_images/ATTRIBUTION.csv` fájlban. A pizzapélda képe: Fabryx98, *Pizza-napoletana.jpg*, Wikimedia Commons, **CC BY-SA 4.0**. Forrás: https://commons.wikimedia.org/wiki/File:Pizza-napoletana.jpg ; licenc: https://creativecommons.org/licenses/by-sa/4.0/ .
8. **Külső szoftverelemek:** Streamlit, PyTorch, Transformers, Sentence Transformers, Pillow, Pydantic, NumPy, pandas, pytest és Ruff; az SQLite a Python szabványos könyvtárán keresztül érhető el. A futtatási függőségeket a `requirements.txt`, a teszt- és stílusbeállításokat a `pyproject.toml` rögzíti.

Hivatalos eszközdokumentáció: https://docs.streamlit.io/ ; https://pytorch.org/ ; https://huggingface.co/docs/transformers/ ; https://www.sbert.net/ ; https://docs.pydantic.dev/ ; https://docs.pytest.org/ . Az előre tanított modelleket és a külső könyvtárakat nem saját modellfejlesztésként tüntetjük fel.

### A bemutatott munka és mérések mellékletei

| Fájl vagy mappa | Mit lehet ellenőrizni benne? |
| --- | --- |
| `docs/meresi_adatok/kornyezet.json` | A dokumentált helyi környezet pontos csomagverziói. |
| `docs/meresi_adatok/pizza_pelda.json` | Friss elemzés, tápérték, háromféle ajánlás és lépésnaplók. |
| `docs/meresi_adatok/felismeres/` | Felismerési jelentés és képenkénti mérési adatok. |
| `README.md`, `docs/C_modul.md`, `docs/TESZTELES.md` | Indítás, modulleírások, korábbi tesztelési tapasztalatok. |

A folyamatábrák a projektkód alapján készültek. A képernyőképek a korábbi dokumentált alkalmazáspróbából származnak; a napi összesítés külön demonstrációs adatbázist mutat. A képek szükség szerint átméretezve szerepelnek. A dokumentumszerkesztés AI-támogatással készült.

**Összegzés:** a megvalósítás egy működő, hárommodelles lánc saját adatfeldolgozással, ellenőrzésekkel és magyar felülettel. A dokumentum az elkészült munkát és a rögzített méréseket különíti el a még hátralévő hibajavítástól és kézi minőségértékeléstől.
