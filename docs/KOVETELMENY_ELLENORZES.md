# NutriLens – a projektkiírás követelményeinek ellenőrzése

Ellenőrzés dátuma: 2026. november 23.  
Vizsgált Git-commit: `2628eb1` (`refact and corrections`).

## Összegzés

A forráskód és a dokumentáció alapján a megoldás **illeszkedik az 1. választható
projekttípushoz: legalább három, egymás eredményére épülő AI-modellből álló lánc**.
Nem három független modellbemutató. A saját integráció, adatfeldolgozás, felület,
ellenőrzések és tesztek alapján nem pusztán egyetlen modellhívás vagy változtatás
nélkül átvett példaprogram.

**A teljes beadási megfelelőség feltételes:** a valódi modellekkel működő rendszert
be kell mutatni, a végleges dokumentációt le kell adni, az egyéni hozzájárulást és
a csapattársi értékelést pedig a hallgatóknak kell igazolniuk. Ez az ellenőrzés
nem helyettesíti az oktatói értékelést.

## Követelményenkénti értékelés

| Követelmény | Állapot | Bizonyíték / megjegyzés |
| --- | --- | --- |
| Világos probléma és cél | Megvan | Ételfotó felismerése, strukturált elemzés, adagra számolt tápérték és alternatívák; `README.md`. |
| Legalább három AI-modell | Megvan a kódban | `nateraw/food` (ViT), `Qwen/Qwen2.5-1.5B-Instruct`, `sentence-transformers/all-MiniLM-L6-v2`; `config.py`. |
| Egymásra épülő feldolgozás | Megvan a kódban | `pipeline/orchestrator.py`: Recognition → analyzer → DishAnalysis → recommender. A Qwen promptja a felismerést kapja; a MiniLM lekérdezése az elemzés mezőiből készül. |
| Érdemi saját fejlesztés | Azonosítható | Orchestrator és lépésnapló, Pydantic-validálás, újrapróbálkozás, allergénszabályok, ajánlási szűrők, saját receptarányokból előállított adatbázis, magyar felület, előzmények és tesztek. Az egyéni szerzőséget ez önmagában nem igazolja. |
| Működő alkalmazás | Helyben igazolt, Ollama-backenddel | A későbbi futtatási próbában a teljes ViT–Qwen–MiniLM lánc lefutott; a pizza képen valódi, nem cache- vagy tartalék Qwen-elemzés és öt ajánlás keletkezett. A Streamlit indulási próbája kivételmentes. |
| Tesztelés és eredmények | Igazolt tesztfutások, egy gyors teszthibával | 195 gyors teszt sikeres, 1 hibás; a későbbi valódi modelles próbában mind a 4 `slow` teszt sikeres. A dokumentációhoz a felismerésmérést is újrafuttattuk: 54 ismert osztályú képen top-1 92,6%, top-3 98,1%. Az ajánló kézi értékelése a dokumentáció szerint még elvégzendő. |
| Hibák és korlátok ismertetése | Megvan | Food-101 korlát, kis LLM hibái, mintarecept-alapú tápérték, allergénkockázatok; `README.md`, `docs/C_modul.md` és a felület figyelmeztetései. |
| 2–3 fős csapat és munkamegosztás | Dokumentálva | README: Gaál Péter – vision/integráció; Nagy Zsolt – LLM; Szarvas Attila – ajánló/adat/UI. A saját munkát minden tagnak személyesen is be kell tudnia mutatni. |
| Rövid projektdokumentáció | Tartalma nagyrészt megvan | `README.md` és `docs/C_modul.md` együtt lefedi a cél, technológia, folyamat, fejlesztések, tesztek, korlátok és munkamegosztás jelentős részét. Javasolt egységes, néhány oldalas végleges dokumentumként összeállítani. |
| Külső források megjelölése | Jelentős részben megvan | Modellazonosítók, USDA-források, `eval_images/ATTRIBUTION.csv`, `samples/ATTRIBUTION.csv`. A végleges dokumentumban legyen egyértelmű modell- és külsőkód-forráslista is. |
| Teams-jelentkezés, beadási határidő, bemutatás, társértékelés | Nem ellenőrizhető a repóból | Ezek külső adminisztratív vagy személyes teljesítések; hiányuk a repóból nem bizonyítja, hogy nem történtek meg. |

## Helyben végzett technikai ellenőrzések

- A tároló klónozva: `C:\Users\attil\Desktop\zh\AI`.
- A projekt megnyitására a VS Code parancsa sikeresen lefutott.
- Elkülönített `.venv` készült Python 3.11.9-cel a vizsgálathoz.
- `python -m ruff check .`: sikeres.
- `python -m ruff format --check .`: sikeres, 35 fájl megfelelően formázott.
- `git diff --check`: sikeres a klónozott forrásokon.
- `python -m pytest -m "not slow" -q`: **195 sikeres, 1 hibás, 4 valódi modelles
  teszt nem került kiválasztásra**, 4,40 másodperc alatt.
- A tesztfutás 96 figyelmeztetése a banánfagylalt és a párolt brokkoli
  dokumentált, 15%-nál nagyobb 4/4/9 kcal-eltéréséhez kapcsolódik; több teszt
  ismételten ellenőrzi ugyanazokat az adatokat.
- Az első ellenőrzés modellletöltés nélküli volt; az alábbi, későbbi futtatási
  próbához már elkészült a teljes környezet is.

### Későbbi futtatási próba ugyanazon a napon

