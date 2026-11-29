"""Escrita do sync no PostgreSQL: upsert de itens, check-ins de metas e marcadores incrementais.

Nada é apagado: itens são gravados por upsert em (origem, id_externo).
"""
from __future__ import annotations

from datetime import datetime

_SQL_UPSERT_ITEM = """
INSERT INTO fact_itens_agenda
    (origem, id_externo, tipo, titulo, data, inicio, fim, status, concluida_em)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (origem, id_externo) DO UPDATE SET
    tipo = EXCLUDED.tipo,
    titulo = EXCLUDED.titulo,
    data = EXCLUDED.data,
    inicio = EXCLUDED.inicio,
    fim = EXCLUDED.fim,
    status = EXCLUDED.status,
    concluida_em = EXCLUDED.concluida_em,
    atualizado_em = now()
"""

_SQL_BUSCA_META = """
SELECT id FROM dim_metas
WHERE lower(trim(titulo)) = lower(trim(%s))
ORDER BY id
LIMIT 1
"""

_SQL_LIGA_META = """
UPDATE fact_itens_agenda SET meta_id = %s, atualizado_em = now()
WHERE origem = %s AND id_externo = %s
"""

_SQL_CHECKIN = """
INSERT INTO fact_execucoes (meta_id, data_conclusao, fonte_origem)
VALUES (%s, %s, %s)
ON CONFLICT (meta_id, data_conclusao) DO NOTHING
"""

_SQL_LER_MARCADOR = "SELECT marcador FROM sync_google_estado WHERE fonte = %s"

_SQL_GRAVAR_MARCADOR = """
INSERT INTO sync_google_estado (fonte, marcador)
VALUES (%s, %s)
ON CONFLICT (fonte) DO UPDATE SET
    marcador = EXCLUDED.marcador,
    atualizado_em = now()
"""

_COLUNAS = ("origem", "id_externo", "tipo", "titulo", "data",
            "inicio", "fim", "status", "concluida_em")

_FONTE_CHECKIN = "Google Tasks"


def upsert_itens(conn, itens: list[dict]) -> int:
    """Grava itens por ON CONFLICT (origem, id_externo) DO UPDATE; devolve a quantidade."""
    if not itens:
        return 0
    with conn.cursor() as cur:
        for item in itens:
            cur.execute(_SQL_UPSERT_ITEM, tuple(item.get(c) for c in _COLUNAS))
    return len(itens)


def registrar_checkins(conn, itens: list[dict]) -> int:
    """Gera check-ins para tarefas concluídas cujo título casa com dim_metas.titulo.

    Devolve quantos check-ins novos foram inseridos (conflitos não contam).
    """
    inseridos = 0
    with conn.cursor() as cur:
        for item in itens:
            if item.get("tipo") != "tarefa" or item.get("status") != "concluida":
                continue
            cur.execute(_SQL_BUSCA_META, (item.get("titulo") or "",))
            linha = cur.fetchone()
            if not linha:
                continue
            meta_id = linha[0]
            cur.execute(_SQL_LIGA_META, (meta_id, item["origem"], item["id_externo"]))
            cur.execute(_SQL_CHECKIN, (meta_id, item["data"], _FONTE_CHECKIN))
            if cur.rowcount and cur.rowcount > 0:
                inseridos += 1
    return inseridos


def ler_marcador(conn, fonte: str) -> datetime | None:
    """Lê o marcador da última sincronização da fonte; None na primeira execução."""
    with conn.cursor() as cur:
        cur.execute(_SQL_LER_MARCADOR, (fonte,))
        linha = cur.fetchone()
    return linha[0] if linha else None


def gravar_marcador(conn, fonte: str, valor: datetime) -> None:
    """Grava (upsert) o marcador da fonte após sync bem-sucedido."""
    with conn.cursor() as cur:
        cur.execute(_SQL_GRAVAR_MARCADOR, (fonte, valor))
