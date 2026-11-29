# Diagnóstico e Melhorias — BeePlanner

> **Projeto**: BeePlanner (Roda da Vida e Tracker de metas 2026)
> **Base**: histórico git (commits `F01` a `F12`) e estado atual do código
> **Status**: diagnóstico atualizado após as fases F01–F12

---

## 1. Resumo

O diagnóstico original (anterior às fases F01–F12) apontava erros de SQL, scripts duplicados na raiz, credenciais fictícias no código, um `seed_from_csv.py` que dependia de SQLite e um `.gs` com filtro de data errado. Boa parte desses pontos já foi tratada. Esta versão registra o que foi corrigido, o que ainda está aberto e as melhorias sugeridas.

---

## 2. O que foi corrigido (F01–F12)

Resumo por fase, com base nos títulos dos commits `chore(orq)` e no estado atual do repositório.

| Fase | Correção |
| :--- | :--- |
| F01 | Datas em ISO nos relatos, no calendário e na data padrão; semana ISO no `beeplanner.js`; base de testes com pytest. |
| F02 | DDL de itens da agenda e marcador do sync; seed das metas no PostgreSQL; `example.env` e dependências. |
| F02b | Configuração centralizada em `configuracao.py`, com a conexão dos relatos usando essa configuração. |
| F03 / F03b | Mapeamento de tarefas e eventos do Google; gravação do sync no PostgreSQL; OAuth de app instalado; cancelados preservados. |
| F04 | Consulta dos itens e da ata; modelo HTML dos quatro relatos; envio SMTP. |
| F05 | CLI `python -m app.controllers.relatos_cli`; atalho `agenda_email`; `.gs` obsoleto removido. |
| F06 | ETE de Roda da Vida, cálculo de metas, calendário e relatos; JSON Schemas de importação Notion, Google Tasks e Meta. |
| F07 | Testes movidos para `tests/unit`; contratos de importação e do Google Tasks. |
| F08 | Schema SQL reorganizado em `database/ddl/00` a `09`; seeds em `database/seeds` com `BEGIN/COMMIT`; schemas antigos removidos; teste estrutural do banco. |
| F09 | Models de subcategoria, frequência, calendário, execução e meta; `email_service.py`; `google_tasks_service.py`; cálculo migrado para `calculo_logistico_service.py` (com testes de caracterização antes da migração); `notion_import_service.py`. |
| F10 | UI em Flet substituindo o Tkinter; controllers de meta, calendário, sync e dashboard; De-Para de eixos em transação; entrypoint `app/main.py`. |
| F11 | `resumo()` trata `alvo_75_percent` nulo como 0. |
| F12 | Views na ordem de dependência no README e no setup; renomeação de `regra_sql_especial` para `regra_especial` em bancos antigos. |
| F16 | Pasta `scripts/` removida. `calc_metas_2026.py` virou `metas_cli calcular`; `seed_from_csv.py` virou `metas_cli importar` (em `app/controllers/metas_cli.py`); `gerar_data_padrao.py` virou `formatar_data_padrao` (em `app/models/datas.py`); os scripts restantes (`agenda_email.py`, `generate_calendar.py`, `Gerador_de_Calendário.py`, `google_tasks_sync.gs`) foram apagados, com a função coberta por `relatos_cli`, pelo model de calendário e pelo serviço de Google Tasks. |

### Problemas do diagnóstico original que não existem mais

