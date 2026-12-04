# Ételfelismerés (ViT / Food-101) – pontosságmérés

- Időpont: 2026-11-23 15:36
- Modell: `nateraw/food`
- Képek: `eval_images` – 60 db (54 Food-101, 6 egyéb, 0 hibás fájl)
- Bizonyossági küszöb: 50%

## Eredmények

| Mérőszám | Érték |
| --- | --- |
| Top-1 pontosság | 92.6% |
| Top-3 pontosság | 98.1% |
| Átlagos bizonyosság – helyes találat | 0.981 |
| Átlagos bizonyosság – hibás találat | 0.717 |
| Küszöb alatti (rákérdez) – Food-101 képek | 1.9% |
| Pontosság, ha a küszöb fölött van | 94.3% |
| Hibás, mégis küszöb fölötti | 3 db |
| Küszöb alatti – Food-101-en kívüli ételek | 50.0% |
| Átlagos futási idő képenként | 74.115 ms |

## A küszöb hatása

| Küszöb | Rákérdez (Food-101) | Pontosság a küszöb fölött | Rákérdez (egyéb étel) |
| --- | --- | --- | --- |
| 20% | 0.0% | 92.6% | 16.7% |
| 30% | 0.0% | 92.6% | 16.7% |
| 40% | 1.9% | 94.3% | 16.7% |
| 50% | 1.9% | 94.3% | 50.0% |
| 60% | 3.7% | 96.2% | 50.0% |
| 70% | 5.6% | 96.1% | 66.7% |
| 80% | 5.6% | 96.1% | 66.7% |

## Hibás felismerések

| Kép | Valódi | Felismert | Bizonyosság | Top-3-ban? |
| --- | --- | --- | --- | --- |
| bibimbap.jpg | bibimbap | peking_duck | 98% | igen |
| falafel.jpg | falafel | escargots | 51% | igen |
| gyoza.jpg | gyoza | french_toast | 38% | igen |
| nachos.jpg | nachos | hummus | 99% | nem |
