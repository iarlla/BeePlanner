-- Dimensão das metas.
-- Os dados mestre são carregados por seed (F08/T03), não por este DDL.
CREATE TABLE IF NOT EXISTS dim_metas (
    id SERIAL PRIMARY KEY,
    subcategoria_id INT REFERENCES dim_subcategorias(id),
    frequencia_id INT REFERENCES dim_frequencias(id),
    titulo VARCHAR(255) NOT NULL,
    nivel_de_realidade VARCHAR(50), -- delusion, dream, goal, reality
    total_dias_100 INT,      -- Calculado via Python
    alvo_75_percent INT,     -- Calculado via Python
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
