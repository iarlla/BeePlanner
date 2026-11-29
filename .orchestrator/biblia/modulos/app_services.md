# Módulo app/services

13 nós (implementado 13)

- `app/services/__init__.py` (modulo, implementado) — Marca o pacote de serviços do app; não contém lógica.
- `app/services/envio.py` (modulo, implementado) — Envia os relatos por SMTP e grava a ata em diario_bordo; o caminho automático só envia e nunca altera o banco.
- `app/services/envio.py#enviar_com_ata` (funcao, implementado) — Grava a ata do dia e faz commit antes de enviar o e-mail, para que a ata fique salva mesmo se o SMTP falhar. · `def enviar_com_ata( conn, config: Config, para: list[str], assunto: str, html: str, dia: date ) -> tuple[bool, str]`
- `app/services/envio.py#enviar_email` (funcao, implementado) — Monta o e-mail com HTML e versão texto e o envia por SMTP SSL com a conta configurada; levanta exceção em caso de falha. · `def enviar_email( config: Config, para: list[str], assunto: str, html: str, smtp_factory=smtplib.SMTP_SSL ) -> None`
- `app/services/envio.py#enviar_relato` (funcao, implementado) — Envia o relato por e-mail sem tocar no banco, usado pelo caminho automático. · `def enviar_relato(config: Config, para: list[str], assunto: str, html: str) -> tuple[bool, str]`
- `app/services/envio.py#salvar_ata` (funcao, implementado) — Faz upsert da ata em diario_bordo pela data, registrando também o dia do ano e a semana ISO. · `def salvar_ata(conn, dia: date, html: str) -> None`
- `app/services/google_api.py` (modulo, implementado) — Faz a autenticação OAuth de app instalado e cria os clientes do Google Tasks e Calendar, com as bibliotecas do Google importadas só quando necessário.
- `app/services/google_api.py#obter_servicos` (funcao, implementado) — Carrega ou renova o token OAuth (abrindo o navegador só na primeira vez) e devolve os clientes de Tasks v1 e Calendar v3. · `def obter_servicos(config: Config) -> tuple[Any, Any]`
- `app/services/sync_google.py` (modulo, implementado) — Sincroniza Google Tasks e Calendar para o PostgreSQL; substitui o script Apps Script anterior e usa marcadores para sincronizações incrementais.
- `app/services/sync_google.py#mapear_evento` (funcao, implementado) — Converte uma ocorrência do Google Calendar em linha de fact_itens_agenda, tratando eventos com horário e eventos de dia inteiro. · `def mapear_evento(evento: dict, calendario_id: str, tz: ZoneInfo, agora: datetime) -> dict`
- `app/services/sync_google.py#mapear_tarefa` (funcao, implementado) — Converte uma tarefa do Google Tasks em linha de fact_itens_agenda, usando o prazo como data sem conversão de fuso e marcando concluídas. · `def mapear_tarefa(tarefa: dict, lista_id: str) -> dict`
- `app/services/sync_google.py#normalizar_titulo` (funcao, implementado) — Padroniza o título com trim e casefold para comparar com os títulos das metas. · `def normalizar_titulo(titulo: str) -> str`
- `app/services/sync_google.py#sincronizar` (funcao, implementado) — Sincroniza Tasks e Calendar numa única transação: carga inicial desde 1º de janeiro, depois incremental pelo marcador de cada fonte, gravando cancelados como 'cancelada' e nunca apagando. · `def sincronizar(conn, servicos: tuple[Any, Any], config: Config, agora: datetime | None = None) -> dict[str, int]`
