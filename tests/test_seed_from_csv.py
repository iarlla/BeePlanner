import importlib.util
from pathlib import Path

import pytest

_CAMINHO = Path(__file__).resolve().parents[1] / "scripts" / "daily_ops" / "seed_from_csv.py"
_spec = importlib.util.spec_from_file_location("seed_from_csv", _CAMINHO)
seed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(seed)


class _CursorFalso:
    def __init__(self, conn):
        self.conn = conn
        self._resultado = None

    def execute(self, sql, params=None):
        self.conn.executados.append((sql, params))
        if self.conn.falhar_em and self.conn.falhar_em in sql:
            raise RuntimeError("falha simulada")
        texto = " ".join(sql.split()).upper()
        if texto.startswith("SELECT ID FROM DIM_SUBCATEGORIAS"):
            area = params[0]
            self._resultado = (self.conn.subcategorias[area],) if area in self.conn.subcategorias else None
        elif texto.startswith("INSERT INTO DIM_SUBCATEGORIAS"):
            novo = 100 + len(self.conn.subcategorias)
            self.conn.subcategorias[params[1]] = novo
            self._resultado = (novo,)
        else:
            self._resultado = None

    def fetchone(self):
        return self._resultado

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
        return False


class _ConexaoFalsa:
    def __init__(self, subcategorias=None, falhar_em=None):
        self.executados = []
        self.subcategorias = dict(subcategorias or {})
        self.falhar_em = falhar_em
        self.commits = 0
        self.rollbacks = 0

    def cursor(self):
        return _CursorFalso(self)

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


def _csv(tmp_path):
    arq = tmp_path / "metas.csv"
    arq.write_text(
        "area,titulo,frequencia_id,total_dias_100,alvo_75_percent\n"
        "Saude,Correr,2,100,75\n"
        "Saude,Dormir 8h,1,365,274\n"
        "Financas,Poupar,3,12,9\n",
        encoding="utf-8",
    )
    return arq


def _test_insere_metas_com_subcategoria_id(tmp_path):
    conn = _ConexaoFalsa(subcategorias={"Saude": 7})
    seed.rodar_seed(conn=conn, caminho_csv=str(_csv(tmp_path)))

    sqls = [s for s, _ in conn.executados]
    todos = " ".join(sqls)
    assert "?" not in todos
    assert "configuracao_roda" not in todos
    assert "dim_eixos" not in todos

    metas = [(s, p) for s, p in conn.executados if "INSERT INTO dim_metas" in s]
    assert len(metas) == 3
    for s, p in metas:
        assert "subcategoria_id" in s
        assert "%s" in s
        assert "eixo_id" not in s
    assert metas[0][1] == (7, 2, "Correr", 100, 75)
    assert metas[1][1] == (7, 1, "Dormir 8h", 365, 274)
    # Financas foi criada em dim_subcategorias
    criadas = [p for s, p in conn.executados if "INSERT INTO dim_subcategorias" in s]
    assert len(criadas) == 1 and criadas[0][1] == "Financas"
    assert metas[2][1][0] == conn.subcategorias["Financas"]
    assert conn.commits == 1 and conn.rollbacks == 0


def _test_rollback_e_relanca_em_erro(tmp_path):
    conn = _ConexaoFalsa(subcategorias={"Saude": 7}, falhar_em="INSERT INTO dim_metas")
    with pytest.raises(RuntimeError):
        seed.rodar_seed(conn=conn, caminho_csv=str(_csv(tmp_path)))
    assert conn.rollbacks == 1
    assert conn.commits == 0


def _test_modulo_nao_usa_sqlite():
    assert "sqlite3" not in _CAMINHO.read_text(encoding="utf-8")
