# NutriLens

## AI-alapú ételfelismerő és ajánló alkalmazás

Egyetemi projektdokumentáció – Mesterséges intelligencia alapjai

![1. ábra – A NutriLens teljes feldolgozási lánca. Saját szerkesztés a forráskód alapján.](kepek/08_architektura.png)

**Egy fotó. Három összekapcsolt AI-modell. Átlátható eredmények.**

| Csapattag | Dokumentált felelősségi terület |
| --- | --- |
| Gaál Péter | A modul: képfelismerés, közös integráció és folyamatnapló |
| Nagy Zsolt | B modul: LLM-elemzés, strukturált kimenet és utófeldolgozás |
| Szarvas Attila | C modul: ajánló, adatbázis, tápérték és felhasználói felület |

**Választott projekttípus:** legalább három AI-modellből álló feldolgozási lánc.

**Vizsgált verzió:** Git-commit `2628eb1` – `refact and corrections`.

**Dokumentáció és helyi ellenőrzés:** 2026. november 23.

Az alkalmazás oktatási demonstráció. Nem helyettesít orvosi, dietetikai vagy allergénbiztonsági tanácsadást.

<!-- PAGEBREAK -->

# Olvasói útmutató és tartalom

A NutriLens egy ételfotóból induló, helyben futtatható alkalmazás. A képfelismerés eredménye egy nyelvi modellhez kerül, amely strukturált ételleírást készít. Ebből egy beágyazó modell keres alternatívákat. A tápértéket külön, adatbázisból számoljuk, így a számítás és az AI által létrehozott leírás megkülönböztethető.

A dokumentum a megoldás felépítését, a választási szempontokat, a három csapattaghoz rendelt modulokat és a tényleges futtatási tapasztalatokat ismerteti. A leírás forrása a projektkód, a README, a meglévő moduldokumentáció és a helyi ellenőrzés. A név szerinti felelősségek a README munkamegosztását követik; nem utólag kitalált munkaórákon vagy személyes értékeléseken alapulnak.

| Fejezet | Téma | Oldal |
| --- | --- | --- |
| 1–3. | Probléma, projekttípus, üzemmódok és rendszerarchitektúra | 3–5. |
| 4–5. | Gaál Péter: képfelismerés és integráció | 6–7. |
| 6–7. | Nagy Zsolt: Qwen-elemzés, szabályok és magyar megjelenítés | 8–9. |
| 8–10. | Szarvas Attila: adatok, ajánló és felület | 10–12. |
| 11–13. | Felhasználói folyamat, Pipeline és előzmények | 13–15. |
| 14–15. | Munkamegosztás, telepítés és indítás | 16–17. |
| 16–18. | Tesztstratégia, mérések és konkrét eredmények | 18–20. |
| 19–20. | Korlátok, továbbfejlesztés és források | 21–22. |

**Az eredmények értelmezése.** A 2026. november 23-án újrafuttatott méréseket saját helyi ellenőrzésként jelöljük. A korábbi, csak a README-ben közölt Qwen-mérés külön szerepel. A sikeres teszt nem azonos a hibátlan felismeréssel vagy az ajánlások bizonyított táplálkozási megfelelőségével.

**Képek.** Az alkalmazásképek a valódi Streamlit-felületről, elkülönített bemutató-adatbázissal készültek. Az ott mentett étkezés demonstrációs adat. A folyamatábrák saját szerkesztésűek; az ételfotó és licence a forrásjegyzékben szerepel.

<!-- PAGEBREAK -->

# 1. A megoldandó probléma és a projekt célja

Egy ételfotó önmagában kevés ahhoz, hogy a felhasználó értelmezhető tápérték-információt és összehasonlítható alternatívákat kapjon. Először meg kell állapítani, milyen étel látható a képen. Ezt követően szükség van az étel jellemzésére, a megadott adag kezelésére és olyan alternatívák keresésére, amelyek valamilyen kiválasztott szempont szerint megfelelnek.

A projekt célja e lépések összekapcsolása egy átlátható, működő alkalmazássá. Nem általános táplálkozási szakértőt készítünk, hanem olyan oktatási rendszert, amely megmutatja a képfelismerő, a nyelvi és a beágyazó modell együttműködését. Fontos cél, hogy a felhasználó lássa, milyen adatból származik az eredmény, és bizonytalan felismerésnél beavatkozhasson.

## A fő felhasználói igények

- JPG-, PNG- vagy WEBP-formátumú ételfotó feltöltése, legfeljebb 10 MB méretben.
- Az étel és a három legvalószínűbb jelölt megjelenítése, bizonyossági értékekkel.
- Az adag megadása grammban; az alapérték 250 g, a megengedett tartomány 10–2000 g.
- Strukturált elemzés az összetevőkről, a konyháról, az elkészítésről és az ízprofilról.
- Hasonló, kisebb energiasűrűségű vagy a jelzett allergéneket kizáró alternatívák keresése.
- A feldolgozás ellenőrizhetősége és az étkezések kifejezett mentése.

## A megoldás határai

A felismerő 101 ételosztályt ismer. Nem végez ételtömeg-becslést a fényképből, ezért a grammértéket a felhasználó adja meg. A nyelvi modell tipikus receptet ír le: nem tudja bizonyítani, hogy a képen lévő konkrét adag pontosan milyen alapanyagokat tartalmaz.

Az alkalmazás saját, egyszerűsített mintarecept-adatbázist használ. Az energiatartalom ezért számított receptérték, nem a lefényképezett étel laboratóriumi mérése. E határok tudatos kimondása része a rendszer helyes használatának és a projekt szakmai bemutatásának.

<!-- PAGEBREAK -->

# 2. Választott projekttípus és működési módok

