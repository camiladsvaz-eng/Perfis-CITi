"""Diferencia as colunas da planilha, mesmo com nomes diferentes.

Três camadas, da mais para a menos certa:
1. nome exato conhecido (APELIDOS);
2. palavra-chave dentro do cabeçalho ("E-mail institucional" -> email);
3. conteúdo das células (uma coluna cheia de "2022.1" é a entrada).
"""
from __future__ import annotations

import re
import unicodedata
from difflib import get_close_matches

from .leitura import Linha
from .tempo import parse_entrada

CAMPOS = ["nome", "email", "telefone", "cargo", "area", "periodo", "entrada"]

ROTULOS = {
    "nome": "Nome",
    "email": "E-mail",
    "telefone": "Telefone",
    "cargo": "Cargo",
    "area": "Área",
    "periodo": "Período cursando",
    "entrada": "Entrada no CITi",
}

# campo do Perfil -> nomes de coluna aceitos (já normalizados)
APELIDOS: dict[str, set[str]] = {
    "nome": {"nome", "nome completo", "name", "full name", "membro", "colaborador", "pessoa"},
    "email": {"email", "e-mail", "e mail", "correio eletronico", "email institucional"},
    "telefone": {"telefone", "celular", "fone", "whatsapp", "phone"},
    "cargo": {"cargo", "funcao", "role", "position", "titulo", "posicao"},
    "area": {"area", "departamento", "setor", "equipe", "diretoria", "department", "team", "squad"},
    "periodo": {
        "periodo", "periodo atual", "periodo cursando", "semestre atual",
        "semestre cursando", "periodo da graduacao", "periodo na faculdade",
    },
    "entrada": {
        "entrada", "ano de entrada", "semestre de entrada", "periodo de entrada",
        "ingresso", "ano de ingresso", "semestre de ingresso", "periodo de ingresso",
        "data de entrada", "entrada no citi", "entrou em", "ingressou em",
    },
}

# palavras-chave, em ordem de prioridade (entrada antes de periodo, nome por último)
_PALAVRAS: list[tuple[str, tuple[str, ...]]] = [
    ("email", ("email", "mail")),
    ("telefone", ("telefone", "celular", "whatsapp", "fone", "phone")),
    ("entrada", ("entrada", "ingresso", "ingress", "entrou", "admissao")),
    ("periodo", ("periodo", "semestre")),
    ("cargo", ("cargo", "funcao", "role", "position")),
    ("area", ("area", "setor", "departamento", "equipe", "diretoria", "department")),
    ("nome", ("nome", "name")),
]

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_TELEFONE = re.compile(r"^\+?[\d\s().\-]{10,18}$")


def normalizar(texto: str) -> str:
    """minúsculas, sem acento e sem espaços extras."""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(sem_acento.lower().split())


def mapear_coluna(cabecalho: str) -> str | None:
    """Campo do Perfil correspondente ao cabeçalho, ou None se desconhecido."""
    chave = normalizar(cabecalho)
    if not chave:
        return None
    for campo, apelidos in APELIDOS.items():
        if chave in apelidos:
            return campo
    for campo, palavras in _PALAVRAS:
        if any(p in chave for p in palavras):
            return campo
    todos = {a: c for c, ap in APELIDOS.items() for a in ap}
    perto = get_close_matches(chave, todos, n=1, cutoff=0.82)
    return todos[perto[0]] if perto else None


def _campo_pelo_conteudo(valores: list[str]) -> str | None:
    cheios = [v for v in valores if v]
    if len(cheios) < 1:
        return None
    limiar = 0.8 * len(cheios)
    if sum(bool(_EMAIL.match(v)) for v in cheios) >= limiar:
        return "email"
    if sum(parse_entrada(v) is not None for v in cheios) >= limiar:
        return "entrada"
    if sum(bool(_TELEFONE.match(v)) for v in cheios) >= limiar:
        return "telefone"
    return None


def sugerir_mapeamento(linhas: list[Linha]) -> dict[str, str]:
    """{cabeçalho: campo | 'extra'}. Cada campo é usado por uma coluna só."""
    cabecalhos: list[str] = []
    for linha in linhas:
        for c in linha:
            if c not in cabecalhos:
                cabecalhos.append(c)

    candidatos: dict[str, str | None] = {}
    for c in cabecalhos:
        valores = [l.get(c, "") for l in linhas[:200]]
        pelo_nome = mapear_coluna(c)
        pelo_conteudo = _campo_pelo_conteudo(valores)
        # o conteúdo corrige um nome ambíguo ("Semestre" cheio de 2022.1 é a entrada)
        if pelo_conteudo and (pelo_nome is None or (pelo_nome == "periodo" and pelo_conteudo == "entrada")):
            candidatos[c] = pelo_conteudo
        else:
            candidatos[c] = pelo_nome

    usados: set[str] = set()
    mapa: dict[str, str] = {}
    for c in cabecalhos:
        campo = candidatos[c]
        if campo and campo not in usados:
            usados.add(campo)
            mapa[c] = campo
        else:
            mapa[c] = "extra"
    return mapa
