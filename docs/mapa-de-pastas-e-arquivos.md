# Estrutura de Pastas e Arquivos - BeePlanner (MVC + SDD)

Este mapa descreve a organização real do repositório. Para o índice da documentação, veja [docs/README.md](README.md). Para como executar o projeto, veja [04_executar_projeto.md](04_executar_projeto.md).

```
BeePlanner/
├── app/                        # Aplicação Python/Flet (MVC)
│   ├── main.py                 # Ponto de entrada da UI (python -m app.main)
│   ├── config/                 # Leitura do .env (configuracao.py)
│   ├── models/                 # Acesso a dados e regras de domínio
│   │                           #   banco, consulta, gravacao, datas, periodo, de_para,
│   │                           #   subcategoria, frequencia, calendario, execucao, meta
│   ├── controllers/            # Orquestração entre views e models
│   │                           #   calendario, dashboard, meta, metas_cli (CLI de metas: calcular, importar),
│   │                           #   relatos_cli (CLI de relatos), sync
│   ├── views/                  # Camada de apresentação
│   │   ├── components/         # Componentes Flet (cartao_meta.py, roda_da_vida.py)
│   │   ├── dashboard/          # Tela do dashboard (dashboard_view.py)
│   │   ├── email/              # Modelo HTML dos relatos (relato.py)
│   │   ├── metas/              # Tela de metas (metas_view.py)
│   │   └── janela_relato.py    # Janela de relato
│   └── services/               # Integrações: email_service (SMTP), google_tasks_service (Google Tasks),
│                               #   calculo_logistico_service (cálculo), notion_import_service (Notion)
├── database/                   # PostgreSQL
│   ├── ddl/                    # Tabelas, na ordem 00_base → 09_dim_eixos
│   ├── seeds/                  # Dados iniciais (initial_data.sql, 02_roda_da_vida.sql)
│   └── views/                  # Views de consulta (vw_expectativa_metas, vw_radar_roda_da_vida, vw_dashboard_final)
├── specs/                      # SDD: fonte da verdade (specs antes do código)
│   ├── contextoIA.md           # Contexto, stack, regras de negócio (RN)
│   ├── domain/                 # Especificações de domínio (ETE_001 a ETE_004)
│   ├── features/               # Uma spec por funcionalidade
│   └── schemas/               # Schemas JSON (Google Tasks, Meta, Notion)
├── tests/                      # Suíte pytest
│   ├── unit/                   # Espelha app/: config, controllers, database, models, services, views
│   └── contract/               # Testes de contrato com os schemas em specs/schemas/
├── docs/                       # Guias de setup, execução e documentação
│   ├── 01_setup_ambiente.md
│   ├── 02_install_postgreSQL.md
│   ├── 03_setup_banco.md
│   ├── 04_executar_projeto.md
│   ├── Assets/                 # Imagens usadas na documentação
│   └── mapa-de-pastas-e-arquivos.md
├── data/                       # Dados de apoio: raw/ (exportações) e processed/ (resultados)
├── prototypes/                 # Protótipos de UI (HTML/CSS/JS) — referência visual
├── pytest.ini                  # Configuração do pytest
├── requirements.txt            # Dependências Python
└── example.env                 # Modelo do arquivo .env
```

Imports a partir da raiz: `from app.models.consulta import Item`.

A pasta `scripts/` foi removida na F16. Os utilitários que ela continha passaram a viver em `app/`: o cálculo de dias-alvo e a importação do CSV de metas em `app/controllers/metas_cli.py` (subcomandos `calcular` e `importar`), e a data padrão em `app/models/datas.py` (`formatar_data_padrao`).
