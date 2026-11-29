-- Dimensão calendário (2026 a 2030).
CREATE TABLE IF NOT EXISTS dim_calendario (
    data_id DATE PRIMARY KEY,
    ano INT NOT NULL,
    mes INT NOT NULL,
    dia INT NOT NULL,
    dia_semana INT NOT NULL, -- ISO: 1=Seg, ..., 7=Dom (ISODOW)
    is_fim_semana BOOLEAN,
    is_bissexto BOOLEAN
);

-- Povoamento (Postgres) para 2026-2030.
BEGIN;

INSERT INTO dim_calendario (data_id, ano, mes, dia, dia_semana, is_fim_semana, is_bissexto)
SELECT
    datum AS data_id,
    EXTRACT(YEAR FROM datum) AS ano,
    EXTRACT(MONTH FROM datum) AS mes,
    EXTRACT(DAY FROM datum) AS dia,
    EXTRACT(ISODOW FROM datum) AS dia_semana,
    CASE WHEN EXTRACT(ISODOW FROM datum) IN (6, 7) THEN TRUE ELSE FALSE END,
    CASE WHEN (EXTRACT(YEAR FROM datum) % 4 = 0 AND EXTRACT(YEAR FROM datum) % 100 != 0) OR (EXTRACT(YEAR FROM datum) % 400 = 0) THEN TRUE ELSE FALSE END
FROM generate_series('2026-01-01'::date, '2030-12-31'::date, '1 day'::interval) datum
ON CONFLICT (data_id) DO NOTHING;

COMMIT;