A kiírás három választható projekttípusa közül az **elsőt**, a legalább három AI-modellből álló feldolgozási láncot választottuk. A ViT eredményét a Qwen kapja meg, a Qwen strukturált elemzéséből pedig a MiniLM keresési szövege készül. Az összekapcsolás tényleges adatátadáson alapul; a modellek nem három különálló példaként jelennek meg.

Saját modell tanítása ennél az opciónál nem kötelező. Előre tanított modellekre építünk; a saját fejlesztés a feldolgozási folyamat, az ellenőrzések, az adatbázis, az ajánlási logika és az alkalmazás integrációja. Mikrovezérlőt nem alkalmazunk.

![2. ábra – A három ajánlási mód eltérő jelöltszűrése. Saját szerkesztés.](kepek/11_ajanlasi_modok.png)

## Három különböző fogalom

**Projekttípus:** a hárommodelles AI-lánc az egyetemi feladat választott kategóriája. **Ajánlási mód:** a felhasználó célját szabályozza; értéke Hasonló, Egészségesebb vagy Allergénmentes. **LLM-backend:** a Qwen futtatásának technikai megoldása, amely lehet Transformers vagy Ollama.

A helyi bemutatóhoz az **Ollama-backendet** állítottuk be. A gépen már elérhető volt az Ollama, a `qwen2.5:1.5b` változat letöltése körülbelül 1 GB, és a projektleírás szerint CPU-n kedvezőbb erőforrásigénnyel fut. A Transformers-változat továbbra is támogatott, de annak nagy Qwen-modelljét ezen a helyi próbán nem töltöttük le.

A három ajánlási mód nem három további AI-modell: ugyanannak a MiniLM-ajánlónak különböző szűrési feltételei. Ez a felépítés összehasonlíthatóvá és tesztelhetővé teszi a döntéseket.

<!-- PAGEBREAK -->

# 3. Rendszerarchitektúra és technológiák

A rendszer Python-modulokra bontott, helyben futtatható alkalmazás. A Streamlit a felületet biztosítja, az orchestrator pedig a felhasználói műveletekből modellhívásokat és feldolgozási lépéseket szervez. Az SQLite egyetlen helyi adatbázisban tárolja a recepteket, az elemzések gyorsítótárát és az előzményeket.

![3. ábra – Az AI-lánc és az adatbázis-alapú feldolgozás kapcsolata. Saját szerkesztés.](kepek/08_architektura.png)

| Réteg | Technológia vagy modul | Feladat |
| --- | --- | --- |
| Felület | Streamlit, pandas | Feltöltés, beállítások, eredmények és diagramok |
| Integráció | `pipeline/orchestrator.py` | Adatátadás, lépésenkénti időmérés és hibakezelés |
| Felismerés | ViT, Transformers, Pillow | Képellenőrzés és Food-101-osztályozás |
| Elemzés | Qwen2.5, Ollama / Transformers | Szöveges jellemzés strukturált kimenettel |
| Ajánlás | Sentence Transformers, NumPy | Beágyazások és koszinusz-hasonlóság |
| Adatok | SQLite, CSV, JSON, Pydantic | Tárolás, adatsémák, validálás |

A felismerő és az ajánló CPU-n fut. A Transformers-LLM megvalósítása rendelkezésre álló CUDA esetén GPU-t is választhat, az Ollama pedig a saját futtatókörnyezete alapján kezeli a hardvert. A helyi méréshez telepített PyTorch CPU-változat; ez önmagában nem állítja, hogy az Ollama is kizárólag CPU-t használt.

A modellfájlok előzetes letöltése után a rendszer helyi fájlokból is működtethető. Az offline használat külön ellenőrzendő körülmény: a jelen dokumentáció mérései nem hálózatleválasztási tesztek.

<!-- PAGEBREAK -->

# 4. Gaál Péter feladatrésze: képfelismerés

A README szerinti A modul egyik fő feladata az ételfotó megbízható fogadása és a felismerési eredmény egységes előállítása. A `pipeline/recognizer.py` a képet a modellhívás előtt ellenőrzi: elutasítja az üres, túl nagy, sérült vagy nem támogatott formátumú fájlokat. A telefonos képek EXIF-elforgatását figyelembe veszi, majd RGB-re alakítja a bemenetet.

![4. ábra – Valódi képfeltöltés és pizzafelismerés a felületen. A fotó szerzője Fabryx98, CC BY-SA 4.0; teljes forrás a 20. fejezetben.](kepek/02_felismeres.png)

A `nateraw/food` ViT-modell a Food-101 101 ételkategóriájára ad pontszámokat. A program sorba rendezi ezeket, és a legjobb három jelöltből `Recognition` objektumot készít. Ebben szerepel az ételkulcs, az angol és magyar név, a bizonyosság, a top-3 lista és a kép SHA-256 lenyomata.

Az alapértelmezett bizonyossági küszöb 50%. Ez alatt a felület jelzi a bizonytalanságot. A felhasználó a top-3 valamelyikét vagy a teljes Food-101-lista egyik ételét választhatja. A kézi javítás nem új képfelismerés: a program megőrzi az eredeti jelölteket, és külön jelöli a felhasználói döntést.

A modell lustán, az első szükséges híváskor töltődik be, és utána memóriában marad. Az A részhez tartozik a modellletöltő és a felismerést kiértékelő szkript is; a felismerés pontosságáról így nem csak szemléltető képek, hanem mérési eredmények is rendelkezésre állnak.

<!-- PAGEBREAK -->

# 5. Gaál Péter feladatrésze: integráció és naplózás

Az A rész másik lényeges eleme az `orchestrator.py`. Ez fűzi össze a három modellt, a tápértékszámítást és a hibakezelést. A felület két lépésben használja: először felismerést kér, majd a felhasználói megerősítés után indítja az elemzést és az ajánlást. Így a bizonytalan vagy téves ételnév javítható, mielőtt a további feldolgozás elindul.

## Közös interfészek

