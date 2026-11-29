import sys
from pathlib import Path

import pandas as pd

_RAIZ = str(Path(__file__).resolve().parents[2])
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)

from app.services.calculo_logistico_service import calcular_dias_alvo  # noqa: E402


def calculate_targets(notion_csv, calendar_csv):
    df_metas = pd.read_csv(notion_csv)
    df_cal = pd.read_csv(calendar_csv)
    resultado = calcular_dias_alvo(df_metas, df_cal, 2026)
    resultado.to_csv("metas_processadas_2026.csv", index=False)


if __name__ == "__main__":
    calculate_targets("notion_metas.csv", "dim_calendario.csv")
