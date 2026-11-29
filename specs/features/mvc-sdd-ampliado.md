# Spec — BeePlanner MVC + SDD ampliado (F06–F10)

Data: 2026-11-29 · Nível orq: padrão · Pré-requisito: F05 mesclada (CLI em app/controllers/relatos_cli.py, janela em app/views/janela_relato.py, testes em tests/controllers/).

## Restrições gerais
- Stack fixa: Python + Flet + PostgreSQL. Sem API HTTP (sem specs/api).
- prototypes/ é só referência visual; não é alterado.
- Cada fase termina com `venv/bin/python -m pytest -q` verde (75 testes atuais + os novos).
- Movimentações de arquivo com `git mv`.

## F06 — SDD
- specs/domain/: ETE_001_roda_da_vida.md (RN1 3–12 eixos, RN2 De-Para), ETE_002_calculo_metas.md (total_dias_100, alvo_75_percent, regra dos 75%), ETE_003_calendario.md, ETE_004_relatos.md — extraídos de specs/contextoIA.md e specs/features/.
- specs/schemas/: notion_import.schema.json, google_tasks.schema.json, meta_entity.schema.json (JSON Schema draft 2020-12).

## F07 — Testes
- git mv dos testes para tests/unit/{config,models,services,views,controllers,scripts}.
- tests/contract/: valida models e mapeamentos (sync_google, seed/notion) contra specs/schemas.
- jsonschema em requirements.txt.

## F08 — Banco
- database/ddl renumerado por dependência: 00_base, 01_dim_subcategorias, 02_dim_calendario, 03_dim_frequencias, 04_dim_metas, 05_fact_execucoes, 06_fact_itens_agenda, 07_diario_bordo, 08_configuracao_roda, 09_dim_eixos.
- master_schema.sql, schema_dinamico.sql e QUADRANTE.SQL consolidados nesses arquivos (e removidos).
- Seeds em database/seeds/; DML crítico com BEGIN/COMMIT.

## F09 — Models e services
- app/models/{subcategoria,calendario,frequencia,meta,execucao}.py.
- Renomear app/services/envio.py → email_service.py; sync_google.py + google_api.py → google_tasks_service.py; atualizar imports e testes.
- calculo_logistico_service.py a partir de scripts/python/calc_metas_2026.py (removido na F16; ver app/controllers/metas_cli.py / app.main) — testes de caracterização ANTES da migração.
- notion_import_service.py a partir de scripts/daily_ops/seed_from_csv.py (removido na F16; ver app/controllers/metas_cli.py / app.main).
- Mantidos: banco, consulta, gravacao, datas, periodo. O .gs continua, marcado obsoleto.

## F10 — UI Flet
- flet em requirements.txt (versão fixada).
- Entrypoint: app/main.py (ft.app), executável por `python -m app.main`.
- Controllers: meta_controller, calendario_controller, sync_controller, dashboard_controller.
- Views app/views/dashboard/ e app/views/metas/ em Flet, a partir de prototypes/ (mobile-first, componentizadas).
- app/views/components/roda_da_vida.py atualizado para a API atual do Flet (3 a 12 eixos, RN1).
- De-Para de eixos (RN2) em transação SQL (BEGIN/COMMIT), sem deletar metas.
- A janela Tkinter da F05 (app/views/janela_relato.py) é migrada para view Flet e o Tkinter removido; atalho agenda_email.py passa a abrir a view Flet.