- **Arquivos soltos na raiz** (`create.sql`, `insert.sql`, `view.sql`, `agenda_email.py`, `syncTasksToDatabase.ty`): a raiz do workspace hoje contém apenas o diretório `BeePlanner/`.
- **Modelo estático e dinâmico concorrentes**: o DDL atual é único, em `database/ddl/` (`00_base.sql` a `09_dim_eixos.sql`), com `dim_eixos` e `configuracao_roda`. As views em `database/views/` (`vw_dashboard_final.sql`, `vw_expectativa_metas.sql`, `vw_radar_roda_da_vida.sql`) são carregadas na ordem de dependência.
- **Credenciais fictícias em `agenda_email.py`**: o envio de e-mail e a conexão foram movidos para a configuração centralizada, lida do `.env`.
- **`seed_from_csv.py` com SQLite**: substituído pela importação em `notion_import_service.py`, que grava no PostgreSQL. Na F16, o CSV de metas passou a ser importado pelo subcomando `importar` de `app/controllers/metas_cli.py`.
- **Três scripts de calendário concorrentes**: a dimensão de calendário passou a usar ISO (F01 e F02), e o cálculo foi consolidado em `calculo_logistico_service.py` (F09).
- **Filtro `completedMin` errado no `.gs`**: o script antigo foi removido e a versão atual do sync trata a janela de 24 horas.

---

## 3. Pendências abertas

### 3.1. Tela de Metas mostra ids em vez de nomes

- **Onde**: `app/views/metas/metas_view.py` (campos `subcategoria_id`, `eixo_id` e `frequencia_id` com rótulos "id") e `app/views/components/cartao_meta.py` (linha 18, exibe `Frequência {meta.frequencia_id}`).
- **Efeito**: o usuário vê números no lugar de nomes de eixo e de frequência.
- **Correção sugerida**: buscar os nomes com a view ou com um join em `dim_eixos`, `dim_subcategorias` e `dim_frequencias`, e exibir o nome no cartão e no formulário. Os ids continuam sendo usados apenas para gravação.

### 3.2. Metas 1 e 2 de `initial_data.sql` sem alvo e sem eixo

- **Onde**: `database/seeds/initial_data.sql`, seção 3 (metas de exemplo).
- **Efeito**: as metas "30 min de Exercício físico" e "1 capítulo da Bíblia" são inseridas apenas com `subcategoria_id`, `frequencia_id`, `titulo` e `nivel_de_realidade`. `alvo_75_percent` e `eixo_id` ficam nulos. A F11 faz `resumo()` tratar alvo nulo como 0, então essas metas aparecem com meta zero e não entram no radar por eixo.
- **Correção sugerida**: definir o alvo e o eixo no seed, ou remover essas duas metas de exemplo, já que o seed `02_roda_da_vida.sql` cadastra as metas oficiais com `eixo_id`, `total_dias_100` e `alvo_75_percent`.

---

## 4. Melhorias sugeridas

Esta seção não contém correções de código. São propostas para as próximas fases.

### 4.1. Dados e banco

1. **Migração versionada**: hoje a ordem dos DDLs, views e seeds é mantida pelo README e pelo setup. Uma ferramenta de migração (Alembic ou similar), ou um script único de setup, evitaria erro de ordem.
2. **Seeds sem metas incompletas**: validar, no seed, que toda meta tenha `eixo_id` e `alvo_75_percent` antes de inserir (ver 3.2).
3. **Teste estrutural do banco**: ampliar o teste da F08 para checar que as views sobem sem erro em um banco vazio.

### 4.2. Interface

1. **Nomes no lugar de ids** (ver 3.1), começando pela tela de Metas e pelo cartão de meta.
2. **Dashboard**: conferir se os valores exibidos usam as mesmas regras de `resumo()` e das views, para não divergir.

### 4.3. Código e testes

1. **Testes de regressão do cálculo**: manter os testes de caracterização de `calc_metas_2026` como referência para `calculo_logistico_service.py`, e cobrir os casos de frequência (dias da semana, dia útil, "1º Domingo do Mês").
2. **Sync do Google**: adicionar teste com o contrato JSON de Google Tasks para cobrir tarefas canceladas e concluídas na janela.
3. **Relatos por e-mail**: testar o HTML dos quatro relatos com dados fixos, sem SMTP real.

### 4.4. Próximos passos

1. Corrigir as duas pendências da seção 3.
2. Revisar a documentação de `docs/` após cada mudança de schema, já que o mapa de pastas e os guias de setup dependem dela.
3. Avaliar uma API web só se a UI Flet não atender às necessidades de uso.
