# Módulo tests/unit/scripts

16 nós (implementado 16)

- `tests/unit/scripts/test_calc_metas_2026.py` (modulo, implementado)
- `tests/unit/scripts/test_calc_metas_2026.py#test_alvo_75_percent_arredondado` (funcao, implementado) · `def test_alvo_75_percent_arredondado(_saida): # 104*0.75=78; 12*0.75=9; 4*0.75=3; 2*0.75=1.5 -> 2; 14*0.75=10.5 -> 10 (round half to even)`
- `tests/unit/scripts/test_calc_metas_2026.py#test_alvo_75_percent_arredondamento_bancario` (funcao, implementado) · `def test_alvo_75_percent_arredondamento_bancario(tmp_path, monkeypatch): # 6 dias -> 4.5 -> 4 (pandas round: metade para par)`
- `tests/unit/scripts/test_calc_metas_2026.py#test_apenas_ano_2026_e_considerado` (funcao, implementado) · `def test_apenas_ano_2026_e_considerado(tmp_path, monkeypatch)`
- `tests/unit/scripts/test_calc_metas_2026.py#test_colunas_originais_preservadas_e_novas_adicionadas` (funcao, implementado) · `def test_colunas_originais_preservadas_e_novas_adicionadas(_saida)`
- `tests/unit/scripts/test_calc_metas_2026.py#test_diaria_conta_todos_os_dias_de_2026` (funcao, implementado) · `def test_diaria_conta_todos_os_dias_de_2026(_saida)`
- `tests/unit/scripts/test_calc_metas_2026.py#test_dias_citados_tem_prioridade_sobre_fallback` (funcao, implementado) · `def test_dias_citados_tem_prioridade_sobre_fallback(tmp_path, monkeypatch)`
- `tests/unit/scripts/test_calc_metas_2026.py#test_dois_semanal_sem_dias_retorna_104` (funcao, implementado) · `def test_dois_semanal_sem_dias_retorna_104(_saida)`
- `tests/unit/scripts/test_calc_metas_2026.py#test_domingo_mapeia_para_zero` (funcao, implementado) · `def test_domingo_mapeia_para_zero(_saida)`
- `tests/unit/scripts/test_calc_metas_2026.py#test_mapa_de_dias_e_zero_based_com_domingo_zero_sem_correcao` (funcao, implementado) · `def test_mapa_de_dias_e_zero_based_com_domingo_zero_sem_correcao(tmp_path, monkeypatch): # Documenta: o script assume dia_semana 0 = domingo. Se o calendário usar # 0 = segunda (convenção weekday() do`
- `tests/unit/scripts/test_calc_metas_2026.py#test_mensal_retorna_12` (funcao, implementado) · `def test_mensal_retorna_12(_saida)`
- `tests/unit/scripts/test_calc_metas_2026.py#test_sem_regra_retorna_zero` (funcao, implementado) · `def test_sem_regra_retorna_zero(_saida)`
- `tests/unit/scripts/test_calc_metas_2026.py#test_semanal_com_dias_em_ingles` (funcao, implementado) · `def test_semanal_com_dias_em_ingles(_saida): # monday=1, wednesday=3 -> 2 ocorrências de cada em 14 dias`
- `tests/unit/scripts/test_calc_metas_2026.py#test_semanal_com_dias_em_portugues` (funcao, implementado) · `def test_semanal_com_dias_em_portugues(_saida): # segunda=1, sexta=5`
- `tests/unit/scripts/test_calc_metas_2026.py#test_todo_dia_no_detalhe_conta_todos_os_dias_de_2026` (funcao, implementado) · `def test_todo_dia_no_detalhe_conta_todos_os_dias_de_2026(_saida)`
- `tests/unit/scripts/test_seed_from_csv.py` (modulo, implementado)
