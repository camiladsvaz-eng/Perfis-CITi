"""Transforma linhas da planilha em perfis."""
from __future__ import annotations

from .colunas import CAMPOS, sugerir_mapeamento
from .leitura import Linha
from .models import Perfil
from .tempo import normalizar_entrada


def criar_perfis(linhas: list[Linha], mapeamento: dict[str, str] | None = None) -> list[Perfil]:
    """Cria um perfil por linha com nome.

    `mapeamento` é {cabeçalho: campo | 'extra' | 'ignorar'}. Sem ele, o
    mapeamento é sugerido pelas colunas e pelo conteúdo. Cabeçalho ausente do
    mapeamento vira campo extra.
    """
    if mapeamento is None:
        mapeamento = sugerir_mapeamento(linhas)

    perfis = []
    for linha in linhas:
        campos: dict[str, str] = {}
        extras: dict[str, str] = {}
        for cabecalho, valor in linha.items():
            destino = mapeamento.get(cabecalho, "extra")
            if not valor or destino == "ignorar":
                continue
            if destino in CAMPOS and destino not in campos:
                campos[destino] = valor
            else:
                extras[cabecalho] = valor
        if "nome" not in campos:
            continue  # linha sem nome não vira perfil
        if "email" in campos:
            campos["email"] = campos["email"].lower()
        if "entrada" in campos:
            campos["entrada"] = normalizar_entrada(campos["entrada"]) or campos["entrada"]
        perfis.append(Perfil(**campos, extras=extras))
    return perfis