```python
recognize(image) -> Recognition
analyze(recognition, backend=None) -> DishAnalysis
recommend(analysis, mode, k=5) -> list[Recommendation]
compute_nutrition(dish_key, grams) -> Nutrition
```

A Pydantic-alapú sémák a csapattagok közös szerződését jelentik. A `Recognition` például 0 és 1 közötti bizonyosságot és csökkenő top-3 sorrendet vár. A `DishAnalysis` a nyelvi modell értelmezett eredménye, a `Recommendation` pedig egyetlen ajánlott étel megjelenítendő adatait tartalmazza.

## Lépésenkénti megfigyelhetőség

Minden feldolgozási lépéshez `StepLog` készül, amely rögzíti a nevet, a bemenetet, a kimenetet, az időtartamot, a hibát és az esetleges megjegyzést. Ezt a Pipeline fül mutatja. A struktúra lehetővé teszi annak ellenőrzését, hogy a Qwen tényleg a felismerésből, a MiniLM pedig az elemzésből dolgozott-e.

| Helyzet | Megoldás |
| --- | --- |
| Sérült kép vagy felismerési hiba | Nincs érdemi folytatás; a hiba bekerül a naplóba. |
| LLM-hiba | Jelölt tartalék elemzés használható; az eredmény nem tekinthető valódi Qwen-elemzésnek. |
| Hiányzó tápérték | Csak ténylegesen rendelkezésre álló AI-becslés esetén használható becslés. |
| Ajánlóhiba | Üres ajánláslista és megjeleníthető hibajelzés keletkezik. |

Az eredeti fejlesztést segítő stubok továbbra is léteznek. Ezért bemutatáskor a sikeres állapotjelzés mellett az elemzés forrását és a napló megjegyzéseit is ellenőrizni kell. A közös sémák és az orchestrator tesztjei külön vizsgálják a láncon belüli adatátadást.

<!-- PAGEBREAK -->

# 6. Nagy Zsolt feladatrésze: strukturált Qwen-elemzés

A B modul a felismert ételhez értelmezhető, géppel továbbfeldolgozható leírást készít. A választott modell a Qwen2.5-1.5B-Instruct. A projekt két futtatási utat támogat: Hugging Face Transformers és helyi Ollama. Mindkét út ugyanazt az alkalmazásszintű `DishAnalysis` kimenetet célozza.

## A prompt felépítése

A rendszerutasítás egyetlen JSON-objektumot kér, és a felismerési adatokat adatként, nem utasításként kezeli. Előírja az angol nyelvű mezőket, a kategóriák megengedett értékeit és a kiválasztott ételkulcs megtartását. A felhasználói rész az étel nevét és kulcsát, a bizonyosságot, a kézi választás állapotát és a top-3 jelölteket tartalmazza.

A prompt két few-shot példát használ: palacsintát és grillezett lazacot. Ezek bemeneten belüli minták, nem saját modelltréninget jelentenek. A cél, hogy a kis modell rövidebb és következetesebb struktúrát kövessen. A modell tipikus receptet ír le; a fénykép egyedi összetevőit nem látja, mert közvetlen bemenete a felismerés, nem a kép.

```json
{
  "dish": "pizza",
  "category": "main course",
  "cuisine": "Italian",
  "main_ingredients": ["dough", "tomato sauce", "cheese"],
  "cooking_method": "baked",
  "flavor_profile": ["savory"],
  "dietary_tags": ["vegetarian"],
  "description": "A typical pizza description."
}
```

A fenti részlet a kívánt struktúra szemléltetése, nem szó szerinti mérési kimenet. Az Ollama kérése JSON-sémát is kap, benne a kiválasztott ételkulcsot korlátozó felsorolással. A Transformers-út a prompt mellett az utólagos validálásra támaszkodik.

A parser kódkerítésből is képes JSON-t kinyerni, és egyes vesszővel elválasztott listákat tömbbé alakít. Hibás válasz esetén javító instrukcióval újrapróbálkozik; végső esetben jelölt adatbázis-alapú tartalék elemzést adhat. Más ételről szóló választ nem fogad el egyszerűen helyes eredményként.

<!-- PAGEBREAK -->

# 7. Nagy Zsolt feladatrésze: ellenőrzések és nyelvi megjelenítés

A kis nyelvi modell kimenete önmagában nem tekinthető ellenőrzött ténynek. A B modul ezért a strukturális validálás mellett tartalmi utófeldolgozást is végez. Az ételkulcsot egységesíti, a kategóriát normalizálja, az összetevőkkel ellentmondó diétás címkéket pedig kiszűri. A `Phở` és `pho` jellegű írásváltozatok kezelése csökkenti a felesleges újrahívásokat.

## Allergének az összetevőkből

A jelenlegi megoldás nem a Qwen saját allergénfelsorolását fogadja el. Az összetevőket szabályokkal rendeli az EU 14 fő allergénjéhez. A búzaliszt például gluténre, a sajt tejre utal. Kivételszabályok akadályoznak meg egyes nyilvánvaló téves találatokat: a kókusztej nem tehéntej, a rizsliszt nem búzaliszt, a mogyoróvaj pedig nem automatikusan tejtermék.

Ez a megoldás javítja az ellenőrizhetőséget, de nem pótolja a hiányzó összetevőket. Ha a modell általános vagy hiányos felsorolást ad, a szabályalapú eredmény is hiányos lehet. A felület ezt nem allergénmentességi garanciaként kommunikálja.

| Korábbi mérés a README szerint, 20 ételen | v1 prompt | v2 prompt |
| --- | --- | --- |
| Érvényes JSON | 20/20 | 19/20 |
| Pontos allergénegyezés | 0/20 | 10/19 |
| Allergénpontosság / fedés | 26% / 35% | 70% / 80% |
| Átlagos elemzési idő | 20,3 s | 13,7 s |

