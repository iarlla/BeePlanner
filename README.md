# BeePlanner

##  Life Engineering 2026: Roda da Vida & Tracker

> "O que não é medido não é gerenciado." — W. Edwards Deming

Este repositório contém a suíte de engenharia de dados pessoal projetada para monitorar, registrar e analisar o progresso de metas anuais baseadas na metodologia "Roda da Vida". O objetivo principal é garantir uma aderência de **75%** nas metas definidas para o ano de 2026.

## 🏗 Arquitetura do Sistema

O projeto opera em três camadas principais: **Planejamento (Database)**, **Execução (Ingestão)** e **Registro (Journaling)**.

```mermaid
graph TD
    User((Iarla)) -->|Conclui Tarefa| GTasks[Google Tasks]
    User -->|Envia Ata Diária| PyApp[App Python Journaling]
    
    subgraph "Camada de Ingestão"
        GTasks -->|Sync via API| GAS[Google Apps Script]
        GAS -->|Insert| DB_Fact[fact_execucoes]
        PyApp -->|SMTP| Gmail[Gmail Server]
    end
    
    subgraph "Camada de Dados (Star Schema)"
        DB_Fact --> DB[(PostgreSQL)]
        Cal[dim_calendario] --> DB
        Meta[dim_metas] --> DB
        Freq[dim_frequencias] --> DB
    end
    
    subgraph "Camada de Visualização"
        DB -->|Views SQL| Looker[Looker Studio Dashboard]
        Looker -->|KPIs| Feedback[Análise de 75%]
    end

```

---

## 📂 Estrutura do Projeto

```text
/
├── specs/                      # SDD: specs e regras de negócio (fonte da verdade)
│   ├── contextoIA.md
│   └── features/
│
├── app/                        # Aplicação Python/Flet (MVC)
│   ├── config/                 # Leitura do .env
│   ├── models/                 # Acesso a dados e domínio (banco, consulta, gravacao, datas, periodo, subcategoria, frequencia, calendario, execucao, meta)
│   ├── views/                  # components/ (Flet) e email/ (modelo HTML dos relatos)
│   ├── controllers/            # Orquestração view <-> model
│   └── services/               # email_service (SMTP), google_tasks_service (Google Tasks), calculo_logistico_service (cálculo de metas), notion_import_service (importação Notion)
│
├── database/                   # Modelagem SQL (Star Schema): ddl/, views/, seeds/
├── prototypes/                 # Protótipos de UI (HTML/CSS/JS)
│
├── scripts/
│   ├── python/                 # Utilitários (calendário, metas, agenda_email.py)
│   ├── apps_script/            # google_tasks_sync.gs (Tasks -> DB)
│   └── daily_ops/              # seed_from_csv.py
│
├── tests/                      # Espelha app/ (config, models, views, services, scripts)
└── docs/                       # Documentação e Blueprints
```

---

## 🚀 Funcionalidades

### 1. Motor de Metas (Core)

Monitoramento baseado em dados reais vs. expectativa de calendário.

* **Cálculo Dinâmico:** Scripts Python calculam exatamente quantos dias uma meta deve ocorrer em 2026 (ex: "Podcast às Terças e Quintas" = 105 ocorrências).
* **Regra dos 75%:** KPIs automáticos que indicam se o progresso atual garante a aprovação anual.

### 2. Automação de Tarefas (Google Tasks)

Script `Google Apps Script` que roda diariamente para capturar tarefas concluídas ("Check-ins") e persistir no banco de dados analítico.

### 3. Diário de Bordo / Ata (Python App) 🆕

Interface em Flet (`app/views/janela_relato.py`), aberta pelo `app/main.py` ou pelo atalho `scripts/python/agenda_email.py`, para formalizar o encerramento do dia e enviar os relatos.

* **Feature:** Envio de e-mail formatado via SMTP (Gmail).
* **Padronização:** Assunto automático com o "Dia do Ano" (ex: *Ata do dia 45*), facilitando a busca futura.
* **Logs:** Gera timestamps detalhados com locale `pt_BR`.

---

## 🛠 Instalação e Configuração

### Pré-requisitos

* Python 3.10+
* PostgreSQL (Local ou Cloud)
* Conta Google (Para Tasks API e App Password do Gmail)

### 1. Configuração do Banco de Dados

Execute os scripts na ordem:

1. DDL em `database/ddl/`, na ordem `00_base.sql` → `01_dim_subcategorias.sql` → `02_dim_calendario.sql` → `03_dim_frequencias.sql` → `04_dim_metas.sql` → `05_fact_execucoes.sql` → `06_fact_itens_agenda.sql` → `07_diario_bordo.sql` → `08_configuracao_roda.sql` → `09_dim_eixos.sql`
2. Seeds em `database/seeds/`: `initial_data.sql` (popula frequências e categorias) e depois `02_roda_da_vida.sql`
3. Importe o CSV gerado por `calc_metas_2026.py` para a tabela `dim_metas`.
4. Views em `database/views/`, na ordem de dependência: `vw_expectativa_metas.sql` → `vw_radar_roda_da_vida.sql` → `vw_dashboard_final.sql`. Observação: `vw_dashboard_final` depende de `vw_expectativa_metas`, então esta deve ser criada antes.

