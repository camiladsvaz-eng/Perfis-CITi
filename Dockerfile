FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PERFIS_DADOS=/data \
    PORT=8000

WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install .

# Banco e fotos ficam em /data. No Railway, monte um disco persistente nesse caminho
# pelo painel do serviço; sem ele, os dados somem a cada deploy.
EXPOSE 8000

# O próprio "perfis servir" lê $PORT (o Railway sobrescreve o 8000) e escuta em 0.0.0.0,
# então não depende de expansão de variável pelo shell.
CMD ["perfis", "servir"]
