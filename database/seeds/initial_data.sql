-- Seed inicial: subcategorias, frequências e metas de exemplo.
-- Idempotente e independente da ordem de execução: nenhum ID fixo,
-- chaves resolvidas por nome via subselect e inserções guardadas por WHERE NOT EXISTS.
-- Colunas conforme database/ddl/01_dim_subcategorias.sql, 03_dim_frequencias.sql e 04_dim_metas.sql.
BEGIN;

-- ==========================================================
-- 1. SUBCATEGORIAS (RODA DA VIDA)
-- ==========================================================
INSERT INTO dim_subcategorias (nome, area_vida)
SELECT v.nome, v.area_vida
FROM (VALUES
    ('Saúde e Disposição', 'Pessoal'),
    ('Intelectual', 'Pessoal'),
    ('Equilíbrio Emocional', 'Pessoal'),
    ('Realização e Propósito', 'Profissional'),
    ('Recursos Financeiros', 'Profissional'),
    ('Contribuição Social', 'Profissional'),
    ('Vida Amorosa', 'Relacionamentos'),
    ('Família', 'Relacionamentos'),
    ('Vida Social', 'Relacionamentos'),
    ('Espiritualidade', 'Qualidade de vida'),
    ('Plenitude e Felicidade', 'Qualidade de vida'),
    ('Criatividade Hobbies e Diversão', 'Qualidade de vida')
) AS v (nome, area_vida)
WHERE NOT EXISTS (
    SELECT 1 FROM dim_subcategorias s WHERE s.nome = v.nome
);

-- ==========================================================
-- 2. FREQUÊNCIAS (REGRAS DE FILTRO)
-- Dias da semana: Domingo=0, Segunda=1, ..., Sábado=6
-- ==========================================================
INSERT INTO dim_frequencias (nome, tipo, filtro_dias_semana, filtro_dia_mes, regra_especial)
SELECT v.nome, v.tipo, v.filtro_dias_semana, v.filtro_dia_mes, v.regra_especial
FROM (VALUES
    ('Todo dia', 'DIARIO', '0,1,2,3,4,5,6', NULL::INT, NULL::TEXT),
    ('Terça e Quinta', 'SEMANAL', '2,4', NULL, NULL),
    ('Segunda e Sexta', 'SEMANAL', '1,5', NULL, NULL),
    ('Domingo e Quarta', 'SEMANAL', '0,3', NULL, NULL),
    ('Domingo, Terça e Quinta', 'SEMANAL', '0,2,4', NULL, NULL),
    ('Quarta', 'SEMANAL', '3', NULL, NULL),
    ('10º Dia Útil', 'MENSAL', NULL, 10, NULL),
    ('1º Dia do Mês', 'MENSAL', NULL, 1, NULL),
    ('1º Domingo do Mês', 'ESPECIFICO', '0', NULL, 'EXTRACT(DAY FROM data_id) <= 7')
) AS v (nome, tipo, filtro_dias_semana, filtro_dia_mes, regra_especial)
WHERE NOT EXISTS (
    SELECT 1 FROM dim_frequencias f WHERE f.nome = v.nome
);

-- ==========================================================
-- 3. METAS DE EXEMPLO (vínculos resolvidos por nome)
-- ==========================================================
INSERT INTO dim_metas (subcategoria_id, frequencia_id, titulo, nivel_de_realidade)
SELECT
    (SELECT MIN(s.id) FROM dim_subcategorias s WHERE s.nome = v.subcategoria),
    (SELECT MIN(f.id) FROM dim_frequencias f WHERE f.nome = v.frequencia),
    v.titulo,
    v.nivel_de_realidade
FROM (VALUES
    ('Saúde e Disposição', 'Todo dia', '30 min de Exercício físico', 'goal'),
    ('Espiritualidade', 'Todo dia', '1 capítulo da Bíblia', 'reality')
) AS v (subcategoria, frequencia, titulo, nivel_de_realidade)
WHERE NOT EXISTS (
    SELECT 1 FROM dim_metas m WHERE m.titulo = v.titulo
);

COMMIT;
