"""Testes de calcular_dias_alvo (função pura sobre DataFrames)."""
import pandas as pd

from app.services.calculo_logistico_service import calcular_dias_alvo


def _cal():
    linhas = [(f"2026-01-{i + 1:02d}", 2026, i % 7) for i in range(14)]
    linhas += [("2025-12-31", 2025, 3), ("2027-01-01", 2027, 5)]
    return pd.DataFrame(linhas, columns=["data", "ano", "dia_semana"])


def _metas():
    return pd.DataFrame(
        [
            ("diaria", "Diária", ""),
            ("todo_dia", "Semanal", "Todo dia"),
            ("semanal", "Semanal", "Monday, Wednesday"),
            ("pt", "2 semanal", "terça e quinta"),
            ("dois", "2 semanal", ""),
            ("mensal", "Mensal", ""),
            ("nada", "Anual", "x"),
        ],
        columns=["Meta", "Frequência", "Week/day/month"],
    )


def test_adiciona_colunas_e_valores():
    saida = calcular_dias_alvo(_metas(), _cal()).set_index("Meta")
    assert saida["total_dias_100"].to_dict() == {
        "diaria": 14, "todo_dia": 14, "semanal": 4, "pt": 4,
        "dois": 104, "mensal": 12, "nada": 0,
    }
    assert saida["alvo_75_percent"].to_dict() == {
        "diaria": 10, "todo_dia": 10, "semanal": 3, "pt": 3,
        "dois": 78, "mensal": 9, "nada": 0,
    }


def test_nao_altera_entrada():
    metas = _metas()
    original = metas.copy()
    saida = calcular_dias_alvo(metas, _cal())
    assert saida is not metas
    pd.testing.assert_frame_equal(metas, original)


def test_nao_grava_arquivo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    calcular_dias_alvo(_metas(), _cal())
    assert list(tmp_path.iterdir()) == []


def test_ano_parametrizavel():
    saida = calcular_dias_alvo(_metas(), _cal(), ano=2027).set_index("Meta")
    assert saida.loc["diaria", "total_dias_100"] == 1
    assert saida.loc["semanal", "total_dias_100"] == 0


def test_metas_vazias():
    vazio = _metas().iloc[0:0]
    saida = calcular_dias_alvo(vazio, _cal())
    assert list(saida.columns)[-2:] == ["total_dias_100", "alvo_75_percent"]
    assert len(saida) == 0
