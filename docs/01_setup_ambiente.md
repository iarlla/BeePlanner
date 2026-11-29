# 🛠️ Setup de Ambiente - BeePlanner

Este guia descreve os passos para configurar o ambiente de desenvolvimento local para o motor de engenharia de dados do BeePlanner.

## 1. Pré-requisitos
Certifique-se de ter instalado:
- **Python 3.10+**: [Download](https://www.python.org/downloads/)
- **PostgreSQL 15+**: [Download](https://www.postgresql.org/download/)
- **Git**: [Download](https://git-scm.com/)
- **VS Code** (ou IDE de preferência).

## 2. Estrutura de Diretórios
O repositório já vem com a estrutura de pastas pronta. Você não precisa criá-la manualmente. Para ver o mapa completo de pastas e arquivos, consulte [mapa-de-pastas-e-arquivos.md](mapa-de-pastas-e-arquivos.md).

## 3. Ambiente Virtual Python (Virtualenv)
Isolamento das dependências do projeto. A pasta `venv/` fica na raiz do repositório.

Se a pasta `venv/` ainda não existir, crie-a na raiz do projeto:

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

## 4. Instalação de Dependências
O projeto tem um `requirements.txt` na raiz. Todas as dependências têm versão fixada (`==`), e as versões foram testadas com Python 3.12. Os pacotes `flet-desktop` e `flet-web` já vêm instalados por esse arquivo, então a primeira execução da UI não precisa baixá-los. Instale:

```bash
venv/bin/pip install -r requirements.txt
```

A UI é feita em Flet. Para abri-la, rode `venv/bin/python -m app.main` a partir da raiz do repositório.

## 5. Variáveis de Ambiente (`.env`)
O arquivo `example.env`, na raiz, lista todas as variáveis de configuração. Copie-o para `.env` e preencha os valores reais:

```bash
cp example.env .env
```

As variáveis de banco são `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` e `DB_PASSWORD`. Elas são configuradas no [guia de instalação do PostgreSQL](02_install_postgreSQL.md). As demais (e-mail, fuso, calendários e modo de ambiente) são opcionais para o setup inicial.

## 6. Configuração do Google Cloud (Opcional)
Para o script de sincronização (google_tasks_sync.gs):

1. Acesse script.google.com.
2. Habilite o serviço Tasks API no menu de Serviços.

---

## Próximos Passos

1. [02 - Instalação do PostgreSQL](02_install_postgreSQL.md)
2. [03 - Setup do banco](03_setup_banco.md)
3. [04 - Executar o projeto](04_executar_projeto.md)

Volte para o [índice da documentação](README.md) a qualquer momento.
