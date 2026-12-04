import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

import config
from container import start


@pytest.fixture
def cached_models(tmp_path, monkeypatch):
    paths = {}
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
    for index, (model, names) in enumerate(required.items()):
        root = tmp_path / str(index)
        for name in names:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("test", encoding="utf-8")
        paths[model] = root
    monkeypatch.setattr(
        "huggingface_hub.snapshot_download",
        lambda repo_id, allow_patterns, local_files_only: (
            str(paths[repo_id]) if local_files_only and allow_patterns else None
        ),
    )
    return paths


def test_complete_model_cache_allows_offline_start(cached_models):
    assert start.hf_models_cached()


def test_partial_model_cache_requires_download(cached_models):
    (cached_models[config.EMBEDDING_MODEL] / "model.safetensors").unlink()
    assert not start.hf_models_cached()


def test_absent_model_cache_requires_download(monkeypatch):
    from huggingface_hub.errors import LocalEntryNotFoundError

    def missing(**kwargs):
        raise LocalEntryNotFoundError("No cached snapshot")

    monkeypatch.setattr("huggingface_hub.snapshot_download", missing)
    assert not start.hf_models_cached()


def test_ollama_wait_accepts_valid_response(monkeypatch):
    monkeypatch.setattr(
        "requests.get",
        lambda *args, **kwargs: SimpleNamespace(
            raise_for_status=lambda: None, json=lambda: {"models": []}
        ),
    )
    start.wait_for_ollama("http://ollama:11434", timeout=0)


def test_ollama_wait_rejects_invalid_response(monkeypatch):
    monkeypatch.setattr(
        "requests.get",
        lambda *args, **kwargs: SimpleNamespace(
            raise_for_status=lambda: None, json=lambda: {"wrong": []}
        ),
    )
    with pytest.raises(RuntimeError, match="Ollama nem érhető el"):
        start.wait_for_ollama("http://ollama:11434", timeout=0)


@pytest.mark.parametrize("cached", [True, False])
def test_startup_orders_setup_and_exec_without_shell(tmp_path, monkeypatch, cached):
    events = []
    monkeypatch.setattr(config, "LLM_BACKEND", "ollama")
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "state" / "test.db")
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setattr(start, "wait_for_ollama", lambda url: events.append("ollama"))
    monkeypatch.setattr(start, "hf_models_cached", lambda: cached)

    def run_script(name, *arguments, env):
        events.append(name)
        if name == "download_models.py":
            assert (env.get("HF_HUB_OFFLINE") == "1") is cached
        else:
            assert env["HF_HUB_OFFLINE"] == "1"

    monkeypatch.setattr(start, "run_script", run_script)
    monkeypatch.setattr(
        start.subprocess, "run", lambda *args, **kwargs: SimpleNamespace(stdout="pytest==9.2.0\n")
    )
    executed = []
    monkeypatch.setattr(start.os, "execvpe", lambda *args: executed.append(args))
    assert start.main(["python", "-m", "streamlit", "run", "app.py"]) == 0
    assert events == ["ollama", "download_models.py", "build_db.py"]
    assert executed[0][0] == "python"
    assert executed[0][1] == ["python", "-m", "streamlit", "run", "app.py"]
    assert executed[0][2]["HF_HUB_OFFLINE"] == "1"
    assert (Path(config.DB_PATH).parent / "container-runtime.json").is_file()
    assert (Path(config.DB_PATH).parent / "installed-versions.txt").is_file()


def test_failed_model_setup_never_starts_app(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "LLM_BACKEND", "ollama")
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setattr(start, "wait_for_ollama", lambda url: None)
    monkeypatch.setattr(start, "hf_models_cached", lambda: False)

    def fail(*args, **kwargs):
        raise subprocess.CalledProcessError(1, "download_models.py")

    monkeypatch.setattr(start, "run_script", fail)
    executed = []
    monkeypatch.setattr(start.os, "execvpe", lambda *args: executed.append(args))
    with pytest.raises(subprocess.CalledProcessError):
        start.main(["python", "-m", "streamlit"])
    assert not executed


def test_missing_command_is_rejected():
    with pytest.raises(ValueError, match="Hiányzik"):
        start.main([])


def test_wrong_backend_is_rejected(monkeypatch):
    monkeypatch.setattr(config, "LLM_BACKEND", "transformers")
    with pytest.raises(ValueError, match="Ollama-backendet"):
        start.main(["python", "-m", "streamlit"])
