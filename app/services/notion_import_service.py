"""Importação de metas a partir do CSV (ponto de entrada: app.controllers.metas_cli, subcomando importar).

Resolve a subcategoria de cada área em dim_subcategorias (criando-a se faltar)
e insere as metas em dim_metas.subcategoria_id. Tudo numa transação: em erro,
faz rollback e relança a exceção.
"""
import csv
from pathlib import Path


def ler_csv_metas(caminho_csv: str | Path) -> list[dict]:
    with open(caminho_csv, newline="", encoding="utf-8") as arq:
        return list(csv.DictReader(arq))


def _resolver_subcategoria(cursor, area, cache):
    if area in cache:
        return cache[area]
    cursor.execute(
        "SELECT id FROM dim_subcategorias WHERE area_vida = %s ORDER BY id LIMIT 1",
        (area,),
    )
    linha = cursor.fetchone()
    if linha is None:
        cursor.execute(
            "INSERT INTO dim_subcategorias (nome, area_vida) VALUES (%s, %s) RETURNING id",
            (area, area),
        )
        linha = cursor.fetchone()
    cache[area] = linha[0]
    return linha[0]


def importar_metas(conn, linhas: list[dict]) -> int:
    cursor = conn.cursor()
    try:
        cache = {}
        for row in linhas:
            sub_id = _resolver_subcategoria(cursor, str(row["area"]).strip(), cache)
            cursor.execute(
                "INSERT INTO dim_metas (subcategoria_id, frequencia_id, titulo, "
                "total_dias_100, alvo_75_percent) VALUES (%s, %s, %s, %s, %s)",
                (
                    sub_id,
                    int(row["frequencia_id"]),
                    row["titulo"],
                    int(row["total_dias_100"]),
                    int(row["alvo_75_percent"]),
                ),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
    return len(linhas)
