import dataclasses

import pytest

from app.models.meta import Meta, listar_metas, salvar_meta


class _CursorFalso:
    def __init__(self, linhas=None, retorno=None):
        self._linhas = list(linhas or [])
        self._retorno = retorno
        self.executados = []
        self.fechado = False

    def execute(self, sql, params=None):
        self.executados.append((" ".join(sql.split()), params))

    def fetchall(self):
        return list(self._linhas)

    def fetchone(self):
        return self._retorno

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.fechado = True
        return False


class _ConexaoFalsa:
    def __init__(self, cursor):
        self._cursor = cursor
        self.commits = 0
        self.rollbacks = 0

    def cursor(self):
        return self._cursor

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


def _meta(**extra):
    base = dict(id=None, subcategoria_id=1, eixo_id=None, frequencia_id=2,
                titulo="Correr", total_dias_100=100, alvo_75_percent=75)
    base.update(extra)
    return Meta(**base)


def test_meta_para_dict_devolve_todos_os_campos():
    assert _meta().para_dict() == {
        "id": None,
        "subcategoria_id": 1,
        "eixo_id": None,
        "frequencia_id": 2,
        "titulo": "Correr",
        "total_dias_100": 100,
        "alvo_75_percent": 75,
    }


def test_meta_e_imutavel():
    with pytest.raises(dataclasses.FrozenInstanceError):
        _meta().titulo = "x"


def test_listar_metas_faz_select_ordenado_e_fecha_cursor():
    cur = _CursorFalso()
    listar_metas(_ConexaoFalsa(cur))
    assert len(cur.executados) == 1
    sql, params = cur.executados[0]
    assert sql.startswith("SELECT")
    assert "FROM dim_metas" in sql
    assert sql.endswith("ORDER BY subcategoria_id, titulo")
    assert params is None
    assert cur.fechado is True


def test_listar_metas_devolve_dataclasses():
    linhas = [
        (1, 1, None, 2, "Correr", 100, 75),
        (2, 1, 3, 1, "Dormir 8h", 365, 274),
    ]
    itens = listar_metas(_ConexaoFalsa(_CursorFalso(linhas)))
    assert itens == [
        Meta(1, 1, None, 2, "Correr", 100, 75),
        Meta(2, 1, 3, 1, "Dormir 8h", 365, 274),
    ]
    assert all(type(m) is Meta for m in itens)


def test_listar_metas_vazio():
    assert listar_metas(_ConexaoFalsa(_CursorFalso())) == []


def test_salvar_meta_sem_id_faz_insert_returning_id_sem_commit():
    cur = _CursorFalso(retorno=(42,))
    conn = _ConexaoFalsa(cur)
    novo_id = salvar_meta(conn, _meta(eixo_id=5))
    assert novo_id == 42
    assert len(cur.executados) == 1
    sql, params = cur.executados[0]
    assert sql.startswith("INSERT INTO dim_metas")
    assert sql.endswith("RETURNING id")
    assert params == (1, 5, 2, "Correr", 100, 75)
    assert conn.commits == 0
    assert cur.fechado is True


def test_salvar_meta_com_id_faz_update_e_devolve_o_mesmo_id():
    cur = _CursorFalso(retorno=(7,))
    conn = _ConexaoFalsa(cur)
    devolvido = salvar_meta(conn, _meta(id=7, titulo="Correr 5km"))
    assert devolvido == 7
    assert len(cur.executados) == 1
    sql, params = cur.executados[0]
    assert sql.startswith("UPDATE dim_metas")
    assert "WHERE id = %s" in sql
    assert params == (1, None, 2, "Correr 5km", 100, 75, 7)
    assert conn.commits == 0
