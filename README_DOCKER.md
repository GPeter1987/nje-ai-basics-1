# NutriLens – indítás Dockerrel, külön Python-telepítés nélkül

Rövid, tanárnak szóló útmutató és ellenőrzési jegyzőkönyv:
[docs/DOCKER_TANARI_UTMUTATO.md](docs/DOCKER_TANARI_UTMUTATO.md).

## Mire van szükség?

- Működő Docker Desktop, **Linux containers** módban; Windows alatt jellemzően WSL 2-vel.
- Docker Compose v2 vagy újabb (`docker compose version`).
- Első alkalommal internet és több GB szabad tárhely. Tervezési ajánlás: 16 GB RAM,
  Dockernek legalább 8 GB memória és kb. 15 GB szabad tárhely; nem bemért minimum.
- A teljes projekt az itt található `Dockerfile`, `compose.yaml` és `container/` fájlokkal.

**Nem kell** külön Python, `.venv`, `.env` fájl, hostra telepített Ollama vagy GPU.
Az alapbeállítás Linux/amd64 CPU-s működésre készült. Más architektúra emulációja lassabb lehet.

## Egyparancsos indítás

A projekt gyökerében, ahol a `compose.yaml` található:

```powershell
docker compose up --build
```

Az első indítás felépíti a Python-image-et, elindít egy külön Ollama-konténert,
letölti és ellenőrzi a ViT, MiniLM és Qwen modelleket, majd felépíti a 201 ételes
adatbázist valódi beágyazásokkal. Csak ezután indul a felület. Ez első alkalommal
több perc; ne szakítsuk félbe csak azért, mert még nem nyílik meg az oldal.

**Felület: <http://localhost:8501>**. Az oldalsávban maradjon az **Ollama** backend.
A Transformers-futtatókód megmarad, de a konténeres előkészítés nem tölti le annak Qwen-változatát.

Háttérben indítás és várakozás a kész állapotra:

```powershell
docker compose up -d --build --wait --wait-timeout 3600
docker compose ps
docker compose logs -f app
```

A `logs -f` nézetből Ctrl+C-vel ki lehet lépni; a háttérben indított alkalmazás ettől még fut.

### Ha a 8501-es port már foglalt

PowerShellben, ugyanabban a terminálban:

```powershell
$env:NUTRILENS_PORT = "8503"
docker compose up --build
```

Ekkor a cím <http://localhost:8503>. Linux/macOS shellben ugyanez:
`NUTRILENS_PORT=8503 docker compose up --build`. A belső Streamlit-port mindig 8501.

## Mitől lesz hordozható?

- Rögzített Python-alapverzió, CPU-s PyTorch és csomagverziók (`container/requirements.lock`).
- Verziózott Ollama-image. Az alkalmazás a Compose-hálózat `ollama` szolgáltatását éri el;
  nem a tanár gépének `localhost:11434` címére támaszkodik.
- Az alkalmazás nem rootként fut. Csak a helyi gépen publikáljuk a felületet;
  az Ollama API-ja nincs a hostra kinyitva.
- Külön Docker-volume tárolja az adatbázist, a Hugging Face modelleket és az Ollama-modelleket.
  A beadott `data/nutrilens.db` és a készítő személyes előzményei nem kerülnek az image-be.
- Újraindításkor a meglévő modelleket használja, és az ételtáblát újraépíti az előzmények
  és az elemzéscache törlése nélkül. A cache-elt HF-modellek ellenőrzése és használata
  ilyenkor külső Hub-hívás nélkül történik.

A konténer azonos szoftverkörnyezetet céloz, **nem minden gépre szóló garancia**.
Hardver, Docker/WSL, hálózat és modellforrások elérhetősége továbbra is szükséges.
A modellek publikus azonosítóit használjuk: egy későbbi modellfrissítés, illetve
a nyelvi modell generálása miatt nem ígérünk szó szerint azonos AI-válaszokat.

## Ellenőrzés és tesztek

Ha az `app` állapota healthy:

```powershell
docker compose exec app python -m pip check
docker compose exec app python -m container.smoke_test
docker compose exec -e HF_HUB_OFFLINE=1 app pytest -m "not slow" -q -p no:cacheprovider
docker compose exec -e HF_HUB_OFFLINE=1 app pytest -m slow -q -p no:cacheprovider
```

Az eredeti kódban ismert egy CSV-újragenerálási teszthiba
(`test_seed_is_reproducible`, Python 3.11 alatt). A Docker ezt nem rejti el és
nem kapcsolja ki. A gyors tesztek hibakódját ezért a tényleges hibával együtt kell értelmezni.
A tesztfutások a konténer saját alkalmazásadatait használhatják; értékelési próbához
demonstrációs adatbázist használjunk, ne személyes étkezési naplót.

A `container.smoke_test` ezzel szemben külön, automatikusan eltávolított ideiglenes
adatbázist épít. Valódi modellekkel, friss Qwen-elemzéssel ellenőrzi a pizzapéldát,
a három ajánlási módot, a tápértékskálázást és a mentést. Az alkalmazás saját
előzményeibe nem ír. Siker esetén a JSON-kimenetben `"ok": true` látható.

Felületi próba: `samples/pizza.jpg`, 250 g, Hasonló mód; felismerés után külön
elemzés. Friss adatbázisnál a forrás `llm` legyen, ne `fallback`. A seed szerint
250 g pizza 590 kcal, 500 g 1180 kcal. Ellenőrizzük a Pipeline nézetet és az öt ajánlást is.

A futtatási verziók a konténer `/var/lib/nutrilens/installed-versions.txt` és
`container-runtime.json` fájljában is megmaradnak.

## Leállítás, újraindítás és adatmegőrzés

```powershell
docker compose down
docker compose up -d --wait --wait-timeout 3600
```

A sima `down` **nem törli** a modelleket és az előzményeket. Ne adjunk hozzá `--volumes`
vagy `-v` kapcsolót, ha az adatokat meg akarjuk őrizni. Meglévő image-ek és modellek mellett
nem kell mindent újratelepíteni. Hiányzó modellhez vagy image-hez ismét internet szükséges.

## Hibaelhárítás

- **Cannot connect / dockerDesktopLinuxEngine:** indítsuk el a Docker Desktopot és várjuk meg,
  hogy a Linux engine működjön. A WSL 2/virtualizáció engedélyezése rendszergazdai feladat lehet.
- **Port is already allocated:** használjuk a fenti `NUTRILENS_PORT` beállítást.
- **Killed / OOM:** adjunk több memóriát Dockernek, vagy zárjunk be más memóriaigényes alkalmazást.
- **Modellletöltési hiba:** nézzük meg a `docker compose logs app` kimenetét; ellenőrizzük a
  tárhelyet, az internetet, a proxyt, illetve a Hugging Face és az Ollama registry elérését.
  A hiba rendezése után: `docker compose up --build`.
- **Az első indítás még nem kész:** az app healthcheck 60 perc türelmi időt ad az előkészítésre.
  A logban az „Előkészítés kész” és a Streamlit URL-je jelzi az indítást.

## Beadás és GitHub

Ezek a fájlok helyi módosítások. A GitHub-link önmagában csak akkor adja át a Docker-megoldást,
ha a Docker-fájlok később ténylegesen bekerülnek a megosztott repóba. A fájlok elkészítése
és helyi tesztelése **nem jelent commitot vagy pusht**. A Docker-image és a modellek nagyok;
nem szükséges ezeket Teams-mellékletként beadni, a forrás és az útmutató alapján újraépíthetők.
