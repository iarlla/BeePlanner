"""Testes de caracterização de metas_cli.calcular_metas (migrado de calc_metas_2026).

Fixam o comportamento caracterizado (inclusive peculiaridades).
"""
import pandas as pd
import pytest

from app.controllers.metas_cli import calcular_metas, main


def _escrever_calendario(tmp_path, linhas):
    caminho = tmp_path / "dim_calendario.csv"
    pd.DataFrame(linhas, columns=["data", "ano", "dia_semana"]).to_csv(caminho, index=False)
    return caminho


def _calendario_padrao():
    # 14 dias de 2026 com dia_semana 0..6 duas vezes + 3 dias de 2025 (ignorados)
    linhas = [(f"2026-01-{i + 1:02d}", 2026, i % 7) for i in range(14)]
    linhas += [(f"2025-12-{29 + i}", 2025, i) for i in range(3)]
    return linhas


def _escrever_metas(tmp_path, metas):
    notion = tmp_path / "notion_metas.csv"
    pd.DataFrame(metas, columns=["Meta", "Frequência", "Week/day/month"]).to_csv(notion, index=False)
    return notion


def _rodar(tmp_path, monkeypatch, metas, calendario=None):
    notion = _escrever_metas(tmp_path, metas)
    cal = _escrever_calendario(tmp_path, calendario or _calendario_padrao())
    destino = tmp_path / "saida" / "metas_processadas.csv"
    destino.parent.mkdir()
    retorno = calcular_metas(str(notion), cal, 2026, destino)
    assert retorno == len(metas)
    saida = pd.read_csv(destino)
    return saida.set_index("Meta")


@pytest.fixture
def _saida(tmp_path, monkeypatch):
    metas = [
        ("diaria", "Diária", ""),
        ("todo_dia", "Semanal", "Todo dia"),
        ("semanal_en", "Semanal", "Monday, Wednesday"),
        ("semanal_pt", "Semanal", "Segunda e Sexta"),
        ("domingo", "Semanal", "Domingo"),
        ("dois_semanal", "2 semanal", ""),
        ("mensal", "Mensal", ""),
        ("sem_regra", "Anual", "qualquer coisa"),
        ("vazio", "", ""),
    ]
    return _rodar(tmp_path, monkeypatch, metas)


def test_colunas_originais_preservadas_e_novas_adicionadas(_saida):
    assert list(_saida.reset_index().columns) == [
        "Meta", "Frequência", "Week/day/month", "total_dias_100", "alvo_75_percent",
    ]


def test_diaria_conta_todos_os_dias_de_2026(_saida):
    assert _saida.loc["diaria", "total_dias_100"] == 14


def test_todo_dia_no_detalhe_conta_todos_os_dias_de_2026(_saida):
    assert _saida.loc["todo_dia", "total_dias_100"] == 14


def test_semanal_com_dias_em_ingles(_saida):
    # monday=1, wednesday=3 -> 2 ocorrências de cada em 14 dias
    assert _saida.loc["semanal_en", "total_dias_100"] == 4


def test_semanal_com_dias_em_portugues(_saida):
    # segunda=1, sexta=5
    assert _saida.loc["semanal_pt", "total_dias_100"] == 4


def test_domingo_mapeia_para_zero(_saida):
    assert _saida.loc["domingo", "total_dias_100"] == 2


def test_dois_semanal_sem_dias_retorna_104(_saida):
    assert _saida.loc["dois_semanal", "total_dias_100"] == 104


def test_mensal_retorna_12(_saida):
    assert _saida.loc["mensal", "total_dias_100"] == 12


def test_sem_regra_retorna_zero(_saida):
    assert _saida.loc["sem_regra", "total_dias_100"] == 0
    assert _saida.loc["vazio", "total_dias_100"] == 0


