-- Dimensão das frequências das metas.
-- Colunas consolidadas de master_schema.sql, schema_dinamico.sql e QUADRANTE.SQL.
-- Os dados mestre são carregados por seed (F08/T03), não por este DDL.
CREATE TABLE IF NOT EXISTS dim_frequencias (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    tipo VARCHAR(50) NOT NULL, -- DIARIO, SEMANAL, MENSAL, ESPECIFICO
    filtro_dias_semana VARCHAR(20), -- '1,3,5'
    filtro_dia_mes INT,
    regra_especial TEXT
);

-- Migração: bancos antigos têm a coluna regra_sql_especial.
-- Renomeia só quando a antiga existe e a nova não; idempotente.
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = current_schema()
          AND table_name = 'dim_frequencias'
          AND column_name = 'regra_sql_especial'
    ) AND NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = current_schema()
          AND table_name = 'dim_frequencias'
          AND column_name = 'regra_especial'
    ) THEN
        ALTER TABLE dim_frequencias RENAME COLUMN regra_sql_especial TO regra_especial;
    END IF;
END $$;
