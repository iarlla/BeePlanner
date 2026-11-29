"""Linha de comando dos relatos e do sync, para o agendador (cron / Agendador de Tarefas).

Uso (a partir da raiz):
    python -m app.controllers.relatos_cli --periodo diario|semanal|mensal|anual
        [--data AAAA-MM-DD] [--para email] [--simular] [--sem-sync]
    python -m app.controllers.relatos_cli sync

Nunca abre janela nem grava a ata: no diário, a ata existente entra só como leitura.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date, datetime

from app.config.configuracao import Config, carregar_config
from app.models.banco import conectar
from app.models.consulta import buscar_ata, buscar_itens
from app.models.periodo import periodo, referencia_padrao
from app.services.email_service import enviar_relato
from app.services.google_api import obter_servicos
from app.services.sync_google import sincronizar
from app.views.email.relato import assunto_relato, montar_relato

_TIPOS = ("diario", "semanal", "mensal", "anual")


def _hoje(config: Config) -> date:
    return datetime.now(config.tz_relato).date()


def _data(texto: str) -> date:
    try:
        return date.fromisoformat(texto)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"data inválida (use AAAA-MM-DD): {texto}") from exc


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="python -m app.controllers.relatos_cli",
        description="Gera e envia relatos do BeePlanner; 'sync' só sincroniza o Google.",
    )
    p.add_argument("comando", nargs="?", choices=["sync"], help="sync: só sincroniza o Google")
    p.add_argument("--periodo", choices=_TIPOS)
    p.add_argument("--data", type=_data, help="data de referência AAAA-MM-DD")
    p.add_argument("--para", action="append", help="destinatário (pode repetir)")
    p.add_argument("--simular", action="store_true", help="imprime o HTML sem enviar")
    p.add_argument("--sem-sync", action="store_true", help="não sincroniza o Google antes")
    return p


def _sync(conn, config: Config) -> None:
    contagem = sincronizar(conn, obter_servicos(config), config)
    print(f"sync: {contagem}", file=sys.stderr)


def _relato(conn, config: Config, args: argparse.Namespace) -> int:
    tipo = args.periodo
    referencia = args.data or referencia_padrao(tipo, _hoje(config))
    inicio, fim, rotulo = periodo(tipo, referencia)
    itens = buscar_itens(conn, inicio, fim)
    ata = buscar_ata(conn, inicio) if tipo == "diario" else None
    html = montar_relato(tipo, inicio, fim, rotulo, itens, ata)
    assunto = assunto_relato(tipo, rotulo)
    if args.simular:
        print(html)
        return 0
    para = args.para or list(config.destinatarios)
    if not para:
        print("erro: nenhum destinatário (use --para ou EMAIL_DESTINATARIO)", file=sys.stderr)
        return 2
    ok, msg = enviar_relato(config, para, assunto, html)
    if not ok:
        print(f"erro no envio: {msg}", file=sys.stderr)
        return 1
    print(f"enviado: {assunto} -> {', '.join(para)}", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code or 0)
    if args.comando is None and args.periodo is None:
        print("erro: informe --periodo ou o subcomando sync", file=sys.stderr)
        return 2

    conn = None
    try:
        config = carregar_config()
        conn = conectar(config)
        if args.comando == "sync":
            _sync(conn, config)
            return 0
        if not args.sem_sync:
            _sync(conn, config)
        return _relato(conn, config, args)
    except Exception as exc:  # noqa: BLE001 - a CLI devolve código != 0
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:  # noqa: BLE001
                pass


if __name__ == "__main__":
    sys.exit(main())
