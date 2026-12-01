FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PERFIS_DADOS=/data

WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install .

# Banco e fotos ficam em /data. Monte um volume nesse caminho para não perder nada a cada deploy.
VOLUME ["/data"]
EXPOSE 8000

# $PORT é definido pelo Railway/Render; localmente cai em 8000.
CMD ["sh", "-c", "uvicorn perfis.api:criar_app --factory --host 0.0.0.0 --port ${PORT:-8000}"]
