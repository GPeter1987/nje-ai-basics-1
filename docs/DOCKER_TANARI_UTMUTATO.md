# NutriLens – Docker-indítási útmutató

**Oktatói használatra • telepítés, működési próba és teszteredmények**

Forráskód: https://github.com/GPeter1987/nje-ai-basics-1

Készült: 2026. december 4. A dokumentum a Dockeres változat kipróbálásához készült. A hagyományos Python-telepítési útmutató helyett ezt az eljárást kell követni; a két módszert nem kell összekeverni.

## 1. Előfeltételek és a megfelelő projektmappa

A tanár gépére **csak működő Docker Desktop és böngésző szükséges**. Nem kell külön Python, `.venv`, `.env` fájl, Ollama-telepítés vagy videókártya. A Docker az alkalmazást és az Ollamát két külön Linux-konténerben futtatja.

| Előfeltétel | Mit kell ellenőrizni? |
| --- | --- |
| Docker Desktop | Telepítés: https://www.docker.com/products/docker-desktop/ . Windows alatt Linux containers mód és működő WSL 2/virtualizáció szükséges. |
| Architektúra | Az ellenőrzött változat Linux/amd64, CPU-s futtatásra készült. ARM-gépen az emuláció és a teljesítmény külön ellenőrzendő. |
| Erőforrás | Tervezési ajánlás: 16 GB rendszermemória, Dockernek legalább 8 GB memória és kb. 15 GB szabad tárhely. Nem bemért minimumok. |
| Első letöltés | Internet kell a Docker-image-ekhez és a modellekhez. Ez jelentős letöltés; lassabb kapcsolaton 10–30 percnél is tovább tarthat. |
| Projektfájlok | A teljes forráskód és mappaszerkezet kell, a friss Docker-fájlokkal együtt. Ez a PDF önmagában nem futtatható program. |

### A projekt beszerzése

A repót le lehet tölteni a GitHub oldaláról, vagy telepített Git esetén:

```powershell
git clone https://github.com/GPeter1987/nje-ai-basics-1.git
cd nje-ai-basics-1
```

Ha kész projektmappát kapott, azt nyissa meg. A megfelelő mappa az, amelyben az `app.py` és a `compose.yaml` közvetlenül megtalálható. Fájlkezelőből ebben a mappában nyisson PowerShellt; ne a dokumentumok mappájából indítson.

```powershell
Test-Path .\compose.yaml
Test-Path .\Dockerfile
Test-Path .\container\start.py
Test-Path .\container\requirements.lock
docker version
docker compose version
```

Mind a négy fájlellenőrzés eredménye **True** legyen, a `docker version` mutasson működő szervert is. A beadó feladata, hogy a megosztott repóban a dokumentumhoz tartozó legfrissebb Docker-fájlok legyenek: a helyi javítások nem kerülnek automatikusan a GitHubra.

A leírás a hibajavított indítóhoz tartozik: a `compose.yaml` fájlban `start_period: 60m`, a Dockerfile-ban `HF_HUB_DISABLE_XET=1`, a `container/start.py` cache-ellenőrzésében `allow_patterns=names` szerepel. Ha ezek hiányoznak, kérje a frissített forrásváltozatot.

<!-- PAGEBREAK -->

## 2. Indítás – a kipróbált parancsok

A következő két sort a projekt gyökerében, ugyanabba a PowerShell-ablakba másolja. Az útmutató **8503-as portot** használ, mert a készítő gépén a 8501/8502 már foglalt volt; ugyanezt a beállítást teszteltük.

```powershell
$env:NUTRILENS_PORT = "8503"
docker compose up -d --build --wait --wait-timeout 3600
```

**Mit csinál az első indítás?** Felépíti a rögzített Python-környezetet, elindítja a külön Ollama-szervert, letölti és ellenőrzi a ViT, MiniLM és Qwen modelleket, majd 201 ételből felépíti az adatbázist valódi beágyazásokkal. Csak az előkészítés után indul a Streamlit-felület.

Az első indítás alatt az oldal még nem feltétlenül nyílik meg. A parancs legfeljebb 60 percig vár a kész állapotra; ez várakozási keret, nem ígért futásidő. Lassú hálózatnál ellenőrizze a letöltési naplót. A modell ellenőrzésénél mindhárom lépéshez **OK** szükséges.

