"""Valódi ViT–Qwen–MiniLM próba elkülönített, ideiglenes adatbázissal.

Futtatás kész konténereknél: docker compose exec app python -m container.smoke_test
Nem ír az alkalmazás étkezési előzményeibe és nem használ modellhelyettesítőket.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path


def main() -> None:
    # A config importja ELŐTT állítjuk be a folyamat saját adatbázisát.
    with tempfile.TemporaryDirectory(prefix="nutrilens-smoke-") as temporary:
        os.environ["NUTRILENS_DB_PATH"] = str(Path(temporary) / "smoke.db")
        os.environ["NUTRILENS_LLM_BACKEND"] = "ollama"
        os.environ["HF_HUB_OFFLINE"] = "1"

        import config
        from data import db
        from nutrition import compute_nutrition
        from pipeline import orchestrator, recommender
        from scripts.build_db import build_database

        assert build_database() == 201
        result = orchestrator.run_pipeline(
            config.SAMPLES_DIR / "pizza.jpg", grams=250, mode="similar", llm_backend="ollama"
        )
        assert result.ok, [(step.name, step.error) for step in result.steps]
        assert all(step.note is None for step in result.steps), "Helyettesítő lépés futott."
        assert result.recognition and result.recognition.key == "pizza"
        assert result.analysis and result.analysis.source == "llm", "Nem friss Qwen-elemzés."
        assert result.nutrition and result.nutrition.kcal == 590
        assert not result.nutrition.is_estimate
        assert len(result.recommendations) == 5

        original = db.get_food("pizza")
        assert original
        excluded = set(original["allergens"]) | set(result.analysis.allergens)
        healthier = recommender.recommend(result.analysis, mode="healthier")
        allergen_free = recommender.recommend(result.analysis, mode="allergen_free")
        assert healthier and all(item.kcal_100g < original["kcal_100g"] for item in healthier)
        assert allergen_free and all(
            not (set(db.get_food(item.key)["allergens"]) & excluded) for item in allergen_free
        )
        assert compute_nutrition("pizza", 500).kcal == 1180
        assert not db.list_history()
        db.save_history(result.recognition, result.nutrition)
        assert len(db.list_history()) == 1
        assert db.daily_summary()["kcal"] == 590
        print(
            json.dumps(
                {
                    "ok": True,
                    "dish": result.recognition.key,
                    "confidence": result.recognition.score,
                    "analysis_source": result.analysis.source,
                    "kcal_250g": result.nutrition.kcal,
                    "kcal_500g": 1180,
                    "recommendations": {
                        "similar": len(result.recommendations),
                        "healthier": len(healthier),
                        "allergen_free": len(allergen_free),
                    },
                    "history_save": True,
                    "isolated_database": True,
                    "total_ms": result.total_ms,
                },
                ensure_ascii=False,
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
