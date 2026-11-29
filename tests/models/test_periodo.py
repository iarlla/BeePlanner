from datetime import date

import pytest

from app.models import datas
from app.models.periodo import periodo, referencia_padrao


def _test_semanal_virada_de_ano():
    assert periodo("semanal", date(2026, 1, 1)) == (
        date(2025, 12, 29),
        date(2026, 1, 4),
        "2026-W01",
    )


def _test_semanal_rotulo_vem_de_datas():
    ref = date(2027, 1, 1)
    assert periodo("semanal", ref)[2] == datas.rotulo_semana(ref)


def _test_mensal():
    inicio, fim, _ = periodo("mensal", date(2026, 2, 10))
    assert (inicio, fim) == (date(2026, 2, 1), date(2026, 2, 28))


def _test_mensal_dezembro():
    inicio, fim, _ = periodo("mensal", date(2026, 12, 15))
    assert (inicio, fim) == (date(2026, 12, 1), date(2026, 12, 31))


def _test_anual():
    inicio, fim, _ = periodo("anual", date(2026, 7, 4))
    assert (inicio, fim) == (date(2026, 1, 1), date(2026, 12, 31))


def _test_diario():
    inicio, fim, _ = periodo("diario", date(2026, 3, 5))
    assert inicio == fim == date(2026, 3, 5)


def _test_tipo_invalido():
    with pytest.raises(ValueError):
        periodo("quinzenal", date(2026, 1, 1))
    with pytest.raises(ValueError):
        referencia_padrao("quinzenal", date(2026, 1, 1))


def _test_referencia_padrao():
    hoje = date(2026, 3, 1)
    assert referencia_padrao("diario", hoje) == hoje
    assert referencia_padrao("semanal", hoje) == hoje
    assert referencia_padrao("mensal", hoje) == date(2026, 2, 28)
    assert referencia_padrao("anual", date(2027, 1, 1)) == date(2026, 12, 31)
