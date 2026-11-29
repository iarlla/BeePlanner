import re
from pathlib import Path

import pytest

_RAIZ = Path(__file__).resolve().parents[3]
_DDL = _RAIZ / "database" / "ddl"
_SEEDS = _RAIZ / "database" / "seeds"
_VIEWS = _RAIZ / "database" / "views"
_DOCS = _RAIZ / "docs" / "03_setup_banco.md"
_README = _RAIZ / "README.md"

_DDL_ESPERADOS = [
    "00_base.sql",
    "01_dim_subcategorias.sql",
    "02_dim_calendario.sql",
    "03_dim_frequencias.sql",
    "04_dim_metas.sql",
    "05_fact_execucoes.sql",
    "06_fact_itens_agenda.sql",
    "07_diario_bordo.sql",
    "08_configuracao_roda.sql",
    "09_dim_eixos.sql",
]

_SCHEMAS_ANTIGOS = ["QUADRANTE.SQL", "master_schema.sql", "schema_dinamico.sql"]

_VIEWS_ESPERADAS = [
    "vw_dashboard_final.sql",
    "vw_expectativa_metas.sql",
    "vw_radar_roda_da_vida.sql",
]

_RE_BEGIN = re.compile(r"^\s*BEGIN\s*;", re.IGNORECASE | re.MULTILINE)
_RE_COMMIT = re.compile(r"^\s*COMMIT\s*;", re.IGNORECASE | re.MULTILINE)


def test_ddl_contem_exatamente_os_10_arquivos_na_ordem():
    encontrados = sorted(p.name for p in _DDL.iterdir() if p.is_file())
    assert encontrados == _DDL_ESPERADOS


@pytest.mark.parametrize("nome", _SCHEMAS_ANTIGOS)
def test_schemas_antigos_nao_existem(nome):
    assert not (_DDL / nome).exists()


def test_todo_seed_tem_begin_e_commit():
    seeds = sorted(_SEEDS.glob("*.sql"))
    assert seeds, "nenhum seed encontrado"
    for seed in seeds:
        conteudo = seed.read_text(encoding="utf-8")
        assert _RE_BEGIN.search(conteudo), f"{seed.name} sem BEGIN"
        assert _RE_COMMIT.search(conteudo), f"{seed.name} sem COMMIT"


def test_views_esperadas_existem():
    encontradas = sorted(p.name for p in _VIEWS.glob("*.sql"))
    assert encontradas == _VIEWS_ESPERADAS


@pytest.mark.parametrize("doc", [_DOCS, _README], ids=["docs_setup", "readme"])
def test_documentacao_lista_ordem_ddl_seeds_e_views(doc):
    texto = doc.read_text(encoding="utf-8")
    posicoes = []
    for nome in _DDL_ESPERADOS:
        assert nome in texto, f"{doc.name} nao cita {nome}"
        posicoes.append(texto.index(nome))
    assert posicoes == sorted(posicoes), f"{doc.name} fora de ordem 00->09"
    assert "initial_data.sql" in texto
    assert "02_roda_da_vida.sql" in texto
    for nome in _VIEWS_ESPERADAS:
        assert nome in texto, f"{doc.name} nao cita a view {nome}"


_VIEWS_ORDEM_DEPENDENCIA = [
    "vw_expectativa_metas.sql",
    "vw_radar_roda_da_vida.sql",
    "vw_dashboard_final.sql",
]


@pytest.mark.parametrize("doc", [_DOCS, _README], ids=["docs_setup", "readme"])
def test_documentacao_lista_views_em_ordem_de_dependencia(doc):
    texto = doc.read_text(encoding="utf-8")
    posicoes = []
    for nome in _VIEWS_ORDEM_DEPENDENCIA:
        assert nome in texto, f"{doc.name} nao cita a view {nome}"
        posicoes.append(texto.index(nome))
    assert posicoes == sorted(posicoes), f"{doc.name} views fora de ordem de dependencia"
    assert "vw_dashboard_final depende de vw_expectativa_metas" in texto.replace("`", ""), (
        f"{doc.name} nao tem nota de dependencia entre as views"
    )
