-- Itens da agenda sincronizados do Google (Tasks e Calendar).
-- Uma linha por tarefa ou por ocorrência de evento (recorrentes com singleEvents=true).
-- Upsert por (origem, id_externo); nada é apagado.
CREATE TABLE IF NOT EXISTS fact_itens_agenda (
    id SERIAL PRIMARY KEY,
    origem TEXT NOT NULL CHECK (origem IN ('google_tasks', 'google_calendar')),
    id_externo TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('tarefa', 'evento')),
    titulo TEXT NOT NULL,
    data DATE NOT NULL,               -- data local do item
    inicio TIMESTAMPTZ NULL,          -- só eventos com horário
    fim TIMESTAMPTZ NULL,             -- só eventos com horário
    status TEXT NOT NULL CHECK (status IN ('pendente', 'concluida', 'cancelada')),
    concluida_em TIMESTAMPTZ NULL,
    meta_id INT NULL REFERENCES dim_metas(id) ON DELETE SET NULL,
    atualizado_em TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_itens_agenda_origem_id_externo UNIQUE (origem, id_externo)
);

CREATE INDEX IF NOT EXISTS idx_itens_agenda_data ON fact_itens_agenda (data);

-- Marcadores do sync incremental: uma linha por fonte (lista de tarefas ou agenda).
CREATE TABLE IF NOT EXISTS sync_google_estado (
    fonte TEXT PRIMARY KEY,
    marcador TIMESTAMPTZ NOT NULL,
    atualizado_em TIMESTAMPTZ NOT NULL DEFAULT now()
);
