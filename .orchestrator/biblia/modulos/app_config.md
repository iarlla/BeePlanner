# Módulo app/config

4 nós (implementado 4)

- `app/config/__init__.py` (modulo, implementado) — Marca o pacote de configuração do app; não contém lógica.
- `app/config/configuracao.py` (modulo, implementado) — Lê o .env dos relatos (banco, SMTP, destinatários, fuso, agendas Google e caminho do token OAuth) e monta a configuração usada pelos demais módulos.
- `app/config/configuracao.py#Config` (funcao, implementado) — Guarda as configurações imutáveis do app: credenciais do banco e do e-mail, destinatários, fuso do relato, agendas do Google e caminho do token. · `class Config`
- `app/config/configuracao.py#carregar_config` (funcao, implementado) — Monta a Config a partir de um mapa informado ou, se nenhum for dado, do .env da raiz somado às variáveis de ambiente, com valores padrão para banco e fuso. · `def carregar_config(env: Mapping[str, str] | None = None) -> Config`
