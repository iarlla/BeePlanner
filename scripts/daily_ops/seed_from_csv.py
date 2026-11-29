"""Carga de metas_12_areas.csv no PostgreSQL.

Resolve a subcategoria de cada área em dim_subcategorias (criando-a se faltar)
e insere as metas em dim_metas.subcategoria_id. Tudo numa transação: em erro,
faz rollback e relança a exceção.
"""
import csv
import os
import sys


def _conectar():
    import psycopg2

    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT") or None,
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )


def _ler_csv(caminho_csv):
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


def rodar_seed(conn=None, caminho_csv='metas_12_areas.csv') -> None:
    linhas = _ler_csv(caminho_csv)
    propria = conn is None
    if propria:
        conn = _conectar()
    cursor = conn.cursor()
    try:
        cache = {}
        for row in linhas:
            sub_id = _resolver_subcategoria(cursor, row["area"].strip(), cache)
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
        print(f"Seed finalizado: {len(cache)} áreas e {len(linhas)} metas inseridas.")
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        if propria:
            conn.close()


if __name__ == "__main__":
    try:
        rodar_seed()
    except Exception as e:
        print(f"Erro na transação: {e}", file=sys.stderr)
        sys.exit(1)
