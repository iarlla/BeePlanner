"""Controller das metas para a UI: lista, salva e reatribui eixos sem SQL próprio."""

from __future__ import annotations

from typing import Callable

from app.models.de_para import aplicar_de_para
from app.models.frequencia import listar_frequencias
from app.models.meta import Meta, listar_metas, salvar_meta
from app.models.subcategoria import listar_subcategorias


class MetaController:
    """Orquestra os models de meta; recebe uma fábrica de conexão e fecha cada conexão."""

    def __init__(self, fabrica_conexao: Callable):
        self._fabrica = fabrica_conexao

    def listar(self) -> list[dict]:
        """Devolve as metas como dict, com os nomes da frequência e da subcategoria."""
        conn = self._fabrica()
        try:
            metas = listar_metas(conn)
            frequencias = {f.id: f.nome for f in listar_frequencias(conn)}
            subcategorias = {s.id: s.nome for s in listar_subcategorias(conn)}
        finally:
            conn.close()
        resultado = []
        for meta in metas:
            linha = meta.para_dict()
            linha["frequencia"] = frequencias.get(meta.frequencia_id)
            linha["subcategoria"] = subcategorias.get(meta.subcategoria_id)
            resultado.append(linha)
        return resultado

    def salvar(self, meta: Meta) -> int:
        """Grava a meta numa transação (commit, ou rollback e relança) e devolve o id."""
        conn = self._fabrica()
        try:
            try:
                id_meta = salvar_meta(conn, meta)
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            return id_meta
        finally:
            conn.close()

    def trocar_eixos(self, mapa: dict[int, int]) -> int:
        """Aplica o De-Para de eixos (origem -> destino) e devolve as metas movidas."""
        conn = self._fabrica()
        try:
            return aplicar_de_para(conn, mapa)
        finally:
            conn.close()
