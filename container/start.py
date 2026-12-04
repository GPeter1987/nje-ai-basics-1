"""A modellek és az SQLite előkészítése, majd a Streamlit indítása Dockerben."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def wait_for_ollama(url: str, *, timeout: float = 120, interval: float = 2) -> None:
    import requests

    deadline = time.monotonic() + timeout
    last_error = ""
    while True:
        try:
            response = requests.get(f"{url.rstrip('/')}/api/tags", timeout=5)
            response.raise_for_status()
            if not isinstance(response.json().get("models"), list):
                raise ValueError("Hiányzó modellek az Ollama válaszában.")
            return
        except (requests.RequestException, ValueError, AttributeError) as exc:
            last_error = str(exc)
        if time.monotonic() >= deadline:
            raise RuntimeError(f"Az Ollama nem érhető el: {url}. {last_error}")
        time.sleep(interval)


def hf_models_cached() -> bool:
    """Csak teljes helyi modelleknél tiltjuk le a külső Hub-hívásokat."""
    from huggingface_hub import snapshot_download
    from huggingface_hub.errors import LocalEntryNotFoundError

    import config

    required = {
        config.RECOGNIZER_MODEL: ["config.json", "preprocessor_config.json", "pytorch_model.bin"],
        config.EMBEDDING_MODEL: [
            "config.json",
            "modules.json",
            "1_Pooling/config.json",
            "model.safetensors",
            "tokenizer.json",
            "tokenizer_config.json",
            "vocab.txt",
        ],
    }
    for model, names in required.items():
        try:
            snapshot = Path(
                snapshot_download(repo_id=model, allow_patterns=names, local_files_only=True)
            )
        except (LocalEntryNotFoundError, FileNotFoundError):
            return False
        if not all((snapshot / name).is_file() for name in names):
            return False
    return True


def run_script(name: str, *arguments: str, env: dict[str, str]) -> None:
    print(f"[NutriLens] {name} {' '.join(arguments)}", flush=True)
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / name), *arguments], cwd=ROOT, env=env, check=True
    )


def main(argv: list[str] | None = None) -> int:
    import config

    command = list(sys.argv[1:] if argv is None else argv)
    if not command:
        raise ValueError("Hiányzik az indítandó alkalmazás parancsa.")
    if config.LLM_BACKEND != "ollama":
        raise ValueError(
            "A Docker-indító az Ollama-backendet készíti elő: NUTRILENS_LLM_BACKEND=ollama."
        )

    Path(config.DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    print("[NutriLens] Várakozás a külön Ollama-konténerre…", flush=True)
    wait_for_ollama(config.OLLAMA_URL)
    env = os.environ.copy()
    if hf_models_cached():
        env["HF_HUB_OFFLINE"] = "1"
        print("[NutriLens] A ViT és MiniLM helyi cache-ből betölthető.", flush=True)
    else:
        env.pop("HF_HUB_OFFLINE", None)
        print(
            "[NutriLens] Első előkészítés: modellletöltés szükséges, ez több perc is lehet.",
            flush=True,
        )

    # Meglévő szkripteket használunk, nem másoljuk le az AI/adatbázis-logikát.
    run_script("download_models.py", "--llm", "ollama", env=env)
    env["HF_HUB_OFFLINE"] = "1"
    run_script("build_db.py", env=env)

    # A fő csomagok teljes pillanatképe diagnosztikához; nem titkos környezeti változók.
    freeze = subprocess.run(
        [sys.executable, "-m", "pip", "freeze"], check=True, capture_output=True, text=True
    )
    state = {
        "python": sys.version,
        "backend": "ollama",
        "models": [config.RECOGNIZER_MODEL, config.OLLAMA_MODEL, config.EMBEDDING_MODEL],
    }
    state_dir = Path(config.DB_PATH).parent
    (state_dir / "container-runtime.json").write_text(
        json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (state_dir / "installed-versions.txt").write_text(freeze.stdout, encoding="utf-8")

    print("[NutriLens] Előkészítés kész. A Streamlit indítása…", flush=True)
    os.chdir(ROOT)
    os.execvpe(command[0], command, env)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"[NutriLens] Sikertelen előkészítés: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(1) from exc