Ez korábbi, repóban közölt mérés, nem a jelen dokumentációhoz újrafuttatott allergénvizsgálat. Referenciája az adatbázis mintareceptje, nem laboratóriumilag ellenőrzött konkrét étel.

## Cache és magyar felület

A sikeres elemzést a program az ételkulcs, a backend, a modell és a promptverzió alapján gyorsítótárazza. Az ismételt eredmény forrása `cache`, az új generálásé `llm`, a tartaléké `fallback`. A cache nem képspecifikus, ezért azonos ételkulcshoz korábbi tipikus receptleírás térhet vissza.

Az elemzés angol marad a MiniLM miatt. A felületet ellenőrizhető angol–magyar szótár segíti; az ismeretlen kifejezések angolul maradnak. Ez nem új AI-modell és nem általános fordítószolgáltatás.

<!-- PAGEBREAK -->

# 8. Szarvas Attila feladatrésze: adatok és tápérték

A C modul biztosítja az ajánlható ételek adatbázisát és az adagra történő tápértékszámítást. A seedállomány 201 ételt tartalmaz: a Food-101 mind a 101 ételét és 100 további mintareceptet. Minden ételhez magyar és angol név, összetevők, allergének, címkék, keresési leírás és forrásadat tartozik.

![5. ábra – A három SQLite-tábla feladata és logikai kapcsolata. Saját szerkesztés.](kepek/09_adatbazis.png)

## Mi saját és mi külső adat?

A tápértékek USDA SR28 alapanyagrekordokra épülnek. A receptarányok saját, egyszerűsített oktatási összeállítások. A forrásmező az alapanyag NDB-azonosítóját és a 100 g-os receptben felhasznált tömegét is őrzi. Nem állítjuk, hogy az adatbázis 201 hitelesített készételmérést tartalmaz.

Egy tápanyag 100 g-ra jutó értéke az alapanyagértékek súlyozott összege. Az adag értéke: **tápérték(adag) = tápérték(100 g) × adag / 100**. A kcal egészre, a makrotápanyagok egy tizedesre kerekülnek. A számítás a tárolt alapértéket használja, nem a már kerekített kijelzőértéket.

A `build_db.py` előbb ellenőrzi a CSV mezőit és kiszámítja a beágyazásokat, majd tranzakcióban tölti fel a `foods` táblát. Az előzményeket és az elemzéscache-t az étellista újraépítése nem törli. Paraméterezett SQL-lekérdezések és explicit adatellenőrzések védik a tárolási műveleteket.

Az `is_estimate=false` csak azt jelenti, hogy nem LLM-es tápértékbecslés történt. Ettől a mintarecept-alapú adat még közelítő jellegű; ezt a felület külön felirattal jelzi.

<!-- PAGEBREAK -->

# 9. Szarvas Attila feladatrésze: MiniLM-ajánlómotor

A harmadik modell a `sentence-transformers/all-MiniLM-L6-v2`. Ez nem képet osztályoz és nem szöveges választ generál, hanem a szöveget 384 dimenziós vektorrá alakítja. Az adatbázis ételleírásainak vektorait előre kiszámítjuk; az aktuális keresés vektora a Qwen `DishAnalysis` objektumának mezőiből készül.

A keresési szövegbe az ételnév, a kategória, a konyha, az összetevők, az elkészítés, az ízprofil és a diétás címkék kerülnek. A magyar kifejezéseket a projekt szótára egységesíti angolra. Ez a kapcsolat bizonyítja a lánc harmadik szakaszát: az ajánló nem csak az eredeti ételnévből dolgozik, hanem a második modell elemzéséből.

## Hasonlóság és rangsorolás

A két vektor közelségét koszinusz-hasonlósággal mérjük: **cos(q, v) = (q · v) / (||q|| × ||v||)**. A rendszer csökkenő pontszám szerint rendezi a jelölteket, azonos pontszámnál pedig az ételkulcs biztosít következetes sorrendet. Legfeljebb öt ajánlást ad vissza; az eredeti étel minden módban kimarad.

| Mód | A rangsorolást megelőző feltétel |
| --- | --- |
| Hasonló | Az eredeti ételen kívüli jelöltek használhatók. |
| Egészségesebb | A jelölt kcal/100 g értéke szigorúan kisebb az eredetinél. |
| Allergénmentes | Az elemzés és az eredeti étel DB-allergénjeinek unióját kizárjuk. |

Az ajánló ellenőrzi a vektorok méretét, végességét, nemnulla jellegét és modellazonosítóját. Hiányzó vagy elavult vektoroknál adatbázis-újraépítést kér. Tartalék elemzésből nem enged allergénmentes ajánlást, ismeretlen elemzési allergénnél pedig hibával megáll a szűrés.

Az indoklás a közös összetevőket vagy címkéket és a 100 g-ra számolt kcal-eltérést mutatja. A százalékként megjelenített hasonlóság **nem valószínűség**. A diétás címkék itt a szemantikai keresést segítik, nem minden esetben kemény szűrők: egy vegetáriánus kiinduló ételhez allergénkizárásos módban húsétel is ajánlható.

<!-- PAGEBREAK -->

# 10. Szarvas Attila feladatrésze: magyar felhasználói felület

Az `app.py` Streamlit-alapú felületet valósít meg. Az oldalsávban a felhasználó az adagot, az ajánlási módot, a bizonyossági küszöböt és az LLM-backendet állíthatja. A fő tartalom három fülre oszlik: Elemzés, Pipeline és Előzmények. Ez a szerkezet elkülöníti a hétköznapi használatot a technikai ellenőrzéstől és a korábbi étkezések áttekintésétől.

![6. ábra – A NutriLens induló felülete, valódi böngészős képernyőkép. A bemutató Ollama-backendet használ.](kepek/01b_felulet_vagott.png)