- CPU-s PyTorch és a teljes `requirements.txt` telepítve a helyi `.venv`-be.
- ViT és MiniLM letöltve a Hugging Face gyorsítótárába; `qwen2.5:1.5b` letöltve
  a már futó Ollamába. A Transformers-backend nagy Qwen-modelljét nem töltöttük le.
- `scripts/build_db.py`: 201 étel betöltve, valódi MiniLM-beágyazásokkal.
- ViT betöltési próba: 101 osztály, a címkék egyeznek. Ollama Qwen válaszpróba: sikeres.
- Friss, cache-t kihagyó `samples/pizza.jpg` próba: `recognized="pizza"`,
  `analysis.source="llm"`, 250 g-ra 590 kcal, öt ajánlás. Minden lépés sikeres,
  nincs tartalékérték vagy helyettesítő; naplózott összidő 8010,1 ms.
- `NUTRILENS_LLM_BACKEND=ollama` mellett `pytest -m slow -q`:
  **4 sikeres**, 19,89 másodperc alatt. Ez működési integrációs próba,
  nem átfogó pontosság- vagy relevanciamérés.
- Valódi adatbázissal Streamlit AppTest indulási próba: 0 kivétel, három fül,
  nincs hiányzó adatbázisra figyelmeztetés.
- Az élő helyi szerver egészségellenőrzése HTTP 200, címe
  <http://127.0.0.1:8501>; a böngészőmegnyitási parancs sikeresen lefutott.
- A korábban talált CSV-reprodukálhatósági hibát ez nem javítja; az
  alkalmazáskód továbbra is változatlan.
- A későbbi, részletes dokumentációhoz külön bemutató-adatbázis és valódi
  böngészős képernyőképek készültek. A felismerés újramérésének eredményei:
  `docs/meresi_adatok/felismeres/`. A friss pizzapélda és ugyanazon elemzés
  három ajánlási módja: `docs/meresi_adatok/pizza_pelda.json`.

### Talált hiba: verzióérzékeny adatfájl-generálás

- Hibás teszt: `tests/test_c_data.py::test_seed_is_reproducible`.
- A `scripts/generate_seed.py:302–303` lebegőpontos `sum` eredményét három
  tizedesre kerekíti. Python 3.11.9 alatt az újragenerált CSV 44 tápértékmezője
  tér el a tárolóban lévőtől, mezőnként 0,001-del. A 201 sor, a nem numerikus
  adatok és a forrásmegjelölések egyeznek.
- Diagnosztikai próbában, kizárólag memóriában `math.fsum`-ra cserélt összegzéssel
  a generált CSV **bájtról bájtra megegyezett** a tárolóban lévővel. Az eredeti
  forráskódot és adatfájlt nem módosítottuk.
- Ez összegzési/kerekítési reprodukálhatósági hiba, nem bizonyított
  alkalmazásindítási hiba. Mivel a projekt Python 3.11+-t ígér, érdemes stabil
  összegzéssel javítani, majd újrafuttatni a teszteket. A teszt egyszerű
  kikapcsolása nem megfelelő javítás.

## Beadás és bemutatás előtti teendők

1. **A talált reprodukálhatósági hiba javítása**, majd a gyors tesztek ismétlése.
2. **Teljes valódi lánc kipróbálása a bemutató gépén.** A README szerint telepítsétek
   a teljes `requirements.txt`-t, építsétek fel az adatbázist, majd futtassátok a
   `pytest -m slow` teszteket és a Streamlit-felületet. Érdemes a modelleket előre
   letölteni, és az offline működést külön ellenőrizni.
3. **A valódi modellműködés ellenőrzése.** Az elemzés ne `fallback` legyen;
   legalább egy friss, nem gyorsítótáras Qwen-futtatást is mutassatok be, továbbá
   a MiniLM valós ajánlásait. A Pipeline fülön látszódjanak az átadott adatok.
   Az általános integrációs teszt `result.ok` vizsgálata önmagában nem zárja ki
   minden esetben a tartalék elemzést (`tests/test_orchestrator.py`).
4. **Az ajánlások kézi relevanciaértékelése.** A
   `scripts/evaluate_recommender.py` exportját valódi emberi értékeléssel töltsétek
   ki, majd mellékeljétek az összesítést. Ez hasznos bizonyíték a tesztelésre,
   de a kiírás nem követel meg kifejezetten precision@5 mutatót.
5. **Végleges, egységes dokumentáció.** Foglaljátok össze az A/B/C részt,
   a ténylegesen elvégzett munkát tagonként, a tesztkörnyezetet, a méréseket,
   a korlátokat és a forrásokat. A régebbi állapotjelentésekből legyen világos,
   mi a jelenlegi állapot. A mostani ellenőrző jegyzőkönyv ezt nem helyettesíti.
6. **Bemutató és egyéni adminisztráció.** Legyen példa sikeres és hibás vagy
   bizonytalan felismerésre, mindenki készüljön a saját részéből, és ellenőrizzétek
   a Teams-jelentkezést, a beadási időpontot, valamint az egyéni társértékelést.

## Fontos értelmezés

Az 1–3. projekttípusok választható alternatívák: ehhez a projekthez nem kell
mikrovezérlő, saját modell tanítása vagy szenzoradat-gyűjtés. Az előre tanított
modellek alkalmazását az 1. típus kiírása nem tiltja. Az allergénszűrés oktatási
funkció; nem alkalmas egészségügyi vagy allergénmentességi garancia adására.
