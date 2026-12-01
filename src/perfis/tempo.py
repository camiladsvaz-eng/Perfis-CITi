"""Tempo na empresa, contado em semestres de entrada.

O CITi registra a entrada como "2022.1" (primeiro semestre, jan-jun) ou
"2022.2" (segundo semestre, jul-dez). O tempo na empresa é o semestre atual
menos o semestre de entrada; cada semestre vale meio ano.
"""
from __future__ import annotations

import re
from datetime import date

_ANO_SEM = re.compile(r"^\s*(\d{4})\s*[./\-]\s*([12])\s*$")
_SEM_ANO = re.compile(r"^\s*([12])\s*[º°]?\s*[./\-]\s*(\d{4})\s*$")
_DATA_ISO = re.compile(r"^\s*(\d{4})-(\d{1,2})-(\d{1,2})")
_DATA_BR = re.compile(r"^\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*$")

# (início, fim exclusivo em anos, rótulo)
FAIXAS: list[tuple[float, float | None, str]] = [
    (0, 1, "Menos de 1 ano"),
    (1, 2, "1 a 2 anos"),
    (2, 3, "2 a 3 anos"),
    (3, 4, "3 a 4 anos"),
    (4, None, "4 anos ou mais"),
]


def parse_entrada(valor: str | None) -> tuple[int, int] | None:
    """Lê '2022.2', '2022/1', '1/2022' ou uma data e devolve (ano, semestre)."""
    if not valor:
        return None
    texto = str(valor).strip()
    if m := _ANO_SEM.match(texto):
        return int(m[1]), int(m[2])
    if m := _SEM_ANO.match(texto):
        return int(m[2]), int(m[1])
    if m := _DATA_ISO.match(texto):
        return int(m[1]), 1 if int(m[2]) <= 6 else 2
    if m := _DATA_BR.match(texto):
        return int(m[3]), 1 if int(m[2]) <= 6 else 2
    return None


def normalizar_entrada(valor: str | None) -> str | None:
    """Forma canônica '2022.2', ou None se não for uma entrada reconhecível."""
    p = parse_entrada(valor)
    return f"{p[0]}.{p[1]}" if p else None


def semestre_atual(hoje: date | None = None) -> tuple[int, int]:
    hoje = hoje or date.today()
    return hoje.year, 1 if hoje.month <= 6 else 2


def semestres_na_empresa(entrada: str | None, hoje: date | None = None) -> int | None:
    p = parse_entrada(entrada)
    if p is None:
        return None
    ano, sem = semestre_atual(hoje)
    return max(0, (ano * 2 + sem) - (p[0] * 2 + p[1]))


def anos_na_empresa(entrada: str | None, hoje: date | None = None) -> float | None:
    s = semestres_na_empresa(entrada, hoje)
    return None if s is None else s / 2


def texto_tempo(anos: float | None) -> str | None:
    if anos is None:
        return None
    meses = round(anos * 12)
    if meses == 0:
        return "Entrou neste semestre"
    a, m = divmod(meses, 12)
    partes = []
    if a:
        partes.append(f"{a} ano" + ("s" if a > 1 else ""))
    if m:
        partes.append(f"{m} meses")
    return " e ".join(partes)


def faixa(anos: float | None) -> str:
    if anos is None:
        return "Não informado"
    for ini, fim, rotulo in FAIXAS:
        if anos >= ini and (fim is None or anos < fim):
            return rotulo
    return FAIXAS[-1][2]