def test_alvo_75_percent_arredondado(_saida):
    # 104*0.75=78; 12*0.75=9; 4*0.75=3; 2*0.75=1.5 -> 2; 14*0.75=10.5 -> 10 (round half to even)
    esperado = {
        "dois_semanal": 78, "mensal": 9, "semanal_en": 3, "domingo": 2,
        "diaria": 10, "sem_regra": 0,
    }
    for meta, alvo in esperado.items():
        assert _saida.loc[meta, "alvo_75_percent"] == alvo, meta


def test_alvo_75_percent_arredondamento_bancario(tmp_path, monkeypatch):
    # 6 dias -> 4.5 -> 4 (pandas round: metade para par)
    calendario = [(f"2026-01-{i + 1:02d}", 2026, 1) for i in range(6)]
    saida = _rodar(tmp_path, monkeypatch, [("seg", "Semanal", "segunda")], calendario)
    assert saida.loc["seg", "total_dias_100"] == 6
    assert saida.loc["seg", "alvo_75_percent"] == 4


def test_mapa_de_dias_e_zero_based_com_domingo_zero_sem_correcao(tmp_path, monkeypatch):
    # Documenta: o script assume dia_semana 0 = domingo. Se o calendário usar
    # 0 = segunda (convenção weekday() do Python), 'segunda' casa com terça.
    # 2026-01-05 é segunda-feira; 2026-01-06 é terça-feira.
    calendario = [
        ("2026-01-05", 2026, 0),  # segunda no padrão weekday()
        ("2026-01-06", 2026, 1),  # terça no padrão weekday()
    ]
    saida = _rodar(
        tmp_path,
        monkeypatch,
        [("seg", "Semanal", "segunda"), ("dom", "Semanal", "domingo")],
        calendario,
    )
    # 'segunda' -> 1 -> casa a linha de 2026-01-06 (terça), não a de 2026-01-05
    assert saida.loc["seg", "total_dias_100"] == 1
    # 'domingo' -> 0 -> casa a linha de 2026-01-05 (segunda)
    assert saida.loc["dom", "total_dias_100"] == 1


def test_dias_citados_tem_prioridade_sobre_fallback(tmp_path, monkeypatch):
    saida = _rodar(tmp_path, monkeypatch, [("x", "2 semanal", "terça e quinta")])
    assert saida.loc["x", "total_dias_100"] == 4


def test_apenas_ano_2026_e_considerado(tmp_path, monkeypatch):
    calendario = [("2025-12-31", 2025, 3), ("2026-01-01", 2026, 4)]
    saida = _rodar(tmp_path, monkeypatch, [("d", "Diária", "")], calendario)
    assert saida.loc["d", "total_dias_100"] == 1


def test_main_calcular_grava_saida_e_devolve_zero(tmp_path):
    notion = _escrever_metas(tmp_path, [("d", "Diária", "")])
    cal = _escrever_calendario(tmp_path, _calendario_padrao())
    destino = tmp_path / "out.csv"
    codigo = main([
        "calcular", "--metas", str(notion), "--calendario", str(cal),
        "--saida", str(destino),
    ])
    assert codigo == 0
    saida = pd.read_csv(destino).set_index("Meta")
    assert saida.loc["d", "total_dias_100"] == 14


def test_main_calcular_respeita_ano(tmp_path):
    notion = _escrever_metas(tmp_path, [("d", "Diária", "")])
    cal = _escrever_calendario(tmp_path, _calendario_padrao())
    destino = tmp_path / "out.csv"
    codigo = main([
        "calcular", "--metas", str(notion), "--calendario", str(cal),
        "--ano", "2025", "--saida", str(destino),
    ])
    assert codigo == 0
    assert pd.read_csv(destino).loc[0, "total_dias_100"] == 3


def test_main_calcular_arquivo_inexistente_devolve_erro(tmp_path, capsys):
    cal = _escrever_calendario(tmp_path, _calendario_padrao())
    destino = tmp_path / "out.csv"
    codigo = main([
        "calcular", "--metas", str(tmp_path / "nao_existe.csv"),
        "--calendario", str(cal), "--saida", str(destino),
    ])
    assert codigo != 0
    assert capsys.readouterr().err.strip()
    assert not destino.exists()
