# Módulo tests/unit/models

25 nós (implementado 25)

- `tests/unit/models/test_calendario.py` (modulo, implementado)
- `tests/unit/models/test_consulta.py` (modulo, implementado)
- `tests/unit/models/test_datas.py` (modulo, implementado)
- `tests/unit/models/test_datas.py#test_formatar_data_padrao_data_fixa_completa` (funcao, implementado) · `def test_formatar_data_padrao_data_fixa_completa()`
- `tests/unit/models/test_datas.py#test_formatar_data_padrao_dia_do_ano_bissexto` (funcao, implementado) · `def test_formatar_data_padrao_dia_do_ano_bissexto()`
- `tests/unit/models/test_datas.py#test_formatar_data_padrao_semana_iso_virada_de_ano` (funcao, implementado) · `def test_formatar_data_padrao_semana_iso_virada_de_ano()`
- `tests/unit/models/test_de_para.py` (modulo, implementado)
- `tests/unit/models/test_de_para.py#test_destino_inexistente_levanta_value_error_antes_de_alterar` (funcao, implementado) · `def test_destino_inexistente_levanta_value_error_antes_de_alterar()`
- `tests/unit/models/test_de_para.py#test_erro_faz_rollback_e_relanca` (funcao, implementado) · `def test_erro_faz_rollback_e_relanca()`
- `tests/unit/models/test_de_para.py#test_mapa_vazio_levanta_value_error_sem_tocar` (funcao, implementado) · `def test_mapa_vazio_levanta_value_error_sem_tocar()`
- `tests/unit/models/test_de_para.py#test_nunca_delete` (funcao, implementado) · `def test_nunca_delete()`
- `tests/unit/models/test_de_para.py#test_sucesso_um_update_por_par_e_commit` (funcao, implementado) · `def test_sucesso_um_update_por_par_e_commit()`
- `tests/unit/models/test_execucao.py` (modulo, implementado)
- `tests/unit/models/test_frequencia.py` (modulo, implementado)
- `tests/unit/models/test_gravacao.py` (modulo, implementado)
- `tests/unit/models/test_meta.py` (modulo, implementado)
- `tests/unit/models/test_meta.py#test_listar_metas_devolve_dataclasses` (funcao, implementado) · `def test_listar_metas_devolve_dataclasses()`
- `tests/unit/models/test_meta.py#test_listar_metas_faz_select_ordenado_e_fecha_cursor` (funcao, implementado) · `def test_listar_metas_faz_select_ordenado_e_fecha_cursor()`
- `tests/unit/models/test_meta.py#test_listar_metas_vazio` (funcao, implementado) · `def test_listar_metas_vazio()`
- `tests/unit/models/test_meta.py#test_meta_e_imutavel` (funcao, implementado) · `def test_meta_e_imutavel()`
- `tests/unit/models/test_meta.py#test_meta_para_dict_devolve_todos_os_campos` (funcao, implementado) · `def test_meta_para_dict_devolve_todos_os_campos()`
- `tests/unit/models/test_meta.py#test_salvar_meta_com_id_faz_update_e_devolve_o_mesmo_id` (funcao, implementado) · `def test_salvar_meta_com_id_faz_update_e_devolve_o_mesmo_id()`
- `tests/unit/models/test_meta.py#test_salvar_meta_sem_id_faz_insert_returning_id_sem_commit` (funcao, implementado) · `def test_salvar_meta_sem_id_faz_insert_returning_id_sem_commit()`
- `tests/unit/models/test_periodo.py` (modulo, implementado)
- `tests/unit/models/test_subcategoria.py` (modulo, implementado)