A feltöltés után a felismerés külön gombbal indul. A második gomb az elemzést, a tápértékszámítást és az ajánlást futtatja. Ez a kétlépcsős folyamat teret ad a kézi javításnak, és egyértelműbbé teszi, mikor történik tényleges modellhívás.

A Streamlit munkamenetállapota tárolja a feltöltött kép lenyomatát, a felismerést, a beállításokat és az eredményt. A kép, az adag, az ajánlási mód, a kiválasztott étel vagy a backend változásakor a korábbi eredmény megfelelő része érvényét veszti. A felület így nem jelenít meg és nem ment el észrevétlenül korábbi beállításokhoz tartozó eredményt.

A modellbetöltések gyorsítótárazása csökkenti az ismételt várakozást. Hiba esetén a felület érthető üzenetet ad, például az Ollama indítását vagy az adatbázis felépítését kéri. A tápérték és az allergének mellett a szükséges korlátozó figyelmeztetések is megjelennek, nem csak a kedvező eredmények.

<!-- PAGEBREAK -->

# 11. Felhasználói folyamat és az eredmények értelmezése

A használat egy konkrét ételfotó feltöltésével indul. A bemutatóhoz a projekt `samples/pizza.jpg` képe használható. A felhasználó 250 g-os adagot és Hasonló módot választ, majd elindítja a felismerést. A mérési példában a ViT 91,51%-os pontszámmal pizzát jelölt meg; a következő jelöltek a bruschetta és a lasagne voltak.

![7. ábra – A valódi felületen megjelenő tápérték és AI-elemzés részlete. A képernyőkép egy külön demonstrációs futásból származik.](kepek/04_tapertek_elemzes.png)

A megerősítés után a Qwen strukturált ételleírást állít elő. A felület magyarul mutatja a rendelkezésre álló fordításokat, és lenyitható panelben az eredeti angol elemzést is elérhetővé teszi. A kategória és az összetevőlista nem a fényképezett adag hiteles összetételvizsgálata, hanem tipikus receptleírás.

| A friss mérési példa, 250 g pizza | Érték |
| --- | --- |
| Energia | 590 kcal |
| Fehérje | 20,7 g |
| Szénhidrát | 70,3 g |
| Zsír | 24,7 g |

A tápérték az adatbázis mintareceptjéből származik, nem a Qwen generálta. Ha a felhasználó 500 g-ra módosítja az adagot, új eredményt kell kérnie. A számított energia ekkor 1180 kcal; a többi értéknél a megjelenítési kerekítés miatt az egyszerű kijelzőérték-duplázás egy tizeddel eltérhet.

A képernyőképek és a külön mentett JSON-mérés nem ugyanannak a generálásnak a pillanatképei. A nyelvi modell változó szóhasználata eltérő ajánlási sorrendet is okozhat; a konkrét rangsor reprodukálásához a mérési JSON elemzését kell alapul venni.

<!-- PAGEBREAK -->

# 12. A Pipeline nézet és az ajánlások magyarázata

A Pipeline nézet a projekt bemutatásának egyik legfontosabb eszköze. Itt látszik, hogy melyik modell mit kapott bemenetként, milyen adatot adott tovább és mennyi ideig futott. A napló segít megkülönböztetni a felismerési, az elemzési, az adatbázis- és az ajánlási hibát.

![8. ábra – Valódi Pipeline-nézet. A képen gyorsítótáras elemzés szerepel; az idő nem egy friss Qwen-generálás késleltetése.](kepek/06_pipeline.png)

A lépések lenyitható paneljeiben JSON-formában jelennek meg az adatok. A második lépés bemenetének ételkulcsa megegyezik a kiválasztott felismeréssel. A harmadik modell bemenete a Qwen-elemzés, a választott ajánlási mód és a kért találatszám. A tápértékszámítás külön lépésként szerepel, mert nem negyedik AI-modell.

Minden ajánláskártya megjeleníti a nevet, a hasonlóságot, a kcal/100 g értéket, az energiaeltérést és az indoklást. Az energiaeltérés nem a választott adaghoz, hanem egységesen 100 g-hoz tartozik. A pontszámok és a forrásjelölések magyarázata nélkül a felhasználó könnyen túlértelmezné az eredményt.

Bemutatáskor a `source=llm` friss generálást, a `source=cache` korábbi valódi elemzés újrahasználatát jelzi. A `fallback` tartalék elemzés; ennek megjelenése nem bizonyítja a három valódi modell sikeres együttműködését.

<!-- PAGEBREAK -->

# 13. Előzmények és napi összesítés

Az előzménykezelés a C modulhoz tartozó, nem AI-alapú alkalmazásfunkció. Az eredmény csak kifejezett gombnyomásra kerül az adatbázisba. A felület egy eredményt új elemzés nélkül nem enged kétszer menteni; ez csökkenti a véletlen duplikációt, de nem általános, több felhasználós deduplikációs rendszer.

![9. ábra – Egy demonstrációs étkezés mentése utáni napi összesítés. A kép elkülönített, tesztelési adatbázisból készült.](kepek/07_elozmenyek.png)

A mentett rekord tartalmazza az időpontot, a kép hash-ét, az ételkulcsot, a felismerési bizonyosságot, az adagot és a kiszámolt tápértéket. A napi összeg a kiválasztott helyi naptári dátumhoz tartozó összes mentett étkezést összesíti. Nem csak a képernyőn megjelenített utolsó 200 sorból számol.

A napi nézet energia- és makrotápanyag-kártyákat, oszlopdiagramot és előzménytáblát mutat. Az ételek magyar nevét az adatbázis ételtáblájához történő kapcsolás adja; ha nincs név, az ételkulcs használható tartalékként. Az adatbázis megnyitásakor és lekérdezésekor keletkező hibát a felület külön kezeli.

## Adatkezelési megfontolások

