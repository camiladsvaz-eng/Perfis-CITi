from openpyxl import Workbook

from perfis.armazenamento import Banco
from perfis.construtor import criar_perfis
from perfis.leitura import ler_planilha

CSV = (
    "Nome Completo;E-mail;Setor;Hobby;Semestre de entrada;Período\n"
    "Ana Souza;ANA@x.com;RH;Xadrez;2022.1;5\n"
    ";sem@nome.com;TI;;;\n"
)


def test_csv_diferencia_colunas(tmp_path):
    arq = tmp_path / "p.csv"
    arq.write_text(CSV, encoding="utf-8")
    perfis = criar_perfis(ler_planilha(arq))
    assert len(perfis) == 1  # linha sem nome é ignorada
    p = perfis[0]
    assert (p.nome, p.email, p.area) == ("Ana Souza", "ana@x.com", "RH")
    assert (p.entrada, p.periodo) == ("2022.1", "5")
    assert p.extras == {"Hobby": "Xadrez"}


def test_csv_cp1252_do_excel(tmp_path):
    arq = tmp_path / "p.csv"
    arq.write_bytes("Nome;Área\nJoão Gonçalves;Marketing\n".encode("cp1252"))
    (p,) = criar_perfis(ler_planilha(arq))
    assert (p.nome, p.area) == ("João Gonçalves", "Marketing")


def test_xlsx(tmp_path):
    arq = tmp_path / "p.xlsx"
    wb = Workbook()
    wb.active.append(["Nome", "Cargo", "Celular", "Ingresso"])
    wb.active.append(["Bia", "Dev", 11999, 2023.2])
    wb.save(arq)
    (p,) = criar_perfis(ler_planilha(arq))
    assert (p.nome, p.cargo, p.telefone, p.entrada) == ("Bia", "Dev", "11999", "2023.2")


def test_mapeamento_manual_sobrepoe_sugestao():
    linhas = [{"Quem": "Caio", "Time": "Dados", "Cidade": "Recife"}]
    (p,) = criar_perfis(linhas, {"Quem": "nome", "Time": "area", "Cidade": "ignorar"})
    assert (p.nome, p.area, p.extras) == ("Caio", "Dados", {})


def test_banco_atualiza_por_email_e_por_nome():
    banco = Banco(":memory:")
    assert banco.salvar(criar_perfis([{"Nome": "Ana", "Email": "a@x.com"}])) == {"novos": 1, "atualizados": 0}
    banco.salvar(criar_perfis([{"Nome": "Ana Souza", "Email": "a@x.com"}]))
    assert [x.nome for x in banco.listar()] == ["Ana Souza"]
    # sem e-mail, o nome identifica a pessoa (sem acento/maiúsculas)
    banco.salvar(criar_perfis([{"Nome": "bia"}]))
    banco.salvar(criar_perfis([{"Nome": "BIA", "Cargo": "Dev"}]))
    assert len(banco.listar()) == 2
