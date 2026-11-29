# Módulo app/models

21 nós (implementado 21)

- `app/models/__init__.py` (modulo, implementado) — Marca o pacote de models do app; não contém lógica.
- `app/models/banco.py` (modulo, implementado) — Concentra a conexão PostgreSQL usada pelos relatos, com psycopg2 importado só na hora de conectar.
- `app/models/banco.py#conectar` (funcao, implementado) — Abre a conexão com o PostgreSQL usando as credenciais DB_* da Config, para ser reaproveitada nas leituras e gravações. · `def conectar(config: Config)`
- `app/models/consulta.py` (modulo, implementado) — Lê do PostgreSQL os itens do período e a ata do dia, devolvendo dados simples que alimentam o modelo HTML dos relatos.
- `app/models/consulta.py#Item` (funcao, implementado) — Representa um item de tarefa ou evento do período (tipo, título, data, início, fim, status e origem) sem depender do banco. · `class Item`
- `app/models/consulta.py#buscar_ata` (funcao, implementado) — Retorna o texto da ata do dia guardada em diario_bordo, ou None se não houver; só faz leitura. · `def buscar_ata(conn, dia: date) -> str | None`
- `app/models/consulta.py#buscar_itens` (funcao, implementado) — Retorna os itens de fact_itens_agenda entre duas datas (inclusive), ordenados por data, início e título, para montar o relato do período. · `def buscar_itens(conn, inicio: date, fim: date) -> list[Item]`
- `app/models/datas.py` (modulo, implementado) — Reúne funções de data ISO 8601 compartilhadas pelo Python do BeePlanner, como semana, rótulo e dia do ano.
- `app/models/datas.py#dia_do_ano` (funcao, implementado) — Calcula o número do dia no ano civil (1 a 366), usado para registrar a ata. · `def dia_do_ano(d: date) -> int`
- `app/models/datas.py#dia_semana_iso` (funcao, implementado) — Devolve o dia da semana ISO, com segunda = 1 e domingo = 7, usado para calcular o início da semana. · `def dia_semana_iso(d: date) -> int`
- `app/models/datas.py#rotulo_semana` (funcao, implementado) — Gera o rótulo da semana ISO no formato AAAA-Www, usado para identificar relatos semanais. · `def rotulo_semana(d: date) -> str`
- `app/models/datas.py#semana_iso` (funcao, implementado) — Devolve o par (ano ISO, semana ISO) de uma data, base para o rótulo e a gravação da ata. · `def semana_iso(d: date) -> tuple[int, int]`
- `app/models/datas.py#semanas_no_ano` (funcao, implementado) — Informa quantas semanas ISO tem o ano (52 ou 53), tomando 28 de dezembro como referência. · `def semanas_no_ano(ano: int) -> int`
- `app/models/gravacao.py` (modulo, implementado) — Faz a escrita do sync no PostgreSQL: upsert de itens, check-ins de metas e marcadores incrementais por fonte, sem apagar registros.
- `app/models/gravacao.py#gravar_marcador` (funcao, implementado) — Grava ou atualiza o marcador de última sincronização da fonte, chamado só após um sync bem-sucedido. · `def gravar_marcador(conn, fonte: str, valor: datetime) -> None`
- `app/models/gravacao.py#ler_marcador` (funcao, implementado) — Lê o marcador da última sincronização da fonte, retornando None na primeira execução para disparar a carga inicial. · `def ler_marcador(conn, fonte: str) -> datetime | None`
- `app/models/gravacao.py#registrar_checkins` (funcao, implementado) — Gera check-ins para tarefas concluídas cujo título casa com uma meta cadastrada e devolve quantos foram inseridos, ignorando conflitos. · `def registrar_checkins(conn, itens: list[dict]) -> int`
- `app/models/gravacao.py#upsert_itens` (funcao, implementado) — Grava os itens em fact_itens_agenda pela chave (origem, id_externo), atualizando os existentes, e devolve a quantidade processada. · `def upsert_itens(conn, itens: list[dict]) -> int`
- `app/models/periodo.py` (modulo, implementado) — Calcula os períodos dos relatos (diário, semanal ISO, mensal e anual) e a data de referência padrão para o agendamento.
- `app/models/periodo.py#periodo` (funcao, implementado) — Devolve início, fim (inclusivos) e rótulo do período do tipo pedido que contém a data de referência; rejeita tipos inválidos. · `def periodo(tipo: str, referencia: date) -> tuple[date, date, str]`
- `app/models/periodo.py#referencia_padrao` (funcao, implementado) — Define a data de referência do envio: hoje para relatos diários e semanais, e ontem para mensais e anuais, já que fecham o período anterior. · `def referencia_padrao(tipo: str, hoje: date) -> date`