Az előzményadatok helyben, SQLite-ban találhatók. A séma a kép lenyomatát tárolja, nem az eredeti képfájlt. Ettől még az étkezési napló személyes információt hordozhat, ezért bemutatóhoz célszerű szándékosan létrehozott mintabejegyzéseket használni.

A dokumentáció képeihez külön adatbázist építettünk és abban mentettünk egy pizzás mintabejegyzést. A felhasználó tényleges előzményeit nem használtuk fel. A jelenlegi program nem tartalmaz teljes felhasználóazonosítást, szerepkörkezelést vagy szerveroldali többfelhasználós adatvédelmi rendszert; elsődleges célja a helyi oktatási demonstráció.

<!-- PAGEBREAK -->

# 14. Csapatmunka: ki hogyan oldotta meg a feladatot?

A projekt három, egymáshoz illeszkedő felelősségi területre oszlik. A felosztás a README-ben szereplő A/B/C modulrendszert követi. A közös Pydantic-sémák biztosítják, hogy a külön fejlesztett részek összekapcsolhatók legyenek. Az alábbi összefoglaló a dokumentált felelősségeket és a kódban látható megoldásokat kapcsolja össze; az egyéni munkaráfordítást nem találja ki.

![10. ábra – A három csapattag dokumentált feladatköre. Saját szerkesztés a README alapján.](kepek/10_munkamegosztas.png)

| Csapattag | Megoldási módszer | Kapcsolódás a többiekhez |
| --- | --- | --- |
| Gaál Péter | ViT-osztályozás; képvalidálás; top-3 és kézi javítás; orchestrator; lépésnapló; felismerésmérés. | `Recognition` objektumot ad a B modulnak, majd a teljes lánc eredményét a felületnek. |
| Nagy Zsolt | Qwen-prompt és few-shot minták; strukturált generálás; JSON-validálás; újrapróba; allergénszabályok; magyar szótár. | Az A felismeréséből `DishAnalysis` készül, amelyet a C ajánlója használ. |
| Szarvas Attila | USDA-alapú mintareceptek; SQLite; MiniLM-beágyazások; szűrés és indoklás; tápérték; Streamlit; előzmények. | A B elemzését ajánlásokká alakítja, és az A által összefogott eredményeket megjeleníti. |

A saját hozzájárulás bemutatásához Gaál Péter egy képhiba vagy kézi javítás folyamatát, Nagy Zsolt egy JSON-válasz validálását és az allergénszabályt, Szarvas Attila pedig ugyanazon elemzés háromféle ajánlását és az adagszámítást tudja szemléltetni.

A csapattagoknak leadás előtt ellenőrizniük kell, hogy a név szerinti feladatleírás a tényleges munkájukat tükrözi-e. A társértékelést mindenki személyesen, konkrét tapasztalatok alapján készíti el; azt ez a technikai dokumentáció nem helyettesíti.

<!-- PAGEBREAK -->

# 15. Telepítés és reprodukálható indítás

A projekt Python 3.11 vagy újabb környezetet igényel. A helyi ellenőrzés Windows alatt, Python 3.11.9-cel történt. Érdemes virtuális környezetet használni, hogy a projekt függőségei ne keveredjenek más alkalmazások csomagjaival. Az alábbi PowerShell-parancsok a felhasználó gépén alkalmazott Ollama-alapú útvonalat mutatják.

```powershell
cd C:\Users\attil\Desktop\zh\AI
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen2.5:1.5b
.\.venv\Scripts\python.exe scripts/download_models.py --llm ollama
.\.venv\Scripts\python.exe scripts/build_db.py
$env:NUTRILENS_LLM_BACKEND = "ollama"
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Az Ollama alkalmazásnak vagy a helyi Ollama-szervernek futnia kell. A felület alapértelmezett címe `http://localhost:8501`. Ha az adatbázis még nincs felépítve, a képfeltöltés megjelenhet, de az elemzési folyamat nem áll készen. A beágyazások nélküli adatbázisépítés fejlesztési lehetőség; a valódi ajánlóhoz teljes építés szükséges.

| Helyi komponens | Ellenőrzött verzió |
| --- | --- |
| Python / PyTorch | 3.11.9 / 2.15.0+cpu |
| Transformers / Sentence Transformers | 5.24.0 / 6.3.0 |
| Streamlit / Pydantic | 1.67.0 / 2.14.4 |
| NumPy / pandas / pytest | 2.4.6 / 3.1.1 / 9.2.0 |

A verziók a helyi környezet pillanatfelvételét jelentik, nem új, rögzített telepítési előírást. A `requirements.txt` alsó verzióhatárokat használ, ezért egy későbbi telepítés eltérő csomagokat kaphat. A pontos változatok a `docs/meresi_adatok/kornyezet.json` fájlban is megtalálhatók. A letöltési figyelmeztetések és az első betöltés ideje nem feltétlenül alkalmazáshibák.

<!-- PAGEBREAK -->

# 16. Tesztstratégia és helyi ellenőrzések

A tesztelés több szinten történik. A gyors tesztek modellhelyettesítőket és ideiglenes adatbázist használnak, így a vezérlési logikát letöltés nélkül vizsgálják. A `slow` jelölésű tesztek valódi modelleket töltenek és futtatnak. A böngészős próba a felhasználói útvonalat, a külön kiértékelő szkriptek pedig a modelleredmények minőségét vizsgálják.

```powershell
.\.venv\Scripts\python.exe -m pytest -m "not slow" -q
$env:NUTRILENS_LLM_BACKEND = "ollama"
.\.venv\Scripts\python.exe -m pytest -m slow -q
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
```

