# Módulo tests/contract

22 nós (implementado 22)

- `tests/contract/conftest.py` (modulo, implementado)
- `tests/contract/conftest.py#schemas_validos` (funcao, implementado) · `def schemas_validos() -> dict`
- `tests/contract/conftest.py#validador` (funcao, implementado) · `def validador(schemas_validos)`
- `tests/contract/test_contrato_google_tasks.py` (modulo, implementado)
- `tests/contract/test_contrato_google_tasks.py#test_check_schema_dos_tres_schemas` (funcao, implementado) · `def test_check_schema_dos_tres_schemas(schemas_validos)`
- `tests/contract/test_contrato_google_tasks.py#test_exemplos_validam_no_schema` (funcao, implementado) · `def test_exemplos_validam_no_schema(validador, tarefa)`
- `tests/contract/test_contrato_google_tasks.py#test_mapear_tarefa_respeita_contrato` (funcao, implementado) · `def test_mapear_tarefa_respeita_contrato(validador, tarefa, esperado)`
- `tests/contract/test_contrato_google_tasks.py#test_tarefa_sem_id_rejeitada` (funcao, implementado) · `def test_tarefa_sem_id_rejeitada(validador)`
- `tests/contract/test_contrato_meta_entity.py` (modulo, implementado)
- `tests/contract/test_contrato_meta_entity.py#test_alvo_negativo_rejeitado` (funcao, implementado) · `def test_alvo_negativo_rejeitado(validador)`
- `tests/contract/test_contrato_meta_entity.py#test_campo_extra_rejeitado` (funcao, implementado) · `def test_campo_extra_rejeitado(validador)`
- `tests/contract/test_contrato_meta_entity.py#test_insert_do_seed_valida_no_schema` (funcao, implementado) · `def test_insert_do_seed_valida_no_schema(validador, tmp_path)`
- `tests/contract/test_contrato_meta_entity.py#test_meta_para_dict_com_id_e_eixo_valida_no_schema` (funcao, implementado) · `def test_meta_para_dict_com_id_e_eixo_valida_no_schema(validador)`
- `tests/contract/test_contrato_meta_entity.py#test_meta_para_dict_com_titulo_vazio_e_rejeitado_pelo_schema` (funcao, implementado) · `def test_meta_para_dict_com_titulo_vazio_e_rejeitado_pelo_schema(validador)`
- `tests/contract/test_contrato_meta_entity.py#test_meta_para_dict_sem_id_valida_no_schema` (funcao, implementado) · `def test_meta_para_dict_sem_id_valida_no_schema(validador)`
- `tests/contract/test_contrato_meta_entity.py#test_meta_valida_aceita` (funcao, implementado) · `def test_meta_valida_aceita(validador)`
- `tests/contract/test_contrato_notion_import.py` (modulo, implementado)
- `tests/contract/test_contrato_notion_import.py#test_linha_com_frequencia_zero_rejeitada` (funcao, implementado) · `def test_linha_com_frequencia_zero_rejeitada(validador, frequencia)`
- `tests/contract/test_contrato_notion_import.py#test_linha_com_inteiros_valida` (funcao, implementado) · `def test_linha_com_inteiros_valida(validador)`
- `tests/contract/test_contrato_notion_import.py#test_linha_com_titulo_vazio_rejeitada` (funcao, implementado) · `def test_linha_com_titulo_vazio_rejeitada(validador)`
- `tests/contract/test_contrato_notion_import.py#test_linha_sem_titulo_rejeitada` (funcao, implementado) · `def test_linha_sem_titulo_rejeitada(validador)`
- `tests/contract/test_contrato_notion_import.py#test_linhas_do_csv_validam` (funcao, implementado) · `def test_linhas_do_csv_validam(validador, indice)`
