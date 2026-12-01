import io
import json

import pytest
from fastapi.testclient import TestClient
from openpyxl import Workbook

from perfis.api import criar_app

CSV = (
    "Nome Completo;E-mail;Setor;Cargo;Entrada;Período cursando;Hobby\n"
    "Ana Souza;ana@x.com;Dados;Analista;2022.1;5;Xadrez\n"
    "Bruno Lima;bruno@x.com;Dados;Dev;2024.2;3;\n"
    "Carla Dias;carla@x.com;Design;Designer;2026.1;7;\n"
    ";fantasma@x.com;TI;Dev;2020.1;1;\n"
)
JPEG = b"\xff\xd8\xff\xe0" + b"0" * 100


@pytest.fixture
def cliente(tmp_path):
    return TestClient(criar_app(tmp_path))


def _importar(cliente, conteudo=CSV, nome="m.csv", **dados):
    return cliente.post("/api/importar", files={"arquivo": (nome, conteudo.encode())}, data=dados)


def test_previa_mostra_o_que_foi_reconhecido(cliente):
    r = cliente.post("/api/importar/previa", files={"arquivo": ("m.csv", CSV.encode())})
    assert r.status_code == 200
    campos = {c["cabecalho"]: c["campo"] for c in r.json()["colunas"]}
    assert campos == {
        "Nome Completo": "nome", "E-mail": "email", "Setor": "area", "Cargo": "cargo",
        "Entrada": "entrada", "Período cursando": "periodo", "Hobby": "extra",
    }
    assert r.json()["total_linhas"] == 4


def test_importar_lista_filtra_e_detalha(cliente):
    r = _importar(cliente)
    assert r.json() == {"novos": 3, "atualizados": 0, "gravados": 3, "sem_nome": 1}
    # reimportar atualiza, não duplica
    assert _importar(cliente).json()["atualizados"] == 3

    todos = cliente.get("/api/perfis").json()
    assert [p["nome"] for p in todos] == ["Ana Souza", "Bruno Lima", "Carla Dias"]
    ana = todos[0]
    assert ana["iniciais"] == "AS" and ana["extras"] == {"Hobby": "Xadrez"}
    assert ana["periodo_rotulo"] == "5º período" and ana["entrada"] == "2022.1"

    assert [p["nome"] for p in cliente.get("/api/perfis", params={"q": "bru"}).json()] == ["Bruno Lima"]
    assert len(cliente.get("/api/perfis", params={"area": "dados"}).json()) == 2
    assert cliente.get("/api/filtros").json()["areas"] == ["Dados", "Design"]
    assert cliente.get(f"/api/perfis/{ana['id']}").json()["nome"] == "Ana Souza"
    assert cliente.get("/api/perfis/999").status_code == 404


def test_filtro_de_tempo_na_empresa(cliente):
    _importar(cliente)
    # Ana (2022.1) é a mais antiga; o resultado depende da data de hoje, então testamos os extremos
    todos = cliente.get("/api/perfis", params={"min_anos": 0}).json()
    assert len(todos) == 3
    nenhum = cliente.get("/api/perfis", params={"min_anos": 99}).json()
    assert nenhum == []
    novatos = cliente.get("/api/perfis", params={"max_anos": 4}).json()
    assert "Ana Souza" not in [p["nome"] for p in novatos]


def test_estatisticas(cliente):
    _importar(cliente)
    por_area = cliente.get("/api/estatisticas", params={"por": "area"}).json()["itens"]
    assert por_area == [{"rotulo": "Dados", "total": 2}, {"rotulo": "Design", "total": 1}]
    periodos = [i["rotulo"] for i in cliente.get("/api/estatisticas", params={"por": "periodo"}).json()["itens"]]
    assert periodos == ["3º período", "5º período", "7º período"]
    assert cliente.get("/api/estatisticas", params={"por": "cor"}).status_code == 400


def test_importar_com_mapeamento_manual(cliente):
    csv = "Quem;Time\nDora;Eventos\n"
    mapa = json.dumps({"Quem": "nome", "Time": "area"})
    assert _importar(cliente, csv, mapeamento=mapa).status_code == 200
    assert cliente.get("/api/perfis").json()[0]["area"] == "Eventos"
    sem_nome = json.dumps({"Quem": "extra", "Time": "area"})
    assert _importar(cliente, csv, mapeamento=sem_nome).status_code == 400


def test_importar_xlsx_e_erros(cliente):
    wb = Workbook()
    wb.active.append(["Nome", "Área"])
    wb.active.append(["Eva", "Gestão"])
    buf = io.BytesIO()
    wb.save(buf)
    r = cliente.post("/api/importar", files={"arquivo": ("m.xlsx", buf.getvalue())})
    assert r.json()["novos"] == 1
    assert cliente.post("/api/importar", files={"arquivo": ("m.pdf", b"x")}).status_code == 400
    assert cliente.post("/api/importar", files={"arquivo": ("m.xlsx", b"lixo")}).status_code == 400
    assert _importar(cliente, "Nome\n").status_code == 400


def test_foto_envio_troca_e_remocao(cliente, tmp_path):
    _importar(cliente)
    pid = cliente.get("/api/perfis").json()[0]["id"]
    r = cliente.post(f"/api/perfis/{pid}/foto", files={"foto": ("a.jpg", JPEG, "image/jpeg")})
    url = r.json()["foto_url"]
    assert url.startswith("/fotos/") and cliente.get(url).content == JPEG

    # trocar apaga o arquivo antigo
    cliente.post(f"/api/perfis/{pid}/foto", files={"foto": ("b.png", b"\x89PNG\r\n\x1a\n" + b"0" * 50)})
    assert cliente.get(url).status_code == 404
    assert len(list((tmp_path / "fotos").iterdir())) == 1

    assert cliente.delete(f"/api/perfis/{pid}/foto").json()["foto_url"] is None
    assert list((tmp_path / "fotos").iterdir()) == []


def test_foto_invalida(cliente):
    _importar(cliente)
    pid = cliente.get("/api/perfis").json()[0]["id"]
    ruim = cliente.post(f"/api/perfis/{pid}/foto", files={"foto": ("a.jpg", b"nao e imagem")})
    assert ruim.status_code == 400
    grande = cliente.post(f"/api/perfis/{pid}/foto", files={"foto": ("a.jpg", JPEG + b"0" * (5 * 1024 * 1024))})
    assert grande.status_code == 413
    assert cliente.post("/api/perfis/999/foto", files={"foto": ("a.jpg", JPEG)}).status_code == 404
