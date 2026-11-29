"""Contrato: parâmetros de INSERT do seed contra meta_entity.schema.json."""
import importlib.util
from pathlib import Path

import jsonschema
import pytest

from app.models.meta import Meta

_CAMINHO = Path(__file__).resolve().parents[2] / "scripts" / "daily_ops" / "seed_from_csv.py"
_spec = importlib.util.spec_from_file_location("seed_from_csv_contrato", _CAMINHO)
_seed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_seed)

_COLUNAS = ("subcategoria_id", "frequencia_id", "titulo", "total_dias_100", "alvo_75_percent")
_META_OK = {"subcategoria_id": 1, "frequencia_id": 2, "titulo": "Correr",
            "total_dias_100": 100, "alvo_75_percent": 75}


class _CursorFalso:
    def __init__(self, conn):
        self.conn = conn
        self._resultado = None

    def execute(self, sql, params=None):
        self.conn.executados.append((sql, params))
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


class _ConexaoFalsa:
    def __init__(self):
        self.executados = []
        self.subcategorias = {"Saude": 7}

    def cursor(self):
        return _CursorFalso(self)

    def commit(self):
        pass

    def rollback(self):
        pass


def _metas_inseridas(tmp_path):
    arq = tmp_path / "metas.csv"
    arq.write_text(
        "area,titulo,frequencia_id,total_dias_100,alvo_75_percent\n"
        "Saude,Correr,2,100,75\n"
        "Saude,Dormir 8h,1,365,274\n"
        "Financas,Poupar,3,12,9\n",
        encoding="utf-8",
    )
    conn = _ConexaoFalsa()
    _seed.rodar_seed(conn=conn, caminho_csv=str(arq))
    return [
        dict(zip(_COLUNAS, params))
        for sql, params in conn.executados
        if " ".join(sql.split()).upper().startswith("INSERT INTO DIM_METAS")
    ]


def test_insert_do_seed_valida_no_schema(validador, tmp_path):
    metas = _metas_inseridas(tmp_path)
    assert len(metas) == 3
    for meta in metas:
        validador("meta_entity").validate(meta)
    assert metas[0] == {"subcategoria_id": 7, "frequencia_id": 2, "titulo": "Correr",
                        "total_dias_100": 100, "alvo_75_percent": 75}


def test_meta_valida_aceita(validador):
    validador("meta_entity").validate(_META_OK)


def test_alvo_negativo_rejeitado(validador):
    with pytest.raises(jsonschema.ValidationError):
        validador("meta_entity").validate(dict(_META_OK, alvo_75_percent=-1))


def test_campo_extra_rejeitado(validador):
    with pytest.raises(jsonschema.ValidationError):
        validador("meta_entity").validate(dict(_META_OK, extra="x"))


def test_meta_para_dict_sem_id_valida_no_schema(validador):
    meta = Meta(id=None, subcategoria_id=1, eixo_id=None, frequencia_id=2,
                titulo="Correr", total_dias_100=100, alvo_75_percent=75)
    validador("meta_entity").validate(meta.para_dict())


def test_meta_para_dict_com_id_e_eixo_valida_no_schema(validador):
    meta = Meta(id=9, subcategoria_id=1, eixo_id=4, frequencia_id=2,
                titulo="Dormir 8h", total_dias_100=365, alvo_75_percent=274)
    validador("meta_entity").validate(meta.para_dict())


def test_meta_para_dict_com_titulo_vazio_e_rejeitado_pelo_schema(validador):
    meta = Meta(id=None, subcategoria_id=1, eixo_id=None, frequencia_id=2,
                titulo="", total_dias_100=100, alvo_75_percent=75)
    with pytest.raises(jsonschema.ValidationError):
        validador("meta_entity").validate(meta.para_dict())