| Ellenőrzés, 2026. november 23. | Eredmény és jelentés |
| --- | --- |
| Gyors tesztek | 195 sikeres, 1 hibás; 4 valódi modelles teszt kihagyva; 4,40 s. |
| Valódi modelles tesztek | 4 sikeres, Ollama-backenddel; 19,89 s. |
| Friss pizza-lánc, első próba | Valódi LLM, öt ajánlás, minden lépés sikeres; 8010,1 ms. |
| Streamlit AppTest, kész DB-vel | 0 kivétel, három fül, nincs adatbázishiány-jelzés. |
| Kódminőség | Ruff-ellenőrzés és formázás rendben a vizsgált 35 forrásfájlon. |
| Élő helyi szerver | Egészségellenőrzés: HTTP 200; böngészős felület elérhető. |

A tesztek többek között a képfájlok kezelését, a sémákat, a Qwen-válaszok feldolgozását, a cache-t, a szűrőket, a koszinusz-rangsorolást, az adagszámítást, a tranzakciókat és a felület állapotváltozásait ellenőrzik. A sikeres integrációs teszt azonban nem bizonyítja minden ajánlás tartalmi relevanciáját.

A gyors tesztekben 96 figyelmeztetés jelent meg. Ezek az ismételten felépített mintareceptek banánfagylalt- és pároltbrokkoli-adatainak 15%-nál nagyobb 4/4/9 kcal-eltéréséhez kapcsolódnak. Ezt a projekt külön dokumentálja; nem módosítja automatikusan a USDA-alapértékeket a közelítő képlet kedvéért.

<!-- PAGEBREAK -->

# 17. Felismerési pontosság: újrafuttatott mérés

A dokumentáció készítésekor újrafuttattuk a felismerés kiértékelését az `eval_images` könyvtáron. A készlet 60 képet tartalmaz: 54 Food-101-be tartozó ételt és 6 azon kívüli példát. A top-1 és top-3 pontosság nevezője az 54 ismert osztályú kép, nem a teljes 60 kép. Hibásan olvasható fájl nem volt.

```powershell
.\.venv\Scripts\python.exe scripts/evaluate_recognizer.py --images eval_images --out docs/meresi_adatok/felismeres
```

| Mérőszám, 50%-os küszöbnél | Új helyi eredmény |
| --- | --- |
| Top-1 / top-3 pontosság | 92,6% / 98,1% |
| Bizonytalan Food-101-képek aránya | 1,9% |
| Küszöb feletti felismerések pontossága | 94,3% |
| Hibás, mégis küszöb feletti felismerés | 3 kép |
| Küszöb alatti, ismeretlen osztályú ételek | 50,0% |
| Átlagos modellhívási idő képenként | 74,115 ms |

Az időmérés a kiértékelő szkriptben a betöltött modell felismerési hívását méri. Nem foglalja magában a teljes alkalmazás indulását, a Qwen-elemzést vagy az ajánlást. A modell a mérés előtt betöltődik; ezért ez az idő nem hasonlítható közvetlenül a teljes, első felhasználói kérés késleltetéséhez.

## Hibás példák és a küszöb tanulsága

| Valódi címke | Felismert étel | Bizonyosság, kerekítve |
| --- | --- | --- |
| Bibimbap | Pekingi kacsa | 98% |
| Falafel | Escargots | 51% |
| Gyoza | Francia pirítós | 38% |
| Nachos | Hummusz | 99% |

A magas pontszám nem garancia a helyes osztályra: a nachos a top-3-ban sem szerepelt. A 40%-ról 50%-ra emelt küszöb az ismert képeknél változatlan, 1,9%-os rákérdezés mellett az ismeretlen példák jelzését 16,7%-ról 50%-ra javította. A minta kicsi és osztályonként ritka; az eredmény nem általános, minden ételfotóra érvényes pontossági garancia.

<!-- PAGEBREAK -->

# 18. Konkrét példa: ugyanaz az étel három ajánlási módban

A dokumentációhoz egy új, friss Qwen-hívást is végeztünk a pizzaképen. Ebben a próba folyamatában a cache-olvasást csak memóriában megkerültük; az alkalmazás forráskódja nem változott. A lánc minden lépése sikeres lett, az elemzés forrása `llm`, a teljes naplózott idő 9267,2 ms. Ez egyetlen futás értéke, nem átlag vagy teljesítményígéret.

A Qwen olasz főételként jellemezte a pizzát, és tésztát, paradicsomszószt, sajtot, valamint zöldségeket sorolt fel. Az összetevőszabályok glutént és tejet jelöltek. Ugyanezt a rögzített elemzést adtuk mindhárom ajánlási módnak, ezért az alábbi eltérések a szűrés hatását mutatják, nem három külön nyelvimodell-válasz különbségét.

| Hasonló mód | kcal/100 g | Hasonlóság |
| --- | --- | --- |
| Paradicsomos tészta | 144,85 | 75,2% |
| Zöldséges lasagne | 128,55 | 74,3% |
| Fokhagymás kenyér | 327,80 | 73,9% |
| Ravioli | 117,75 | 73,5% |
| Spenótos tészta | 150,80 | 73,1% |

**Egészségesebb mód:** a fokhagymás kenyér kiesett, mert a pizza körülbelül 236,05 kcal/100 g értékénél energiadúsabb. A lista ötödik eleme lasagne lett, 169,8 kcal/100 g értékkel. A mód kizárólag az energiasűrűségre épülő feltételt garantálja, nem a teljes tápanyagprofil javulását.

**Allergénmentes mód:** töltött paprika, lencsével töltött paprika, steak, quinoasaláta és citromos csirke került az első öt helyre. A mintareceptekben a kizárt glutén és tej nem szerepel. A steak energiasűrűsége 250,35 kcal/100 g, tehát ez a mód nem jelenti automatikusan a kevesebb kalóriát, és nem garantál vegetáriánus ajánlást sem.

