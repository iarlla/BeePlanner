# Estrutura de Pastas e Arquivos - BeePlanner (MVC + SDD)

```
BeePlanner/
├── specs/                      # SDD: fonte da verdade (specs antes do código)
│   ├── contextoIA.md           # Contexto, stack, regras de negócio (RN)
│   └── features/               # Uma spec por funcionalidade
├── app/                        # Aplicação Python/Flet (MVC)
│   ├── config/                 # Leitura do .env (configuracao.py)
│   ├── models/                 # Acesso a dados e regras de domínio
│   │                           #   banco, consulta, gravacao, datas, periodo,
│   │                           #   subcategoria, frequencia, calendario, execucao, meta
│   ├── views/                  # Camada de apresentação
│   │   ├── components/         # Componentes Flet (roda_da_vida.py)
│   │   └── email/              # Modelo HTML dos relatos (relato.py)
│   ├── controllers/            # Orquestração entre views e models
│   └── services/               # Integrações: email_service (SMTP), google_tasks_service (Google Tasks),
│                               #   calculo_logistico_service (cálculo), notion_import_service (Notion)
├── database/                   # PostgreSQL: ddl/, views/, seeds/
├── prototypes/                 # Protótipos de UI (HTML/CSS/JS) — referência visual
├── scripts/                    # Utilitários avulsos (apps_script, daily_ops, python)
├── data/                       # raw/ e processed/
├── tests/                      # Espelha app/: config, models, views, services, scripts
└── docs/                       # Guias de setup e documentação
```

Imports a partir da raiz: `from app.models.consulta import Item`.
