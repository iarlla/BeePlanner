"""Conexão PostgreSQL única dos relatos (psycopg2 importado só ao conectar)."""

from app.config.configuracao import Config


def conectar(config: Config):
    """Abre conexão psycopg2 com as credenciais DB_* do Config."""
    import psycopg2

    return psycopg2.connect(
        host=config.db_host,
        port=config.db_port,
        dbname=config.db_name,
        user=config.db_user,
        password=config.db_password,
    )
