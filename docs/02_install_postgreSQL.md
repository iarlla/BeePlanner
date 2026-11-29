
Abra seu terminal e siga os passos:

### 1. Instalação dos Pacotes

Vamos instalar o PostgreSQL e o pacote `contrib` (que tem extensões úteis), além do `libpq-dev` que é **obrigatório** para instalar bibliotecas Python depois.

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib libpq-dev

```

### 2. Iniciar e Habilitar o Serviço

Garanta que o banco inicie sempre que você ligar o computador.

```bash
sudo systemctl start postgresql
sudo systemctl enable postgresql

```

Para verificar se está rodando (deve aparecer "Active: active (exited)"):

```bash
sudo systemctl status postgresql

```

### 3. Configurar a Senha do Usuário `postgres`

Por padrão, o Linux cria um usuário chamado `postgres` sem senha definida para acesso externo. Como o seu arquivo `.env` (criado a partir do `example.env`) espera a variável `DB_PASSWORD`, vamos definir uma senha agora.

1. Entre no prompt do PostgreSQL:
```bash
sudo -u postgres psql

```


2. Agora você está dentro do terminal SQL (`postgres=#`). Digite este comando (não esqueça o ponto e vírgula):
```sql
ALTER USER postgres PASSWORD 'sua_senha_secreta';

```


*(Dica: Use a mesma senha que você colocou em `DB_PASSWORD` no arquivo `.env` ou atualize o arquivo depois).*
3. Saia do terminal SQL:
```sql
\q

```



### 4. Criar o Banco de Dados `beeplanner`

Ainda no terminal do Linux, vamos usar o utilitário `createdb` para já deixar o banco pronto para receber suas tabelas. O nome do banco deve ser o mesmo de `DB_NAME` no `.env`.

```bash
sudo -u postgres createdb beeplanner

```

### 5. Conferir o `.env`

As variáveis de conexão do `.env` devem bater com o que você configurou:

```ini
DB_HOST=localhost
DB_PORT=5432
DB_NAME=beeplanner
DB_USER=postgres
DB_PASSWORD=sua_senha_secreta
```

---

### 6. Verificação de Engenharia (Teste de Conexão)

Vamos garantir que o Python vai conseguir conectar. Tente logar no banco recém-criado usando a senha que você definiu:

```bash
psql -h localhost -U postgres -d beeplanner

```

* Ele vai pedir a senha. Digite-a.
* Se o prompt mudar para `beeplanner=#`, **Parabéns! O ambiente está pronto.**
* Digite `\q` para sair.

---

### 7. Ferramenta Visual (Recomendado)

Como você está no Linux Mint, recomendo muito instalar o **DBeaver Community**. É muito melhor que o pgAdmin para quem trabalha com engenharia de dados.

No terminal:

```bash
flatpak install flathub io.dbeaver.DBeaverCommunity

```

*(Ou baixe o `.deb` no site oficial se preferir não usar Flatpak).*

---

## Próximos Passos

1. [03 - Setup do banco](03_setup_banco.md): criar as tabelas (`dim_metas`, `fact_execucoes`, etc.).
2. [04 - Executar o projeto](04_executar_projeto.md)

Volte para o [índice da documentação](README.md) a qualquer momento.
