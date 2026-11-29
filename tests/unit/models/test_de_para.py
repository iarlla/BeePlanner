import pytest

from app.models.de_para import aplicar_de_para


class _CursorFalso:
    def __init__(self, existentes=None, rowcount=2, falha_em_update=False):
        self.executados = []
        self._existentes = set(existentes or [])
        self._ultimo = None
        self.rowcount = rowcount
        self._falha = falha_em_update

    def execute(self, sql, params=None):
        sql_norm = " ".join(sql.split())
        self.executados.append((sql_norm, params))
        if sql_norm.upper().startswith("UPDATE") and self._falha:
            raise RuntimeError("falha no banco")
        if sql_norm.upper().startswith("SELECT"):
            self._ultimo = (params[0],) if params[0] in self._existentes else None

    def fetchone(self):
        return self._ultimo

    def __enter__(self):
        return self

    def __exit__(self, *args):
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


def _updates(cur):
    return [e for e in cur.executados if e[0].upper().startswith("UPDATE")]


def test_sucesso_um_update_por_par_e_commit():
    cur = _CursorFalso(existentes={10, 20}, rowcount=3)
    conn = _ConexaoFalsa(cur)
    n = aplicar_de_para(conn, {1: 10, 2: 20})
    assert n == 6
    ups = _updates(cur)
    assert len(ups) == 2
    assert ups[0][0] == "UPDATE dim_metas SET eixo_id = %s WHERE eixo_id = %s"
    assert {p for _, p in ups} == {(10, 1), (20, 2)}
    assert conn.commits == 1 and conn.rollbacks == 0


def test_nunca_delete():
    cur = _CursorFalso(existentes={10})
    aplicar_de_para(_ConexaoFalsa(cur), {1: 10})
    assert all("DELETE" not in sql.upper() for sql, _ in cur.executados)
    import app.models.de_para as mod
    import inspect
    assert "DELETE" not in inspect.getsource(mod).upper()


def test_erro_faz_rollback_e_relanca():
    cur = _CursorFalso(existentes={10}, falha_em_update=True)
    conn = _ConexaoFalsa(cur)
    with pytest.raises(RuntimeError):
        aplicar_de_para(conn, {1: 10})
    assert conn.rollbacks == 1 and conn.commits == 0


def test_mapa_vazio_levanta_value_error_sem_tocar():
    cur = _CursorFalso()
    conn = _ConexaoFalsa(cur)
    with pytest.raises(ValueError):
        aplicar_de_para(conn, {})
    assert cur.executados == [] and conn.commits == 0


def test_destino_inexistente_levanta_value_error_antes_de_alterar():
    cur = _CursorFalso(existentes={10})
    conn = _ConexaoFalsa(cur)
    with pytest.raises(ValueError):
        aplicar_de_para(conn, {1: 10, 2: 99})
    assert _updates(cur) == []
    assert conn.commits == 0
    assert any("FROM dim_eixos" in sql for sql, _ in cur.executados)
