"""Cálculo dos dias-alvo das metas (ponto de entrada: app.controllers.metas_cli, subcomando calcular).

Função pura sobre DataFrames: não lê nem grava arquivos.
"""
import pandas as pd

_MAPA_DIAS = {
    'sunday': 0, 'monday': 1, 'tuesday': 2, 'wednesday': 3, 'thursday': 4,
    'friday': 5, 'saturday': 6,
    'domingo': 0, 'segunda': 1, 'terça': 2, 'quarta': 3, 'quinta': 4,
    'sexta': 5, 'sábado': 6,
}


def _dias_da_meta(row, df_cal_ano: pd.DataFrame) -> int:
    freq = str(row['Frequência']).lower()
    detalhe = str(row['Week/day/month']).lower()

    if 'diária' in freq or 'todo dia' in detalhe:
        return len(df_cal_ano)

    alvos = [idx for nome, idx in _MAPA_DIAS.items() if nome in detalhe]
    if alvos:
        return len(df_cal_ano[df_cal_ano['dia_semana'].isin(alvos)])

    # Fallbacks estatísticos
    if '2 semanal' in freq:
        return 104
    if 'mensal' in freq:
        return 12
    return 0


def calcular_dias_alvo(df_metas: pd.DataFrame, df_cal: pd.DataFrame, ano: int = 2026) -> pd.DataFrame:
    """Devolve cópia de df_metas com total_dias_100 e alvo_75_percent."""
    resultado = df_metas.copy()
    df_cal_ano = df_cal[df_cal['ano'] == ano]
    totais = [_dias_da_meta(row, df_cal_ano) for _, row in resultado.iterrows()]
    resultado['total_dias_100'] = pd.Series(totais, index=resultado.index, dtype='int64')
    resultado['alvo_75_percent'] = (resultado['total_dias_100'] * 0.75).round().astype(int)
    return resultado
