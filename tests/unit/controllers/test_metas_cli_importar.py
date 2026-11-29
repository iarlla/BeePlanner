from pathlib import Path

import pytest

from app.controllers import metas_cli

_CAMINHO = Path(metas_cli.__file__)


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


def test_insere_metas_com_subcategoria_id(tmp_path):
    conn = _ConexaoFalsa(subcategorias={"Saude": 7})
    total = metas_cli.importar_csv(_csv(tmp_path), conn=conn)
    assert total == 3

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


def test_rollback_e_relanca_em_erro(tmp_path):
    conn = _ConexaoFalsa(subcategorias={"Saude": 7}, falhar_em="INSERT INTO dim_metas")
    with pytest.raises(RuntimeError):
        metas_cli.importar_csv(_csv(tmp_path), conn=conn)
    assert conn.rollbacks == 1
    assert conn.commits == 0


def test_modulo_nao_usa_sqlite():
    assert "sqlite3" not in _CAMINHO.read_text(encoding="utf-8")


def test_sem_conn_abre_com_config_e_fecha(tmp_path, monkeypatch):
    conn = _ConexaoFalsa(subcategorias={"Saude": 7})
    fechadas = []
    conn.close = lambda: fechadas.append(True)
    recebidas = []

    def _conectar(config):
        recebidas.append(config)
        return conn

    monkeypatch.setattr(metas_cli, "conectar", _conectar)
    cfg = object()
    assert metas_cli.importar_csv(_csv(tmp_path), config=cfg) == 3
    assert recebidas == [cfg]
    assert fechadas == [True]


def test_sem_conn_fecha_mesmo_em_erro(tmp_path, monkeypatch):
    conn = _ConexaoFalsa(subcategorias={"Saude": 7}, falhar_em="INSERT INTO dim_metas")
    fechadas = []
    conn.close = lambda: fechadas.append(True)
    monkeypatch.setattr(metas_cli, "conectar", lambda config: conn)
    with pytest.raises(RuntimeError):
        metas_cli.importar_csv(_csv(tmp_path), config=object())
    assert fechadas == [True]
    assert conn.rollbacks == 1


def test_modulo_nao_le_env_direto():
    texto = _CAMINHO.read_text(encoding="utf-8")
    assert "os.getenv" not in texto
    assert "load_dotenv" not in texto


def test_main_importar_sucesso(tmp_path, monkeypatch, capsys):
    conn = _ConexaoFalsa(subcategorias={"Saude": 7})
    conn.close = lambda: None
    monkeypatch.setattr(metas_cli, "carregar_config", lambda: object())
    monkeypatch.setattr(metas_cli, "conectar", lambda config: conn)
    assert metas_cli.main(["importar", "--csv", str(_csv(tmp_path))]) == 0
    assert "3" in capsys.readouterr().out


def test_main_importar_csv_ausente_devolve_erro(tmp_path, capsys):
    rc = metas_cli.main(["importar", "--csv", str(tmp_path / "nao_existe.csv")])
    assert rc != 0
    assert capsys.readouterr().err.strip()


def test_main_importar_erro_de_banco_devolve_erro(tmp_path, monkeypatch, capsys):
    conn = _ConexaoFalsa(subcategorias={"Saude": 7}, falhar_em="INSERT INTO dim_metas")
    conn.close = lambda: None
    monkeypatch.setattr(metas_cli, "carregar_config", lambda: object())
    monkeypatch.setattr(metas_cli, "conectar", lambda config: conn)
    rc = metas_cli.main(["importar", "--csv", str(_csv(tmp_path))])
    assert rc != 0
    assert conn.rollbacks == 1
    assert "falha simulada" in capsys.readouterr().err
