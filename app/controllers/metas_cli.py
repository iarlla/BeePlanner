"""Linha de comando das metas: python -m app.controllers.metas_cli.

Subcomandos:
    calcular --metas <csv notion> --calendario <csv> [--ano 2026] --saida <csv>
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from app.services.calculo_logistico_service import calcular_dias_alvo


def calcular_metas(
    caminho_metas: str | Path,
    caminho_calendario: str | Path,
    ano: int,
    caminho_saida: str | Path,
) -> int:
    """Lê os CSVs, calcula os dias-alvo e grava em caminho_saida; devolve o nº de metas."""
    df_metas = pd.read_csv(caminho_metas)
    df_cal = pd.read_csv(caminho_calendario)
    resultado = calcular_dias_alvo(df_metas, df_cal, ano)
    resultado.to_csv(caminho_saida, index=False)
    return len(resultado)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m app.controllers.metas_cli")
    sub = parser.add_subparsers(dest="comando", required=True)
    calc = sub.add_parser("calcular", help="calcula os dias-alvo das metas")
    calc.add_argument("--metas", required=True, help="CSV de metas exportado do Notion")
    calc.add_argument("--calendario", required=True, help="CSV dim_calendario")
    calc.add_argument("--ano", type=int, default=2026)
    calc.add_argument("--saida", required=True, help="CSV de saída")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.comando == "calcular":
            n = calcular_metas(args.metas, args.calendario, args.ano, args.saida)
            print(f"{n} metas gravadas em {args.saida}")
            return 0
    except Exception as exc:  # noqa: BLE001
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