### A kész állapot ellenőrzése

```powershell
docker compose ps
docker compose logs --tail 40 app
```

Mind az `app`, mind az `ollama` szolgáltatás állapota **healthy** legyen. A naplóban az „Előkészítés kész” és a Streamlit indulása látható. A modellletöltés százalékai vagy a „Loading weights” sorok önmagukban nem hibák.

**A használható felület címe: http://localhost:8503**

Opcionális, géppel ellenőrizhető állapotpróba:

```powershell
(Invoke-WebRequest http://localhost:8503/_stcore/health -UseBasicParsing).Content
```

Elvárt válasz: **ok**. Ez a szerver indulását igazolja, nem helyettesíti a következő oldalon szereplő valódi AI-próbát.

### Ha másik port szükséges

A `NUTRILENS_PORT` értékét módosítsa egy szabad portra, majd futtassa ismét az indítóparancsot. A böngésző címében is az új portot használja. Az alkalmazás belső portja változatlanul 8501. Új terminálban a portváltozót ismét meg kell adni; `.env` fájl nem szükséges.

### Mi marad meg a gépen?

A Docker külön volume-okban tárolja az adatbázist, a Hugging Face modelleket és az Ollama-modelleket. A készítő mellékelt SQLite-fájlját és személyes előzményeit nem másoljuk az image-be. A már letöltött modellek a következő indításkor újra használhatók; hiányzó image vagy modell ismét hálózatot igényel.

<!-- PAGEBREAK -->

## 3. Működési próba és automatizált tesztelés

### Felületi ellenőrzés

1. Nyissa meg a http://localhost:8503 oldalt. Az oldalsávban maradjon az **Ollama** backend, az adag legyen **250 g**, az ajánlási mód **Hasonló**.
2. Töltse fel a projekt `samples/pizza.jpg` képét. Kattintson az **1. Étel felismerése**, majd a felismerés ellenőrzése után a **2. Elemzés és ajánlások** gombra. Szükség esetén kézzel válassza a pizzát.
3. Az első elemzés forrása **Valódi LLM / llm** legyen, ne `fallback`. Ismételt feldolgozásnál a `cache` elfogadható, de az nem friss Qwen-generálás.
4. A mellékelt receptadatokkal 250 g pizzára **590 kcal, 20,7 g fehérje, 70,3 g szénhidrát és 24,7 g zsír** várható. Hasonló módban öt ajánlás jelenjen meg.
5. A **Pipeline** fülön ellenőrizze a ViT → Qwen → MiniLM adatátadást. Változtassa az adagot 500 g-ra, és kérjen új eredményt: a pizza energiája 1180 kcal.
6. Próbálja ki a másik két ajánlási módot és egy demonstrációs étkezés mentését. Az **Előzmények** fülön legyen látható a bejegyzés és a napi összeg.

A generált leírás és az ajánlási sorrend változhat. Az „Egészségesebb” mód kisebb kcal/100 g feltételt jelent, nem általános egészségügyi minősítést. Az allergénszűrés oktatási funkció, nem allergénbiztonsági garancia.

### Egyparancsos valódi AI-próba

Futó, healthy konténereknél:

```powershell
docker compose exec app python -m container.smoke_test
```

Ez a konténerben, **külön ideiglenes adatbázissal, modellhelyettesítők nélkül** fut. Friss Qwen-elemzést kér, ellenőrzi a három ajánlási módot, a tápértékskálázást és a mentést. Az alkalmazás saját étkezési előzményeibe nem ír. Siker esetén a JSON-kimenetben többek között:

```json
{
  "ok": true,
  "dish": "pizza",
  "analysis_source": "llm",
  "kcal_250g": 590,
  "kcal_500g": 1180,
  "history_save": true,
  "isolated_database": true
}
```

További ellenőrzések:

```powershell
docker compose exec app python -m pip check
docker compose exec -e HF_HUB_OFFLINE=1 app pytest -m "not slow" -q -p no:cacheprovider
docker compose exec -e HF_HUB_OFFLINE=1 app pytest -m slow -q -p no:cacheprovider
```

A gyors tesztkörben ismert egy CSV-újragenerálási teszthiba; részletei a következő oldalon szerepelnek. A többi pytest-próba az alkalmazás konténeres elemzéscache-ét használhatja, ezért oktatási mintadatokkal teszteljünk.

