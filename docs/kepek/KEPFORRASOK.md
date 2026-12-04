# A dokumentáció képeinek forrásai

## Valódi alkalmazásképek

A `01_felulet.png`–`07_elozmenyek.png` képek 2026. november 23-án, a helyi
NutriLens Streamlit-felületéről készültek automatizált Edge-böngészővel.
A `01b_felulet_vagott.png` a kezdőképernyő vágott változata.
Egyes további képek is vágva és a dokumentumban átméretezve szerepelnek.
Nem generált felülettervek és nem AI által létrehozott ételfotók.

A bemutató külön, kizárólag erre a célra létrehozott adatbázissal futott.
Az előzményképen látható étkezés demonstrációs bejegyzés; nem a felhasználó
tényleges étkezési naplója. A teljes eredmény és az egyes részletképek eltérő
állapotokat mutathatnak (friss elemzés vagy cache).

### A beágyazott pizzafotó

- Cím: **Pizza-napoletana.jpg**.
- Szerző: **Fabryx98**.
- Forrás: https://commons.wikimedia.org/wiki/File:Pizza-napoletana.jpg
- Licenc: **Creative Commons Attribution-ShareAlike 4.0 International**.
- Licencszöveg: https://creativecommons.org/licenses/by-sa/4.0/
- A projektbeli eredeti: `samples/pizza.jpg`.
- A képen végzett művelet: a felület átméretezte, a képernyőképek egy része
  vágott vagy a dokumentumba illesztéskor átméretezett. A fotóra és annak
  adaptációira a fenti CC BY-SA 4.0 licenc alkalmazandó. A licenc nem
  jelent alkotói támogatást vagy a rendszer eredményeinek jóváhagyását.

A tesztkészlet többi fotójának szerzője és licence a
`samples/ATTRIBUTION.csv` és `eval_images/ATTRIBUTION.csv` állományban van.

## A dokumentációhoz készített ábrák

| Fájl | Tartalom |
| --- | --- |
| `08_architektura.png` | A ViT–Qwen–MiniLM lánc és a kapcsolódó komponensek |
| `09_adatbazis.png` | Az adatbázis három táblájának logikai feladata |
| `10_munkamegosztas.png` | A README szerinti név- és modulfelosztás |
| `11_ajanlasi_modok.png` | A három ajánlási mód feltételei |

Ezek az ábrák a dokumentáció összeállításakor, programozott rajzolással,
AI-támogatással készültek a projekt forráskódja és README-je alapján.
Nem külső ábrák átvételei.
