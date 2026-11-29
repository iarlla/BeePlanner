# Executar o BeePlanner

Este guia leva do repositório clonado até a UI rodando, a CLI de relatos funcionando e os testes passando. Para instalar o Python e criar o ambiente em detalhe, veja `docs/01_setup_ambiente.md`. Para instalar o PostgreSQL, veja `docs/02_install_postgreSQL.md`.

## 1. Pré-requisitos

- **Python 3** com `pip` e o módulo `venv`.
- **PostgreSQL** em execução, com o banco `beeplanner` criado (passos em `docs/02_install_postgreSQL.md`).
- **Git**, para clonar o repositório.

## 2. Ambiente virtual e dependências

Na raiz do projeto:

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
```

As dependências principais são `psycopg2-binary`, `python-dotenv`, `pandas`, `google-api-python-client`, `google-auth-oauthlib`, `jsonschema`, `flet==1.1.4` e `pytest`.

## 3. Arquivo `.env`

Copie o modelo e edite os valores:

```bash
cp example.env .env
```

O `.env` contém senhas e não deve ser versionado (ele já consta no `.gitignore`). Cada variável:

| Variável | Para que serve |
|---|---|
| `DB_HOST` | Endereço do PostgreSQL (ex.: `localhost`). |
| `DB_PORT` | Porta do PostgreSQL (padrão `5432`). |
| `DB_NAME` | Nome do banco (`beeplanner`). |
| `DB_USER` | Usuário do banco (ex.: `postgres`). |
| `DB_PASSWORD` | Senha do usuário do banco. |
| `EMAIL_ADDRESS` | Conta Gmail que envia os relatos por SMTP. |
| `EMAIL_APP_PASSWORD` | Senha de aplicativo dessa conta Google (não é a senha normal). Gere em Segurança da Conta Google. |
| `EMAIL_DESTINATARIO` | Destinatário(s) padrão dos relatórios por e-mail. Aceita lista separada por vírgula. Use `--para` na CLI para sobrescrever. |
| `EMAIL_DEFAULT_DESTINATARY` | **Legado.** Nome antigo de `EMAIL_DESTINATARIO`, usado só como fallback quando a variável nova não está definida. Não use em instalações novas. |
| `TZ_RELATO` | Fuso horário IANA usado para calcular o período dos relatos (padrão `America/Sao_Paulo`). |
| `GOOGLE_CALENDARIOS` | IDs dos calendários do Google a sincronizar, separados por vírgula (padrão `primary`). |
| `GOOGLE_TOKEN_PATH` | Caminho do arquivo de token OAuth (padrão `token.json`). É criado no primeiro sync. |
| `ENV_MODE` | Modo de execução (`development` ou `production`). Está no modelo, mas o código atual não lê esta variável. |

Opcional: `GOOGLE_CLIENT_SECRETS` aponta para o JSON de credenciais OAuth. Se não estiver definida, o código procura `client_secret.json` na mesma pasta do `GOOGLE_TOKEN_PATH` (`app/services/google_tasks_service.py`).

## 4. Banco de dados

A criação do banco, do DDL, dos seeds e das views está em `docs/03_setup_banco.md`, na ordem DDL, seeds e views. Siga esse guia antes de abrir a UI pela primeira vez.

## 5. Google Calendar (opcional)

A sincronização com o Google Tasks e o Calendar só é necessária se você usar esses dados. Sem ela, o restante funciona.

1. No Google Cloud Console, crie credenciais OAuth do tipo **Aplicativo para computador** e baixe o JSON.
2. Salve o JSON como `client_secret.json` na pasta do `GOOGLE_TOKEN_PATH` (ou aponte `GOOGLE_CLIENT_SECRETS` para ele).
3. Rode a sincronização uma vez (seção 7). No primeiro uso, o navegador abre para você autorizar o acesso somente leitura a Tasks e Calendar. Ao final, o token é gravado em `GOOGLE_TOKEN_PATH` e as execuções seguintes não pedem login de novo.

## 6. Executar a UI

Com o ambiente ativo e o `.env` preenchido, a partir da raiz:

```bash
venv/bin/python -m app.main
```

No Windows, use `venv\Scripts\python -m app.main`. A janela desktop abre com as abas Dashboard, Metas e Relato.

Para abrir no navegador, use o Flet em modo web (a versão fixada é a `flet==1.1.4`):

```bash
venv/bin/flet run --web -m app.main
```

Na primeira execução em modo web, o Flet baixa os arquivos do cliente web (`flet-web`). Isso pode levar alguns minutos e exige internet. As execuções seguintes são mais rápidas.

## 7. CLI de relatos

O módulo `app.controllers.relatos_cli` gera e envia os relatos, e também sincroniza o Google. Rode a partir da raiz do projeto.

Sincronizar só o Google:

```bash
venv/bin/python -m app.controllers.relatos_cli sync
```

Gerar e enviar um relato:

```bash
venv/bin/python -m app.controllers.relatos_cli --periodo diario|semanal|mensal|anual
```

Opções:

- `--periodo diario|semanal|mensal|anual`: tipo do relato.
- `--data AAAA-MM-DD`: data de referência. Se omitida, usa a data atual no fuso `TZ_RELATO`.
- `--para EMAIL`: destinatário. Pode repetir a opção. Se omitida, usa `EMAIL_DESTINATARIO`.
- `--simular`: imprime o HTML do relato no terminal e não envia.
- `--sem-sync`: não sincroniza o Google antes de gerar o relato.

Exemplo de simulação para uma semana específica:

```bash
venv/bin/python -m app.controllers.relatos_cli --periodo semanal --data 2026-11-23 --simular
```

Por padrão, o relato sincroniza o Google antes de gerar. Use `--sem-sync` para pular essa etapa.

### Agendamento

Linux/Mac (cron), todo dia às 7h. Use caminhos absolutos:

```cron
0 7 * * * cd /caminho/para/BeePlanner && venv/bin/python -m app.controllers.relatos_cli --periodo diario >> /caminho/para/relatos.log 2>&1
```

Windows (Agendador de Tarefas), uma ação com:

- **Programa:** `C:\caminho\para\BeePlanner\venv\Scripts\python.exe`
- **Argumentos:** `-m app.controllers.relatos_cli --periodo semanal`
- **Iniciar em:** `C:\caminho\para\BeePlanner`

Na aba de disparo, escolha o horário desejado. Marque a opção de executar mesmo sem usuário logado, se for o caso.

## 8. Testes

```bash
venv/bin/python -m pytest -q
```

No Windows, use `venv\Scripts\python -m pytest -q`.

## 9. Problemas comuns

**`column ... does not exist` ou `relation ... does not exist`.** O banco está com um esquema mais antigo que o código. Reaplique o DDL em `database/ddl/` na ordem indicada em `docs/03_setup_banco.md`. Os scripts foram escritos para rodar de novo sem erro.

**`regra_sql_especial` em bancos antigos.** Versões anteriores chamavam essa coluna de `regra_sql_especial` em `dim_frequencias`. O script `database/ddl/03_dim_frequencias.sql` a renomeia para `regra_especial` quando encontra a coluna antiga. Reaplique esse arquivo se o erro aparecer.

**Primeira execução em modo web demorada.** O Flet baixa o `flet-web` na primeira vez (seção 6). Espere o download terminar antes de considerar um travamento.
