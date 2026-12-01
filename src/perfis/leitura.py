"""Leitura de planilhas: devolve linhas como dicionários {cabeçalho: valor}."""
from __future__ import annotations

import csv
import io
from pathlib import Path

from openpyxl import load_workbook

Linha = dict[str, str]

EXTENSOES = (".csv", ".xlsx", ".xlsm")


class PlanilhaInvalida(ValueError):
    """A planilha não pôde ser lida (formato, codificação ou arquivo corrompido)."""


def ler_planilha(caminho: str | Path) -> list[Linha]:
    caminho = Path(caminho)
    return ler_bytes(caminho.read_bytes(), caminho.name)


def ler_bytes(conteudo: bytes, nome: str) -> list[Linha]:
    sufixo = Path(nome).suffix.lower()
    if sufixo == ".csv":
        return _ler_csv(conteudo)
    if sufixo in (".xlsx", ".xlsm"):
        return _ler_xlsx(conteudo)
    raise PlanilhaInvalida(f"Formato não suportado: {sufixo or nome!r}. Use .csv ou .xlsx.")


def _ler_csv(conteudo: bytes) -> list[Linha]:
    try:
        # utf-8-sig remove o BOM que o Excel costuma colocar
        texto = conteudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = conteudo.decode("cp1252", errors="replace")  # CSV do Excel em português
    try:
        dialeto = csv.Sniffer().sniff(texto[:4096], delimiters=",;\t")
    except csv.Error:
        dialeto = csv.excel
    return [_limpar(l) for l in csv.DictReader(io.StringIO(texto, newline=""), dialect=dialeto)]


def _ler_xlsx(conteudo: bytes) -> list[Linha]:
    try:
        wb = load_workbook(io.BytesIO(conteudo), read_only=True, data_only=True)
    except Exception as erro:
        raise PlanilhaInvalida("Não consegui abrir o arquivo .xlsx. Ele está corrompido?") from erro
    linhas = wb.active.iter_rows(values_only=True)
    cabecalho = next(linhas, None)
    if cabecalho is None:
        return []
    nomes = [str(c).strip() if c is not None else "" for c in cabecalho]
    return [
        _limpar(dict(zip(nomes, ("" if v is None else _texto(v) for v in valores))))
        for valores in linhas
    ]


def _texto(valor) -> str:
    # 2022.1 (float) -> "2022.1"; datas ficam em ISO; inteiros sem ".0"
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))
    return str(valor)


def _limpar(linha: dict) -> Linha:
    return {
        (k or "").strip(): (v or "").strip()
        for k, v in linha.items()
        if k is not None and (k or "").strip()
    }
