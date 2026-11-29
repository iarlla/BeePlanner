# Roteiro de Testes - BeePlanner

Este documento descreve a suíte de testes automatizados existente no projeto, como executá-la e o que cada grupo cobre.

## 1. Ferramenta e configuração

- Runner: **pytest**.
- Configuração em `pytest.ini`:
  - `pythonpath = .`: permite importar o pacote `app` a partir da raiz.
  - `testpaths = tests`: a coleta parte de `tests/`.
  - `python_functions = test_* _test_*`: funções de teste são as que começam com `test_` ou `_test_`.

## 2. Organização da suíte

```
tests/
├── contract/     contratos contra JSON Schemas em specs/schemas/
└── unit/         testes unitários, por subpasta do código
    ├── config/
    ├── controllers/
    ├── database/
    ├── models/
    ├── services/
    ├── views/
    └── test_main.py
```

## 3. Como rodar

A partir da raiz do repositório, com o venv do projeto:

```bash
# Suíte completa
venv/bin/python -m pytest -q

# Um módulo
venv/bin/python -m pytest -q tests/unit/models/test_meta.py

# Um teste isolado
venv/bin/python -m pytest -q tests/unit/models/test_meta.py::test_meta_e_imutavel
```

O comando de testes configurado para o projeto é `venv/bin/python -m pytest -q`.

## 4. O que cada grupo cobre

### 4.1 Contrato (`tests/contract/`)
Valida payloads e linhas de dados contra os JSON Schemas em `specs/schemas/`. `conftest.py` carrega os schemas como fixtures.
- `test_contrato_google_tasks.py`: payloads da API Google Tasks contra `google_tasks.schema.json` e o mapeamento.
- `test_contrato_meta_entity.py`: parâmetros de INSERT do seed contra `meta_entity.schema.json`.
- `test_contrato_notion_import.py`: linhas do CSV de metas (export do Notion) contra `notion_import.schema.json`.

### 4.2 Unitários (`tests/unit/`)

- **config/**: `test_configuracao.py` cobre a leitura da configuração da aplicação.
- **controllers/**: `CalendarioController`, `DashboardController`, `MetaController` e `SyncController` com models e serviços substituídos por dublês; `test_relatos_cli.py` testa a CLI de relatos sem banco, Google ou SMTP; `test_metas_cli_calcular.py` fixa o subcomando `calcular` (cálculo dos dias-alvo, incluindo regras de frequência e arredondamento de 75%); `test_metas_cli_importar.py` cobre o subcomando `importar` (CSV de metas) com conexão falsa.
- **database/**: `test_ddl_estrutura.py` verifica a ordem e a presença dos arquivos DDL, seeds e views documentados; `test_migracao_frequencias.py` verifica o bloco de migração de frequências no SQL.
- **models/**: entidades e acesso a dados (`calendario`, `consulta`, `datas`, `de_para`, `execucao`, `frequencia`, `gravacao`, `meta`, `periodo`, `subcategoria`) usando cursores falsos, sem banco real. `test_datas.py` cobre `formatar_data_padrao`, que substituiu o antigo `gerar_data_padrao.py`.
- **services/**: cálculo logístico (função pura sobre DataFrames), e-mail, mapeamento e OAuth do Google Tasks, orquestração do sync do Google Tasks e importação do Notion (conexão falsa).
- **views/**: componentes e telas Flet (dashboard, metas, relato por e-mail, janela de relato, roda da vida), sem abrir janela real.
- **test_main.py**: ponto de entrada da aplicação `app/main.py`.

## 5. Convenções

- Testes de controllers, models e services não acessam banco, Google ou SMTP reais: usam monkeypatch ou classes falsas (`_CursorFalso`, `_ConexaoFalsa`).
- Ao alterar contratos (schemas, seeds ou DDL), rodar também `tests/contract/` e `tests/unit/database/`.
