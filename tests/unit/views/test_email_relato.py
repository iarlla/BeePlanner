from datetime import date, datetime

import pytest

from app.models.consulta import Item
from app.views.email.relato import (
    agrupar_itens,
    assunto_relato,
    blocos_rotina,
    montar_relato,
    resumo_status,
)


def _item(titulo, d, status="pendente", tipo="tarefa"):
    return Item(tipo, titulo, d, None, None, status, "google_tasks")


def _test_resumo_status_sempre_tres_chaves():
    assert resumo_status([]) == {"pendente": 0, "concluida": 0, "cancelada": 0}
    itens = [_item("a", date(2026, 11, 23), "concluida"), _item("b", date(2026, 11, 23), "concluida"),
             _item("c", date(2026, 11, 24), "cancelada")]
    assert resumo_status(itens) == {"pendente": 0, "concluida": 2, "cancelada": 1}


@pytest.mark.parametrize("tipo", ["diario", "semanal"])
def _test_agrupar_por_dia(tipo):
    i1 = _item("x", date(2026, 11, 25))
    i2 = _item("y", date(2026, 11, 23))
    i3 = _item("z", date(2026, 11, 25))
    grupos = agrupar_itens(tipo, [i1, i2, i3])
    assert grupos == [("2026-11-23", [i2]), ("2026-11-25", [i1, i3])]


@pytest.mark.parametrize("tipo", ["mensal", "anual"])
def _test_agrupar_por_semana_iso(tipo):
    i1 = _item("x", date(2027, 1, 1))   # 2026-W53
    i2 = _item("y", date(2026, 12, 28))  # 2026-W53
    i3 = _item("z", date(2026, 11, 23))  # 2026-W48
    grupos = agrupar_itens(tipo, [i1, i2, i3])
    assert grupos == [("2026-W48", [i3]), ("2026-W53", [i2, i1])]


def _test_agrupar_tipo_invalido():
    with pytest.raises(ValueError):
        agrupar_itens("bimestral", [])


def _test_blocos_rotina_periodos():
    html = blocos_rotina()
    for trecho in ("MANHÃ", "TARDE", "NOITE", "style="):
        assert trecho in html


def _test_montar_relato_semanal():
    itens = [_item("<b>Tarefa</b>", date(2026, 11, 23), "pendente"),
             _item("Feito", date(2026, 11, 24), "concluida"),
             _item("Cancelado", date(2026, 11, 25), "cancelada", tipo="evento")]
    html = montar_relato("semanal", date(2026, 11, 23), date(2026, 11, 29), "2026-W48", itens)
    assert "2026-11-23" in html and "2026-11-29" in html and "2026-W48" in html
    assert "&lt;b&gt;Tarefa&lt;/b&gt;" in html and "<b>Tarefa</b>" not in html
    for s in ("pendente", "concluida", "cancelada"):
        assert s in html
    assert "MANHÃ" not in html
    assert "style=" in html


def _test_montar_relato_diario_com_ata():
    itens = [_item("Ler", date(2026, 11, 29), "concluida")]
    html = montar_relato("diario", date(2026, 11, 29), date(2026, 11, 29), "2026-11-29", itens,
                         ata_html="<p>ata do dia</p>")
    assert "MANHÃ" in html
    assert "<p>ata do dia</p>" in html
    assert "Ler" in html


def _test_montar_relato_diario_sem_ata():
    html = montar_relato("diario", date(2026, 11, 29), date(2026, 11, 29), "2026-11-29", [])
    assert "MANHÃ" in html
    assert "Nenhum item" in html


def _test_montar_relato_mensal_agrupa_semana():
    itens = [_item("A", date(2026, 11, 2)), _item("B", date(2026, 11, 30))]
    html = montar_relato("mensal", date(2026, 11, 1), date(2026, 11, 30), "2026-11", itens)
    assert "2026-W45" in html and "2026-W49" in html
    assert html.index("2026-W45") < html.index("2026-W49")


def _test_assunto_relato():
    assert assunto_relato("semanal", "2026-W48") == "BeePlanner · Relato semanal 2026-W48"
    assert assunto_relato("diario", "2026-11-29") == "BeePlanner · Relato diário 2026-11-29"