<!-- PAGEBREAK -->

## 4. Ellenőrzési jegyzőkönyv és hibaelhárítás

**Helyi vizsgálat: 2026. december 4., Windows x64, Docker Desktop Linux/WSL 2, CPU-s futtatás.** A konténer Python 3.11.9-et és Ollama 0.40.19-et használ; a két alap-image tartalomazonosítóval, a Python-csomagok verzió szerint rögzítettek.

| Ténylegesen ellenőrzött terület | Eredmény |
| --- | --- |
| Indítás és állapot | Két healthy konténer, HTTP 200 / ok, nem root alkalmazásfelhasználó (UID 10001). |
| Csomagverziók | A lockfájl összes verziója egyezik; pip check: No broken requirements found. |
| Új HF-modellcache | Külön üres cache-ből ViT/MiniLM letöltés és valódi betöltés sikeres; a Qwen az első előkészítésben külön Docker-volume-ba töltődött. |
| Gyors automatizált tesztek | 205 sikeres, 1 ismert hibás teszt; a hiba lent név szerint feltüntetve. |
| Valódi modelles tesztek | Mind a 4 sikeres. |
| Friss pizzafeldolgozás | Valódi llm forrás, 250 g: 590 kcal, 500 g: 1180 kcal; mindhárom módban 5 ajánlás. |
| Valódi felületi próba | Három fül, 0 kivétel; felismerés, friss elemzés, mentés és adagmódosítás működik. |
| Konténerek újralétrehozása | down, majd up után az adatvolume és a DB-táblák tartalma megmaradt; a felület ismét healthy. |

**Ismert teszthiba:** `tests/test_c_data.py::test_seed_is_reproducible`. Python 3.11 alatt a CSV újragenerálásának lebegőpontos összegzése/kerekítése eltérést okoz. A gyors tesztparancs emiatt hibakóddal tér vissza. A hibát nem kapcsoltuk ki, és nem tekintjük sikeres tesztnek. A teljes AI-lánc és a felület külön ellenőrzése ettől még értékelhető.

Az indításnál feltárt problémák javítva: hosszú első letöltéshez 60 perces türelmi idő; a modellcache ellenőrzése csak a szükséges fájlokat kéri; a Dockeres letöltés HTTP-utat használ a Xet háttér helyett. A végleges helyi teszt ezekkel a beállításokkal történt.

### Gyakori hibák

| Jelenség | Teendő |
| --- | --- |
| Nincs Docker-szerver / dockerDesktopLinuxEngine | Indítsa el a Docker Desktopot; ellenőrizze a Linux containers módot, a WSL 2-t és a virtualizációt. |
| Hiányzik a compose.yaml | Rossz mappa vagy régi/hiányos forráscsomag. Lépjen a projekt gyökerébe, és kérje a legfrissebb Docker-fájlokat. |
| Foglalt a port | Módosítsa a `NUTRILENS_PORT` változót és a böngésző címét. |
| Letöltési hiba vagy lassú első indítás | Ellenőrizze az internetet, proxyt és szabad tárhelyet. Nézze meg: `docker compose logs --tail 80 app`. |
| Killed / OOM | Növelje Docker memóriakeretét, vagy zárjon be más nagy alkalmazásokat. |
| A felület megnyílik, de fallback az elemzés | Ez nem sikeres hárommodelles próba. Ellenőrizze a Pipeline hibáját és a modell-előkészítés eredményét. |

### Leállítás és újraindítás adatvesztés nélkül

```powershell
docker compose down
$env:NUTRILENS_PORT = "8503"
docker compose up -d --wait --wait-timeout 3600
```

**Ne használjon `-v` vagy `--volumes` kapcsolót**, ha meg akarja őrizni a modelleket és az előzményeket. A sima `down` után azok megmaradnak. Friss forráskód átvétele után az indításhoz ismét a `--build` kapcsolós parancsot használja.

**A vizsgálat határa:** a leírt helyi konténeres működést ellenőriztük, nem a tanár ismeretlen gépét és hálózatát. Az útmutató reprodukálható lépéseket és elvárt eredményeket ad, nem minden környezetre érvényes feltétlen garanciát.
