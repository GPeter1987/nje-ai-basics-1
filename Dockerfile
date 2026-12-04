FROM python:3.11.9-slim-bookworm@sha256:8fb099199b9f2d70342674bd9dbccd3ed03a258f26bbd1d556822c6dfc60c317

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HF_HOME=/var/cache/huggingface \
    TOKENIZERS_PARALLELISM=false \
    OMP_NUM_THREADS=4 \
    NUTRILENS_LLM_BACKEND=ollama \
    NUTRILENS_OLLAMA_URL=http://ollama:11434 \
    NUTRILENS_DB_PATH=/var/lib/nutrilens/nutrilens.db

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 nutrilens \
    && mkdir -p /var/lib/nutrilens /var/cache/huggingface \
    && chown -R nutrilens:nutrilens /var/lib/nutrilens /var/cache/huggingface

COPY requirements.txt ./
COPY container/requirements.lock ./container/requirements.lock
RUN python -m pip install --no-cache-dir pip==26.3 \
    && python -m pip install --no-cache-dir torch==2.15.0 -c container/requirements.lock --index-url https://download.pytorch.org/whl/cpu \
    && python -m pip install --no-cache-dir -r requirements.txt -r container/requirements.lock \
    && python -m pip check

COPY app.py config.py nutrition.py pyproject.toml ./
COPY pipeline/ ./pipeline/
COPY data/*.py data/*.csv data/*.json ./data/
COPY scripts/ ./scripts/
COPY samples/ ./samples/
COPY eval_images/ ./eval_images/
COPY tests/ ./tests/
COPY container/ ./container/

ENV HF_HUB_DISABLE_XET=1
USER nutrilens
EXPOSE 8501

ENTRYPOINT ["python", "-u", "container/start.py"]
CMD ["python", "-m", "streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true", "--browser.gatherUsageStats=false"]
