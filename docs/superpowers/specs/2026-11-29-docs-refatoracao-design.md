# Design: refatoração da pasta docs/ e guia de execução

Data: 2026-11-29 · Nível orq: padrao · Status: aprovado pelo usuário

## Intenção
O usuário quer saber como executar o BeePlanner e quer que toda a documentação de `docs/` reflita o projeto atual (MVC em `app/`, UI Flet, PostgreSQL com DDL/seeds/views em `database/`, CLI de relatos, sync com Google Calendar), após as fases F01–F12.

## Objetivos
1. Criar `docs/04_executar_projeto.md` — guia passo a passo:
   - pré-requisitos (Python, PostgreSQL), venv e `pip install -r requirements.txt`;
   - `.env` a partir de `example.env`, explicando cada variável (DB_*, EMAIL_*, EMAIL_DESTINATARIO, TZ_RELATO, GOOGLE_CALENDARIOS, GOOGLE_TOKEN_PATH, ENV_MODE);
   - banco: aponta para `03_setup_banco.md` (ordem DDL → seeds → views);
   - Google Calendar (opcional): credenciais OAuth e geração do token no primeiro `sync`;
   - executar a UI: `venv/bin/python -m app.main` (janela desktop) e, opcionalmente, no navegador (Flet em modo web);
   - CLI de relatos: `python -m app.controllers.relatos_cli sync` e `--periodo diario|semanal|mensal|anual`, agendamento (cron/Agendador do Windows);
   - testes: `venv/bin/python -m pytest -q`;
   - problemas comuns: tela com "column ... does not exist"/"relation ... does not exist" (banco desatualizado → reaplicar DDL idempotente), `regra_sql_especial` em bancos antigos (resolvido pelo `03_dim_frequencias.sql`), primeira execução web baixando `flet-web`.
2. Criar `docs/README.md` — índice da pasta com ordem de leitura.
3. Atualizar `01_setup_ambiente.md`, `02_install_postgreSQL.md`, `03_setup_banco.md`, `mapa-de-pastas-e-arquivos.md`: remover "1.0"/"Fase 1", alinhar à estrutura real, links cruzados entre os documentos.
4. Reescrever:
   - `roteiro_testes_unitarios.md`: a suíte real (pytest, `tests/unit/*`, `tests/contract/*`, `pytest.ini`), como rodar tudo/um módulo, o que cada grupo cobre;
   - `diagnostico_e_melhorias.md`: diagnóstico atual — o que foi corrigido nas fases, pendências abertas conhecidas (tela de Metas mostra ids de eixo/frequência em vez de nomes; metas 1 e 2 do `initial_data.sql` sem alvo/eixo) e melhorias sugeridas;
   - `dashboard_blueprint.md`: o dashboard Flet atual (`DashboardController.resumo`, roda da vida com 3 a 12 eixos, progresso por eixo, base `vw_dashboard_final`/views), sem Looker Studio.
5. `README.md` da raiz: apenas um link para `docs/04_executar_projeto.md` (e para `docs/README.md`).

## Não objetivos
- Nenhuma alteração de código, SQL ou testes de produto.
- Não corrigir as pendências citadas no diagnóstico (só documentá-las).
- Não mexer nas imagens de `docs/Assets/`.

## Restrições
- `tests/unit/database/test_ddl_estrutura.py` lê `docs/03_setup_banco.md` e `README.md`: ambos devem continuar citando os 10 DDL na ordem 00→09, `initial_data.sql`, `02_roda_da_vida.sql` e as views na ordem `vw_expectativa_metas` → `vw_radar_roda_da_vida` → `vw_dashboard_final`.
- Comandos e caminhos citados devem existir no repositório (verificáveis).
- Português do Brasil; Markdown simples.

## Abordagens
- **Escolhida:** um guia de execução novo e numerado (04) + índice + revisão de todos os .md, reescrevendo os dois obsoletos (decisão do usuário).
- Descartadas: arquivar os obsoletos em `docs/historico/` ou apagá-los (o usuário escolheu reescrever); concentrar tudo no README da raiz (deixaria `docs/` desatualizada).

## Deixado ao executor
Tom e nível de detalhe de cada seção, desde que verificáveis contra o código; divisão das tarefas.
