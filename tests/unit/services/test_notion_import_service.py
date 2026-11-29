"""Testes de ler_csv_metas e importar_metas (conexão falsa, sem banco)."""
import pytest

from app.services.notion_import_service import importar_metas, ler_csv_metas


class _Cursor:
    def __init__(self, conn):
        self.conn = conn
        self._res = None

    def execute(self, sql, params=None):
        self.conn.executados.append((sql, params))
        if self.conn.falhar_em and self.conn.falhar_em in sql:
            raise RuntimeError("falha simulada")
        texto = " ".join(sql.split()).upper()
        if texto.startswith("SELECT ID FROM DIM_SUBCATEGORIAS"):
            area = params[0]
            subs = self.conn.subcategorias
            self._res = (subs[area],) if area in subs else None
        elif texto.startswith("INSERT INTO DIM_SUBCATEGORIAS"):
            novo = 100 + len(self.conn.subcategorias)
            self.conn.subcategorias[params[1]] = novo
            self._res = (novo,)
        else:
            self._res = None

    def fetchone(self):
        return self._res

    def close(self):
        pass


class _Conn:
    def __init__(self, subcategorias=None, falhar_em=None):
        self.executados = []
        self.subcategorias = dict(subcategorias or {})
        self.falhar_em = falhar_em
        self.commits = 0
        self.rollbacks = 0

    def cursor(self):
        return _Cursor(self)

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


def test_ler_csv_metas_devolve_dicts(tmp_path):
    linhas = ler_csv_metas(_csv(tmp_path))
    assert len(linhas) == 3
    assert linhas[0] == {
        "area": "Saude", "titulo": "Correr", "frequencia_id": "2",
        "total_dias_100": "100", "alvo_75_percent": "75",
    }


def test_importar_metas_insere_e_cria_subcategoria(tmp_path):
    conn = _Conn(subcategorias={"Saude": 7})
    n = importar_metas(conn, ler_csv_metas(str(_csv(tmp_path))))
    assert n == 3
    metas = [p for s, p in conn.executados if "INSERT INTO dim_metas" in s]
    assert metas[0] == (7, 2, "Correr", 100, 75)
    assert metas[1] == (7, 1, "Dormir 8h", 365, 274)
    assert metas[2][0] == conn.subcategorias["Financas"]
    criadas = [p for s, p in conn.executados if "INSERT INTO dim_subcategorias" in s]
    assert criadas == [("Financas", "Financas")]
    assert conn.commits == 1 and conn.rollbacks == 0


def test_importar_metas_rollback_e_relanca(tmp_path):
    conn = _Conn(subcategorias={"Saude": 7}, falhar_em="INSERT INTO dim_metas")
    with pytest.raises(RuntimeError):
        importar_metas(conn, ler_csv_metas(_csv(tmp_path)))
    assert conn.rollbacks == 1 and conn.commits == 0
