# Design: eliminar a pasta scripts/ (migrar o que tem uso para app/)

Data: 2026-11-29 · Nível orq: padrao · Status: aprovado pelo usuário ("Mover e apagar")

## Intenção
`scripts/` acumula utilitários da fase pré-MVC. Parte já foi substituída por `app/`; parte ainda tem uso, mas como wrappers soltos com caminhos fixos. O usuário quer a pasta eliminada: o que tem uso vai para `app/`, o resto é apagado.

## Decisões por arquivo
| Arquivo | Decisão | Motivo |
|---|---|---|
| `scripts/apps_script/google_tasks_sync.gs` | apagar | marcado OBSOLETO; substituído por `app/services/google_tasks_service.py` |
| `scripts/python/Gerador_de_Calendário.py` | apagar | legado; calendário vem de `database/ddl/02_dim_calendario.sql`; cálculo de alvo vive em `calculo_logistico_service` |
| `scripts/python/generate_calendar.py` | apagar | gera CSV de calendário; substituído pelo SQL |
| `scripts/python/agenda_email.py` | apagar | só chama `abrir_janela()`; a tela de Relato já é aba do `app.main` |
| `scripts/python/calc_metas_2026.py` | migrar | vira subcomando `calcular` de `app/controllers/metas_cli.py` |
| `scripts/daily_ops/seed_from_csv.py` | migrar | vira subcomando `importar` de `app/controllers/metas_cli.py` |
| `scripts/python/gerar_data_padrao.py` | migrar | vira função pura em `app/models/datas.py` (ex.: `formatar_data_padrao(momento)`), sem `print` em import |

## Novo comando `app/controllers/metas_cli.py`
- `python -m app.controllers.metas_cli calcular --metas <csv notion> --calendario <csv> --ano 2026 --saida <csv>`: delega a `calculo_logistico_service.calcular_dias_alvo` (comportamento atual de `calculate_targets`, sem nomes de arquivo fixos). Se fizer sentido, o calendário pode vir do banco ou ser gerado em memória; decisão do arquiteto, mantendo o comportamento caracterizado pelos testes atuais.
- `python -m app.controllers.metas_cli importar --csv <arquivo>`: delega a `notion_import_service.ler_csv_metas` + `importar_metas`, conexão via `app.config.configuracao.carregar_config` + `app.models.banco.conectar` (não mais `os.getenv` direto), transação com rollback em erro, código de saída ≠ 0 em falha.
- Sem import de flet (controllers são testáveis sem UI).

## Testes
- `tests/unit/scripts/test_calc_metas_2026.py` e `test_seed_from_csv.py` migram para `tests/unit/controllers/` apontando para `metas_cli` (mesmo comportamento caracterizado).
- `tests/contract/test_contrato_meta_entity.py` passa a usar o `importar` do `metas_cli` (ou o service) em vez do caminho do script.
- `tests/unit/views/test_janela_relato.py::test_agenda_email_so_chama_abrir_janela` é removido (o atalho deixa de existir).
- Teste novo para `formatar_data_padrao` (dia do ano, semana ISO, data fixa).
- `pytest.ini`: `pythonpath = .` (sem `scripts/python`).

## Documentação e bíblia
- `README.md`: árvore sem `scripts/`; remove o atalho `agenda_email.py`; passo "importe o CSV" passa a citar `metas_cli`; seção "Utilitário de Data" aponta para `app/models/datas.py`.
- `docs/`: `01_setup_ambiente.md`, `03_setup_banco.md`, `04_executar_projeto.md`, `mapa-de-pastas-e-arquivos.md`, `roteiro_testes_unitarios.md`, `diagnostico_e_melhorias.md` deixam de citar `scripts/` (ou citam como removido no diagnóstico).
- `specs/` que citam os scripts: atualizar a referência de local quando for instrução vigente; histórico pode ficar.
- Bíblia do orq: nós de `scripts/*` removidos/realocados para os novos nós em `app/`.

## Não objetivos
- Não mudar a lógica de `calculo_logistico_service` nem de `notion_import_service`.
- Não mexer na seção "Visualização (Looker Studio)" do README (fora do escopo).

## Restrições
- `test_ddl_estrutura.py` continua passando (README e `03_setup_banco.md`).
- Ao fim: `scripts/` não existe; `grep -rn "scripts/" app tests docs README.md pytest.ini` não acha referência vigente; suíte inteira passa.
