-- Configurações (templates) da Roda da Vida e quadrantes (macroáreas).
-- Origem: database/ddl/schema_dinamico.sql e database/ddl/QUADRANTE.SQL.
-- Os dados mestre são carregados por seed (database/seeds/02_roda_da_vida.sql).
CREATE TABLE IF NOT EXISTS configuracao_roda (
    id_config SERIAL PRIMARY KEY,
    nome_config VARCHAR(100) NOT NULL, -- Ex: 'Quadrilátero', 'Hexágono', 'Teia de Aranha'
    qnt_eixos_min INT DEFAULT 3 CHECK (qnt_eixos_min >= 3),
    qnt_eixos_max INT DEFAULT 12 CHECK (qnt_eixos_max <= 12)
);

-- Quadrantes: agrupam os eixos em macroáreas (Qualidade de Vida, Saúde, ...).
CREATE TABLE IF NOT EXISTS dim_quadrantes (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    cor VARCHAR(20),
    descricao TEXT
);
