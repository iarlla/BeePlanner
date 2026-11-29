from pathlib import Path

_RAIZ = Path(__file__).resolve().parents[3]
_SQL = _RAIZ / "database" / "ddl" / "03_dim_frequencias.sql"


def _conteudo():
    return _SQL.read_text(encoding="utf-8")


def test_sql_contem_bloco_do_de_migracao():
    assert "DO $$" in _conteudo()


def test_sql_renomeia_regra_sql_especial_para_regra_especial():
    assert "RENAME COLUMN regra_sql_especial TO regra_especial" in _conteudo()


def test_sql_guarda_migracao_por_information_schema():
    conteudo = _conteudo()
    assert "information_schema.columns" in conteudo
    assert "regra_sql_especial" in conteudo
    assert "regra_especial" in conteudo
