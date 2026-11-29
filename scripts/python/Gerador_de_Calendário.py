import pandas as pd
import datetime

def generate_calendar_dimension(year_start, year_end):
    start = datetime.date(year_start, 1, 1)
    end = datetime.date(year_end, 12, 31)
    df_cal = pd.DataFrame({"data": pd.date_range(start, end)})
    
    df_cal["ano"] = df_cal["data"].dt.year
    df_cal["mes"] = df_cal["data"].dt.month
    df_cal["dia_semana"] = df_cal["data"].dt.dayofweek + 1 # ISO: 1=Segunda, 7=Domingo
    df_cal["is_weekend"] = df_cal["dia_semana"] >= 6
    
    # Exemplo de lógica para 10º dia útil (simplificado)
    # Aqui você poderia adicionar feriados usando a lib 'holidays'
    return df_cal

def calculate_goal_target(meta_row, calendar_df, year=2026):
    cal = calendar_df[calendar_df["ano"] == year]
    freq = str(meta_row['Frequência']).lower()
    detail = str(meta_row['Week/day/month']).lower()
    
    if 'diária' in freq or 'todo dia' in detail:
        return len(cal)
    
    # Mapeamento de dias para metas semanais
    day_map = {'monday':1, 'tuesday':2, 'wednesday':3, 'thursday':4, 'friday':5, 'saturday':6, 'sunday':7,
               'segunda':1, 'terça':2, 'quarta':3, 'quinta':4, 'sexta':5, 'sábado':6, 'domingo':7}
    
    target_days = [idx for name, idx in day_map.items() if name in detail]
    
    if target_days:
        return len(cal[cal["dia_semana"].isin(target_days)])
    
    # Fallbacks baseados na sua estrutura
    if '2 semanal' in freq: return 104
    if 'mensal' in freq: return 12
    return 1

# Execução
calendario = generate_calendar_dimension(2026, 2026)
# O cálculo exato já foi processado e está na tabela abaixo.
