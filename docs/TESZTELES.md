# NutriLens – gyors tesztelési útmutató

## Kipróbálás a böngészőben

Nyisd meg: <http://127.0.0.1:8501>.

1. Az oldalsávban az **LLM-backend** legyen **Ollama**. Az Ollamának futnia kell,
   és a `qwen2.5:1.5b` modellnek letöltve kell lennie.
2. Első próbához válaszd a **Hasonló** ajánlási módot, és hagyd az adagot 250 g-on.
3. Töltsd fel a projekt `samples/pizza.jpg` képét.
4. Kattints az **1. Étel felismerése** gombra. Megjelenik az étel és a három
   legvalószínűbb jelölt. Téves vagy bizonytalan felismerésnél válassz másik ételt.
5. Kattints a **2. Elemzés és ajánlások** gombra. Az első modellbetöltés lassabb
   lehet. Sikeres futásnál megjelenik a tápérték, az AI-elemzés és az ajánlások.
6. A **Pipeline** fülön ellenőrizd a három modell bemenetét, kimenetét és idejét.
   Az elemzésnél a **Valódi LLM** friss modellhívást, a **Gyorsítótár** korábbi
   elemzést jelent. A **Tartalék elemzés** nem igazolja a Qwen sikeres működését.

## Rövid tesztlista

| Próba | Mit ellenőrizz? |
| --- | --- |
| `samples/pizza.jpg`, majd `hamburger.jpg` vagy `sushi.jpg` | A lánc lefut, nincs modellhiba vagy tartalék elemzés; van ajánlás. A felismerés nem garantáltan helyes. |
| Adag 250 g-ról 500 g-ra, majd új elemzés | A tápérték a kerekítési eltérésektől eltekintve megduplázódik. |
| Egészségesebb mód, új elemzés | Minden ajánlás kevesebb kcal/100 g értékű, mint a felismert étel mintareceptje. Ez nem általános egészségügyi minősítés. |
| Allergénmentes mód, új elemzés | A jelzett és adatbázisbeli allergének ki vannak szűrve. Kevés találatnál nem kötelező öt ajánlásnak lennie. Ez nem allergénmentességi garancia. |
| Mentés az előzményekbe | Az Előzmények fülön megjelenik az étkezés és frissül a napi összeg; ugyanazt az eredményt nem lehet kétszer menteni. |
| Magasabb bizonyossági küszöb | Ha a modell bizonyossága a küszöb alá kerül, a felület megerősítést kér. |
| `samples/toltott_kaposzta.jpg` | Food-101-en kívüli étel: téves, akár magabiztos felismerés is előfordulhat. Ezzel a rendszer korlátját lehet bemutatni. |

## Újraindítás PowerShellből

Az elkészült helyi környezetben:

```powershell
cd C:\Users\attil\Desktop\zh\AI
$env:NUTRILENS_LLM_BACKEND = "ollama"
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --browser.gatherUsageStats false
```

Ha a 8501-es port már foglalt, valószínűleg fut egy szerver. Ne indíts újabbat,
hanem nyisd meg a fenti címet. Saját terminálból indított szervert Ctrl+C-vel
tudsz leállítani.

## Automatikus tesztek

```powershell
cd C:\Users\attil\Desktop\zh\AI
.\.venv\Scripts\python.exe -m pytest -m "not slow" -q
$env:NUTRILENS_LLM_BACKEND = "ollama"
.\.venv\Scripts\python.exe -m pytest -m slow -q
```

Az első parancs modellhelyettesítőkkel ellenőrzi a program logikáját, a második
valódi modelleket használ. A gyors tesztek 2026. november 23-i, Python 3.11.9-es
futtatásában 195 teszt sikeres és 1 hibás volt: a receptadatok újragenerálásánál
kerekítési eltérés van. Részletek: `docs/KOVETELMENY_ELLENORZES.md`.

A környezet és a modellek telepítése után ugyanazon a napon **mind a 4 valódi
modelles teszt sikeres lett** Ollama-backenddel. Egy külön, friss pizza-próbában
valódi Qwen-elemzés és öt MiniLM-ajánlás készült, körülbelül 8 másodperc alatt.
