# Módulo app/services

17 nós (implementado 17)

- `app/services/__init__.py` (modulo, implementado) — Marca o pacote de serviços do app; não contém lógica.
- `app/services/calculo_logistico_service.py` (modulo, implementado) — Cálculo dos dias-alvo das metas migrado de scripts/python/calc_metas_2026.py, como função pura sobre DataFrames.
- `app/services/calculo_logistico_service.py#calcular_dias_alvo` (funcao, implementado) — Devolve cópia de df_metas com total_dias_100 e alvo_75_percent, mesmo resultado de calculate_targets (caracterizado antes); não grava arquivo. · `def calcular_dias_alvo(df_metas: pd.DataFrame, df_cal: pd.DataFrame, ano: int = 2026) -> pd.DataFrame`
- `app/services/email_service.py` (modulo, implementado) — Substitui app/services/envio.py (rename): envio SMTP dos relatos e gravação da ata em diario_bordo; o caminho automático nunca grava ata.
- `app/services/email_service.py#enviar_com_ata` (funcao, implementado) — Grava a ata e faz commit antes do SMTP. · `def enviar_com_ata( conn, config: Config, para: list[str], assunto: str, html: str, dia: date ) -> tuple[bool, str]`
- `app/services/email_service.py#enviar_email` (funcao, implementado) — Mesmo comportamento de envio.enviar_email: HTML + texto por SMTP SSL; levanta exceção em falha. · `def enviar_email( config: Config, para: list[str], assunto: str, html: str, smtp_factory=smtplib.SMTP_SSL ) -> None`
- `app/services/email_service.py#enviar_relato` (funcao, implementado) — Envia o relato sem tocar no banco (caminho automático). · `def enviar_relato(config: Config, para: list[str], assunto: str, html: str) -> tuple[bool, str]`
- `app/services/email_service.py#salvar_ata` (funcao, implementado) — Upsert da ata em diario_bordo por data, com dia do ano e semana ISO. · `def salvar_ata(conn, dia: date, html: str) -> None`
- `app/services/google_tasks_service.py` (modulo, implementado) — Une app/services/sync_google.py e google_api.py (rename): OAuth de app instalado e sync incremental de Google Tasks e Calendar para o PostgreSQL.
- `app/services/google_tasks_service.py#mapear_evento` (funcao, implementado) — Converte uma ocorrência do Calendar em linha de fact_itens_agenda (horário ou dia inteiro). · `def mapear_evento(evento: dict, calendario_id: str, tz: ZoneInfo, agora: datetime) -> dict`
- `app/services/google_tasks_service.py#mapear_tarefa` (funcao, implementado) — Converte um Task (google_tasks.schema.json) em linha de fact_itens_agenda; prazo vira data sem fuso. · `def mapear_tarefa(tarefa: dict, lista_id: str) -> dict`
- `app/services/google_tasks_service.py#normalizar_titulo` (funcao, implementado) — Trim + casefold para casar títulos com metas. · `def normalizar_titulo(titulo: str) -> str`
- `app/services/google_tasks_service.py#obter_servicos` (funcao, implementado) — Carrega/renova o token OAuth e devolve os clientes Tasks v1 e Calendar v3 (libs Google importadas sob demanda). · `def obter_servicos(config: Config) -> tuple[Any, Any]`
- `app/services/google_tasks_service.py#sincronizar` (funcao, implementado) — Sync em uma transação: carga desde 1/jan e depois incremental por marcador; nunca apaga. · `def sincronizar(conn, servicos: tuple[Any, Any], config: Config, agora: datetime | None = None) -> dict[str, int]`
- `app/services/notion_import_service.py` (modulo, implementado) — Importação de metas a partir do CSV (lógica migrada de scripts/daily_ops/seed_from_csv.py).
- `app/services/notion_import_service.py#importar_metas` (funcao, implementado) — Resolve/cria a subcategoria de cada área e insere as metas numa transação (commit no fim, rollback e relança em erro); devolve nº de metas. · `def importar_metas(conn, linhas: list[dict]) -> int`
- `app/services/notion_import_service.py#ler_csv_metas` (funcao, implementado) — Lê o CSV de metas (UTF-8) em lista de dicts conforme notion_import.schema.json. · `def ler_csv_metas(caminho_csv: str | Path) -> list[dict]`
