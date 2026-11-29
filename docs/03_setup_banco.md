# 🗄️ Setup do Banco de Dados - BeePlanner

Esquema relacional (Star Schema) definido em `database/`: `ddl/`, `seeds/` e `views/`.

Pré-requisito: PostgreSQL instalado, conforme [02_install_postgreSQL.md](02_install_postgreSQL.md). Depois de montar o banco, siga para [04_executar_projeto.md](04_executar_projeto.md). Índice geral da documentação: [README](README.md).

## 1. Criação do Database
No seu cliente SQL (pgAdmin, DBeaver ou psql), execute:

```sql
CREATE DATABASE beeplanner;
```

## 2. DDL (Definição de Tabelas)
Execute os arquivos de `database/ddl/` na ordem abaixo, para respeitar as Foreign Keys:

1. `database/ddl/00_base.sql`
2. `database/ddl/01_dim_subcategorias.sql`
3. `database/ddl/02_dim_calendario.sql`
4. `database/ddl/03_dim_frequencias.sql`
5. `database/ddl/04_dim_metas.sql`
6. `database/ddl/05_fact_execucoes.sql`
7. `database/ddl/06_fact_itens_agenda.sql`
8. `database/ddl/07_diario_bordo.sql`
9. `database/ddl/08_configuracao_roda.sql`
10. `database/ddl/09_dim_eixos.sql`

## 3. Seeds (Dados Iniciais Obrigatórios)
Execute os arquivos de `database/seeds/` após o DDL. Cada um está envolto em `BEGIN;` / `COMMIT;`:

1. `database/seeds/initial_data.sql` (frequências e subcategorias básicas)
2. `database/seeds/02_roda_da_vida.sql`

Depois, calcule os dias-alvo com `venv/bin/python -m app.controllers.metas_cli calcular` e importe o CSV para a tabela `dim_metas` com `venv/bin/python -m app.controllers.metas_cli importar`.

## 4. Views (Lógica de Negócio)
Crie as views de `database/views/` após o DDL e os seeds, na ordem de dependência:

1. `database/views/vw_expectativa_metas.sql`
2. `database/views/vw_radar_roda_da_vida.sql`
3. `database/views/vw_dashboard_final.sql`

Observação: `vw_dashboard_final` depende de `vw_expectativa_metas`, então esta deve ser criada antes.
