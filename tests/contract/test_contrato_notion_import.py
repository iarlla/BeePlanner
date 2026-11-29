"""Contrato: linhas do CSV de metas (export Notion) contra notion_import.schema.json."""
import csv
import io

import jsonschema
import pytest

_CSV = (
    "area,titulo,frequencia_id,total_dias_100,alvo_75_percent\n"
    "Saude,Correr,2,100,75\n"
    "Saude,Dormir 8h,1,365,274\n"
    "Financas,Poupar,3,12,9\n"
)


def _linhas():
    return list(csv.DictReader(io.StringIO(_CSV)))


@pytest.mark.parametrize("indice", range(3))
def test_linhas_do_csv_validam(validador, indice):
    validador("notion_import").validate(_linhas()[indice])


def test_linha_com_inteiros_valida(validador):
    validador("notion_import").validate(
        {"area": "Saude", "titulo": "Correr", "frequencia_id": 2,
         "total_dias_100": 100, "alvo_75_percent": 75}
    )


def test_linha_sem_titulo_rejeitada(validador):
    linha = {k: v for k, v in _linhas()[0].items() if k != "titulo"}
    with pytest.raises(jsonschema.ValidationError):
        validador("notion_import").validate(linha)


def test_linha_com_titulo_vazio_rejeitada(validador):
    linha = dict(_linhas()[0], titulo="")
    with pytest.raises(jsonschema.ValidationError):
        validador("notion_import").validate(linha)


@pytest.mark.parametrize("frequencia", ["0", 0, "00"])
def test_linha_com_frequencia_zero_rejeitada(validador, frequencia):
    linha = dict(_linhas()[0], frequencia_id=frequencia)
    with pytest.raises(jsonschema.ValidationError):
        validador("notion_import").validate(linha)