Az összes részletes pontszám, az eredeti elemzés, a lépésnaplók és az 500 g-ra számolt tápérték a `docs/meresi_adatok/pizza_pelda.json` fájlban található. A hasonlósági százalék szemantikai pontszám; nem annak valószínűsége, hogy az étel egészséges vagy allergiás személy számára biztonságos.

<!-- PAGEBREAK -->

# 19. Korlátok, hibák és továbbfejlesztési irányok

## A ténylegesen talált reprodukálhatósági hiba

A `test_seed_is_reproducible` teszt Python 3.11.9 alatt hibás. Az újragenerált CSV 44 tápértékmezője 0,001-del eltér a repóban tárolttól. Más mező nem változik. Diagnosztikai, csak memóriában végzett `math.fsum`-próbával a kimenet bájtról bájtra megegyezett az eredeti CSV-vel. Ez a lebegőpontos összegzés és kerekítés verzióérzékenységére utal; javítása és újratesztelése még hátravan. A programkódot a vizsgálat nem módosította.

## Szakmai és használati korlátok

- A zárt Food-101-osztályozó ismeretlen ételre is ismert címkét választ; a küszöb nem teljes ismeretlenétel-detektor.
- A Qwen tipikus receptet ír le. Nem látja a konkrét adag összes összetevőjét, a szabályok pedig csak a felsorolt összetevőkből következtetnek.
- A mintarecept tápértéke eltérhet a tényleges recepttől, terméktől, szósztól és főzési veszteségtől.
- Az allergénkizárás nem kezeli a keresztszennyeződést és nem személyre szabott allergiaprofil.
- A kisebb kcal/100 g nem egyenlő az általánosan egészségesebb étellel. A só, rost és további tápanyagok jelenleg nem döntési feltételek.
- Az ajánló 50 tételes kézi relevanciaértékelése a meglévő dokumentáció szerint még elvégzendő; precision@5 eredményt nem állítunk.

## Indokolt következő lépések

A reprodukálhatóságot stabil numerikus összegzéssel és rögzített tesztkörnyezettel érdemes javítani. Ezt követheti a kézi ajánlásértékelés, többféle ételfotóval végzett teszt és a mintareceptek ellenőrzése. Hasznos bővítés lenne a külön allergiaprofil, a vegetáriánus vagy vegán kemény szűrő, a kalibráltabb bizonytalanságjelzés és a részletesebb adatkezelés.

**Összegzés.** A rendszer működő hárommodelles láncot, érdemi saját integrációt és dokumentált munkamegosztást mutat be. A tesztek és a mérések ellenőrizhető bizonyítékot adnak, de nem teszik korlátlanná a megoldást. A bemutatóban minden csapattag a saját modulját és annak kapcsolódását ismertesse; a személyes társértékelés és a beadási adminisztráció külön feladat marad.

<!-- PAGEBREAK -->

# 20. Források, modellek és képlicencek

## Projekt és modellek

1. Projektforrás és README: https://github.com/GPeter1987/nje-ai-basics-1 – vizsgált commit: `2628eb1`.
2. ViT ételfelismerő: https://huggingface.co/nateraw/food – előre tanított Food-101-osztályozó.
3. Qwen2.5-1.5B-Instruct: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct – strukturált ételleírás.
4. Ollama modellváltozat: https://ollama.com/library/qwen2.5:1.5b – a helyi próba nyelvimodell-backendje.
5. MiniLM: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 – szövegbeágyazások.

## Adatok és felhasznált eszközök

6. USDA FoodData Central letöltések: https://fdc.nal.usda.gov/download-datasets/ ; SR28-tükör: https://github.com/alyssaq/usda-sqlite/tree/master/data . A helyi részhalmaz: `data/usda_ingredients.json`; a saját receptarányok: `scripts/generate_seed.py`.
7. Keretrendszerek: https://docs.streamlit.io/ ; https://huggingface.co/docs/transformers/ ; https://www.sbert.net/ ; https://docs.pydantic.dev/ ; https://pytorch.org/ ; https://docs.pytest.org/ . A további függőségek a `requirements.txt` fájlban vannak.
8. Meglévő projektdokumentáció: `docs/C_modul.md`, `docs/KOVETELMENY_ELLENORZES.md`, `docs/TESZTELES.md`. Az egyes algoritmusok saját alkalmazáslogikája a név szerint hivatkozott Python-modulokban ellenőrizhető.

## Képek és jogtulajdonosi megjelölések

9. A képernyőképeken megjelenő pizzafotó: **Fabryx98: Pizza-napoletana.jpg**, Wikimedia Commons. Forrás: https://commons.wikimedia.org/wiki/File:Pizza-napoletana.jpg . Licenc: **CC BY-SA 4.0**, https://creativecommons.org/licenses/by-sa/4.0/ . A fotó a felület által átméretezett alakban szerepel; a dokumentum a képernyőképek vágott és átméretezett változatait is használja. A fotóra és adaptációira a fenti licenc alkalmazandó.
10. A további tesztképek tételes szerző-, licenc- és forrásadatai: `samples/ATTRIBUTION.csv` és `eval_images/ATTRIBUTION.csv`. A képkészlet szabad licence nem jelenti azt, hogy minden kép azonos feltételekkel használható.
11. A folyamatábrák a projektkód alapján, a jelen dokumentációhoz készültek. Az alkalmazásképek valódi, elkülönített bemutatófuttatásból származnak; nem látványtervek. A Word- és PDF-változat gépi dokumentumszerkesztéssel, AI-támogatással készült.

**Ellenőrzési mellékletek:** `docs/meresi_adatok/kornyezet.json`, `pizza_pelda.json`, valamint a `felismeres/` mappa jelentése és mérési fájljai. A név szerinti munkamegosztást és a végleges beadási változatot a csapattagoknak jóvá kell hagyniuk. A dokumentum nem igazol nem rögzített munkaórát, Teams-jelentkezést vagy még el nem végzett kézi értékelést.
