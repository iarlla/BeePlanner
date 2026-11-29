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
