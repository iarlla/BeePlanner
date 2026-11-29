"""Carga de metas_12_areas.csv no PostgreSQL.

Wrapper de compatibilidade: a lógica vive em app/services/notion_import_service.py
(ler_csv_metas + importar_metas, numa transação com rollback em erro).
"""
import os
import sys
from pathlib import Path

_RAIZ = str(Path(__file__).resolve().parents[2])


def _garantir_raiz():
    if _RAIZ not in sys.path:
        sys.path.insert(0, _RAIZ)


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


def rodar_seed(conn=None, caminho_csv='metas_12_areas.csv') -> None:
    _garantir_raiz()
    from app.services.notion_import_service import importar_metas, ler_csv_metas

    linhas = ler_csv_metas(caminho_csv)
    propria = conn is None
    if propria:
        conn = _conectar()
    try:
        total = importar_metas(conn, linhas)
        print(f"Seed finalizado: {total} metas inseridas.")
    finally:
        if propria:
            conn.close()


if __name__ == "__main__":
    try:
        rodar_seed()
    except Exception as e:
        print(f"Erro na transação: {e}", file=sys.stderr)
        sys.exit(1)
