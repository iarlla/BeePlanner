-- Eixos (áreas) dinâmicos da Roda da Vida e vínculo das metas aos eixos.
-- Origem: database/ddl/schema_dinamico.sql e database/ddl/QUADRANTE.SQL.
-- Depende de 04_dim_metas.sql e 08_configuracao_roda.sql.
CREATE TABLE IF NOT EXISTS dim_eixos (
    id_eixo SERIAL PRIMARY KEY,
    id_config INT REFERENCES configuracao_roda(id_config) ON DELETE CASCADE,
    quadrante_id INT REFERENCES dim_quadrantes(id),
    nome_eixo VARCHAR(100) NOT NULL, -- Ex: 'Saúde', 'Finanças', 'Espiritualidade'
    icone VARCHAR(100),
    peso NUMERIC(3,1),
    cor VARCHAR(20),
    ordem_apresentacao INT NOT NULL CHECK (ordem_apresentacao >= 1 AND ordem_apresentacao <= 12),
    -- Dentro de uma mesma configuração não há ordens repetidas
    UNIQUE (id_config, ordem_apresentacao)
);

-- Metas passam a apontar também para o eixo dinâmico.
ALTER TABLE dim_metas ADD COLUMN IF NOT EXISTS eixo_id INT REFERENCES dim_eixos(id_eixo);
