from datetime import date

import pytest

from perfis.colunas import mapear_coluna, sugerir_mapeamento
from perfis.tempo import anos_na_empresa, faixa, normalizar_entrada, texto_tempo

SEGUNDO_SEM_2026 = date(2026, 12, 1)
PRIMEIRO_SEM_2026 = date(2026, 3, 10)


@pytest.mark.parametrize("cabecalho,campo", [
    ("Nome", "nome"), ("NOME COMPLETO", "nome"), ("E-mail institucional", "email"),
    ("Área de atuação", "area"), ("Diretoria", "area"), ("Função", "cargo"),
    ("Período atual", "periodo"), ("Semestre cursando", "periodo"),
    ("Semestre de entrada no CITi", "entrada"), ("Ano de ingresso", "entrada"),
    ("Whatsapp", "telefone"), ("Hobby", None), ("Cidade", None),
])
def test_mapear_coluna(cabecalho, campo):
    assert mapear_coluna(cabecalho) == campo


def test_conteudo_corrige_cabecalho_ambiguo():
    linhas = [
        {"Pessoa": "Ana", "Semestre": "2022.1", "Contato": "ana@x.com"},
        {"Pessoa": "Bia", "Semestre": "2023.2", "Contato": "bia@x.com"},
    ]
    mapa = sugerir_mapeamento(linhas)
    assert mapa == {"Pessoa": "nome", "Semestre": "entrada", "Contato": "email"}


def test_cada_campo_so_uma_coluna():
    mapa = sugerir_mapeamento([{"Nome": "Ana", "Nome social": "Ani"}])
    assert list(mapa.values()).count("nome") == 1


@pytest.mark.parametrize("bruto,esperado", [
    ("2022.1", "2022.1"), ("2022/2", "2022.2"), ("1/2023", "2023.1"),
    ("2021-03-15 00:00:00", "2021.1"), ("15/09/2020", "2020.2"), ("ontem", None), ("", None),
])
def test_normalizar_entrada(bruto, esperado):
    assert normalizar_entrada(bruto) == esperado


def test_tempo_em_semestres():
    # 2022.1 -> 2026.2 são 9 semestres: 4,5 anos
    assert anos_na_empresa("2022.1", SEGUNDO_SEM_2026) == 4.5
    # 2022.2 -> 2026.2: 8 semestres: 4 anos
    assert anos_na_empresa("2022.2", SEGUNDO_SEM_2026) == 4.0
    # no primeiro semestre de 2026, quem entrou em 2025.2 tem 1 semestre
    assert anos_na_empresa("2025.2", PRIMEIRO_SEM_2026) == 0.5
    assert anos_na_empresa("2026.2", SEGUNDO_SEM_2026) == 0.0
    assert anos_na_empresa("2030.1", SEGUNDO_SEM_2026) == 0.0  # futuro não fica negativo
    assert anos_na_empresa(None, SEGUNDO_SEM_2026) is None


def test_texto_e_faixa():
    assert texto_tempo(4.5) == "4 anos e 6 meses"
    assert texto_tempo(1.0) == "1 ano"
    assert texto_tempo(0.5) == "6 meses"
    assert texto_tempo(0.0) == "Entrou neste semestre"
    assert faixa(0.5) == "Menos de 1 ano"
    assert faixa(1.0) == "1 a 2 anos"
    assert faixa(4.5) == "4 anos ou mais"
    assert faixa(None) == "Não informado"
