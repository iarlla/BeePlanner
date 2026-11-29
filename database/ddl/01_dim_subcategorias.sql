-- Dimensão das subcategorias (áreas da vida).
-- Os dados mestre são carregados por seed (F08/T03), não por este DDL.
CREATE TABLE IF NOT EXISTS dim_subcategorias (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    area_vida VARCHAR(50) NOT NULL -- Pessoal, Profissional, Relacionamentos, Qualidade de vida
);