> Guia completo de execução: [docs/04_executar_projeto.md](docs/04_executar_projeto.md). Índice da documentação: [docs/README.md](docs/README.md).

### 2. Configuração do App (Flet)

A interface é feita em Flet. Não há mais Tkinter: a janela de relato antiga foi migrada para Flet.

1. Instale as dependências na raiz do repositório. O `requirements.txt` fixa `flet` (versão `1.1.4`) junto com as demais bibliotecas:
```bash
venv/bin/pip install -r requirements.txt
```
2. Configure as credenciais de App do Gmail (App Password, nunca a senha real) no `.env`, conforme `app/config/`. Não versione o `.env`.
3. Execução da aplicação principal (navegação entre dashboard, metas e relato), a partir da **raiz do repositório**:
```bash
venv/bin/python -m app.main
```
4. Atalho de envio manual dos relatos. `scripts/python/agenda_email.py` não tem lógica própria: apenas abre a view Flet de relato (`abrir_janela`):
```bash
venv/bin/python scripts/python/agenda_email.py
```

*A view de relato permite escolher o tipo (diário, semanal, mensal ou anual), o destinatário, editar o HTML e enviar. No diário, o envio inclui a ata do dia.*

### 4. Agendamento dos relatos (CLI)

Os relatos e a sincronização do Google rodam pelo módulo `app.controllers.relatos_cli`, sem abrir janela. Todos os comandos devem ser executados a partir da **raiz do repositório**.

**1a autorização OAuth (uma vez):** coloque o `client_secret.json` do app instalado em `~/.config/beeplanner/` (ou aponte `GOOGLE_CLIENT_SECRETS` para ele) e rode:

```bash
python -m app.controllers.relatos_cli sync
```

Na primeira execução o navegador abre para autorizar o acesso ao Google Tasks e ao Google Calendar. O token é salvo em `GOOGLE_TOKEN_PATH` (padrão `~/.config/beeplanner/google_token.json`) e renovado automaticamente nas próximas execuções. Faça essa autorização em uma máquina com navegador, antes de agendar.

**Relatos:** `--periodo` aceita `diario`, `semanal`, `mensal` ou `anual`. Use `--simular` para imprimir o HTML sem enviar.

```bash
python -m app.controllers.relatos_cli --periodo diario
```

**Linux (cron):** edite com `crontab -e`. Os exemplos usam o venv `venv/` na raiz:

```cron
# Diário: todas as noites às 23:30
30 23 * * * cd /caminho/para/BeePlanner && venv/bin/python -m app.controllers.relatos_cli --periodo diario
# Semanal: domingo às 22:00
0 22 * * 0 cd /caminho/para/BeePlanner && venv/bin/python -m app.controllers.relatos_cli --periodo semanal
# Mensal: dia 1º às 08:00
0 8 1 * * cd /caminho/para/BeePlanner && venv/bin/python -m app.controllers.relatos_cli --periodo mensal
# Anual: 1º de janeiro às 08:00
0 8 1 1 * cd /caminho/para/BeePlanner && venv/bin/python -m app.controllers.relatos_cli --periodo anual
```

**Windows (Agendador de Tarefas):** crie uma tarefa para cada período com:

* **Programa/script:** `C:\caminho\para\BeePlanner\venv\Scripts\python.exe`
* **Argumentos:** `-m app.controllers.relatos_cli --periodo diario` (troque `diario` por `semanal`, `mensal` ou `anual`)
* **Iniciar em:** `C:\caminho\para\BeePlanner` (a raiz do repositório)
* **Disparadores:** diário às 23:30; semanal, domingo às 22:00; mensal, dia 1º às 08:00; anual, 1º/jan às 08:00.

### 3. Utilitário de Data (`gerar_data_padrao.py`)

Módulo auxiliar que formata datas no padrão brasileiro com metadados de engenharia (Dia do Ano, Semana ISO).

* **Output:** `Dia 045, Semana 07 - Sexta-feira, 14 de Fevereiro de 2026`
* Utilizado para cabeçalhos de logs e assuntos de email.

---

## 📊 Visualização (Looker Studio)

O Dashboard consome a view `vw_dashboard_final` e apresenta:

1. **Radar Chart:** Equilíbrio da Roda da Vida.
2. **Gauges:** Progresso individual por meta (Alvo: 75%).
3. **Status:** Indicadores booleanos (✅ SUCESSO / ⚠️ ATENÇÃO).

---

## 📝 Autora

**Iarla** - *Engenheira de Software*
Projeto pessoal para gestão de alta performance e tracking de hábitos.
