-- Seed da Roda da Vida: configurações, quadrantes, eixos, frequências e metas.
-- Origem: DML de database/ddl/QUADRANTE.SQL e database/ddl/schema_dinamico.sql
-- (sem exemplos de CRUD/DELETE e sem o bloco DCL).
-- Depende das tabelas configuracao_roda, dim_quadrantes, dim_eixos e da coluna
-- dim_metas.eixo_id (DDL 08/09).
-- Idempotente e independente da ordem de execução: nenhum ID fixo; chaves
-- resolvidas por nome via subselect; inserções guardadas por WHERE NOT EXISTS;
-- metas já existentes são religadas por UPDATE (nunca DELETE).
BEGIN;

-- ==========================================================
-- 1. CONFIGURAÇÕES DA RODA
-- ==========================================================
INSERT INTO configuracao_roda (nome_config, qnt_eixos_min, qnt_eixos_max)
SELECT v.nome_config, v.qnt_eixos_min, v.qnt_eixos_max
FROM (VALUES
    ('Teia de Aranha (12 Eixos)', 3, 12),
    ('Triângulo (3 Eixos)', 3, 12),
    ('Quadrilátero (4 Eixos)', 3, 12),
    ('Hexágono (6 Eixos)', 3, 12)
) AS v (nome_config, qnt_eixos_min, qnt_eixos_max)
WHERE NOT EXISTS (
    SELECT 1 FROM configuracao_roda c WHERE c.nome_config = v.nome_config
);

-- ==========================================================
-- 2. QUADRANTES (roda_da_vida-quadrante.csv)
-- ==========================================================
INSERT INTO dim_quadrantes (nome, cor, descricao)
SELECT v.nome, v.cor, v.descricao
FROM (VALUES
    ('Qualidade de Vida', '#8FB6FF', 'Esta macroárea analisa a sua satisfação em desfrutar a vida, expandir a mente e conectar-se internamente.'),
    ('Saúde', '#90EE90', 'Esta macroárea foca em manter o seu corpo, mente e emoções funcionando corretamente.'),
    ('Conexões Sociais', '#FFB6C1', 'Esta macroárea mede a qualidade da sua convivência e afeto com as pessoas ao redor.'),
    ('Profissional', '#FFD700', 'Esta macroárea avalia o seu crescimento no trabalho, sua segurança financeira e legado.')
) AS v (nome, cor, descricao)
WHERE NOT EXISTS (
    SELECT 1 FROM dim_quadrantes q WHERE q.nome = v.nome
);

-- ==========================================================
-- 3. EIXOS DA TEIA DE ARANHA (roda_da_vida-area.csv)
-- ==========================================================
INSERT INTO dim_eixos (id_config, quadrante_id, nome_eixo, icone, peso, cor, ordem_apresentacao)
SELECT
    (SELECT MIN(c.id_config) FROM configuracao_roda c WHERE c.nome_config = 'Teia de Aranha (12 Eixos)'),
    (SELECT MIN(q.id) FROM dim_quadrantes q WHERE q.nome = v.quadrante),
    v.nome_eixo, v.icone, v.peso, v.cor, v.ordem_apresentacao
FROM (VALUES
    ('Qualidade de Vida', 'Educação', 'fa-solid fa-graduation-cap', 8.3, '#8FB6FF', 1),
    ('Qualidade de Vida', 'Espiritualidade', 'fa-solid fa-praying-hands', 8.3, '#8FB6FF', 2),
    ('Qualidade de Vida', 'Lazer e Diversão', 'fa-solid fa-gamepad', 8.4, '#8FB6FF', 3),
    ('Saúde', 'Atividades Físicas', 'fa-solid fa-dumbbell', 8.3, '#8FB6FF', 4),
    ('Saúde', 'Equilíbrio emocional', 'fa-solid fa-brain', 8.3, '#8FB6FF', 5),
    ('Saúde', 'Alimentação', 'fa-solid fa-apple-alt', 8.4, '#8FB6FF', 6),
    ('Conexões Sociais', 'Vida Amorosa', 'fa-solid fa-heart', 8.3, '#FFB6C1', 7),
    ('Conexões Sociais', 'Família', 'fa-solid fa-users', 8.3, '#FFB6C1', 8),
    ('Saúde', 'Vida social', 'fa-solid fa-user-friends', 8.4, '#FFB6C1', 9),
    ('Conexões Sociais', 'Carreira', 'fa-solid fa-briefcase', 8.3, '#FFD700', 10),
    ('Conexões Sociais', 'Contribuição social', 'fa-solid fa-hands-helping', 8.3, '#FFD700', 11),
    ('Conexões Sociais', 'Finanças Pessoais', 'fa-solid fa-wallet', 8.4, '#90EE90', 12)
) AS v (quadrante, nome_eixo, icone, peso, cor, ordem_apresentacao)
WHERE NOT EXISTS (
    SELECT 1
    FROM dim_eixos e
    JOIN configuracao_roda c ON c.id_config = e.id_config
    WHERE c.nome_config = 'Teia de Aranha (12 Eixos)'
      AND (e.nome_eixo = v.nome_eixo OR e.ordem_apresentacao = v.ordem_apresentacao)
);

-- ==========================================================
-- 4. EIXOS DO QUADRILÁTERO E DO HEXÁGONO (schema_dinamico.sql)
-- ==========================================================
INSERT INTO dim_eixos (id_config, nome_eixo, ordem_apresentacao)
SELECT
    (SELECT MIN(c.id_config) FROM configuracao_roda c WHERE c.nome_config = v.nome_config),
    v.nome_eixo, v.ordem_apresentacao
FROM (VALUES
    ('Quadrilátero (4 Eixos)', 'Pessoal', 1),
    ('Quadrilátero (4 Eixos)', 'Profissional', 2),
    ('Quadrilátero (4 Eixos)', 'Relacionamentos', 3),
    ('Quadrilátero (4 Eixos)', 'Qualidade de Vida', 4),
    ('Hexágono (6 Eixos)', 'Tempo', 1),
    ('Hexágono (6 Eixos)', 'Conexão', 2),
    ('Hexágono (6 Eixos)', 'Disposição', 3),
    ('Hexágono (6 Eixos)', 'Investimento', 4),
    ('Hexágono (6 Eixos)', 'Finanças', 5),
    ('Hexágono (6 Eixos)', 'Trabalho', 6)
) AS v (nome_config, nome_eixo, ordem_apresentacao)
WHERE NOT EXISTS (
    SELECT 1
    FROM dim_eixos e
    JOIN configuracao_roda c ON c.id_config = e.id_config
    WHERE c.nome_config = v.nome_config
      AND (e.nome_eixo = v.nome_eixo OR e.ordem_apresentacao = v.ordem_apresentacao)
);

-- ==========================================================
-- 5. FREQUÊNCIAS (roda_da_vida-metas.csv)
-- Dias da semana: Domingo=0, Segunda=1, ..., Sábado=6
-- ==========================================================
INSERT INTO dim_frequencias (nome, tipo, filtro_dias_semana, filtro_dia_mes, regra_especial)
SELECT v.nome, v.tipo, v.filtro_dias_semana, v.filtro_dia_mes, v.regra_especial
FROM (VALUES
    ('Diária - Todo dia', 'DIARIO', '0,1,2,3,4,5,6', NULL::INT, NULL::TEXT),
    ('Semanal - Terça e Quinta', 'SEMANAL', '2,4', NULL, NULL),
    ('Semanal - Quarta', 'SEMANAL', '3', NULL, NULL),
    ('Semanal - Domingo', 'SEMANAL', '0', NULL, NULL),
    ('Semanal - Domingo e Quarta', 'SEMANAL', '0,3', NULL, NULL),
    ('Semanal - Segunda a Sexta', 'SEMANAL', '1,2,3,4,5', NULL, NULL),
    ('Mensal - 1º Dia do Mês', 'MENSAL', NULL, 1, NULL),
    ('Semanal - Sábado', 'SEMANAL', '6', NULL, NULL),
    ('Mensal - 10º Dia Útil', 'MENSAL', NULL, 10, NULL),
    ('Semanal - Sexta', 'SEMANAL', '5', NULL, NULL),
    ('Mensal - 1º Sábado do Mês', 'MENSAL', '6', NULL, 'EXTRACT(DAY FROM data_id) <= 7')
) AS v (nome, tipo, filtro_dias_semana, filtro_dia_mes, regra_especial)
WHERE NOT EXISTS (
    SELECT 1 FROM dim_frequencias f WHERE f.nome = v.nome
);

-- ==========================================================
-- 6. METAS (roda_da_vida-metas.csv), ligadas por eixo_id
-- ==========================================================
CREATE TEMP TABLE tmp_seed_metas_roda (
    nome_eixo VARCHAR(100) NOT NULL,
    frequencia VARCHAR(100) NOT NULL,
    titulo VARCHAR(255) NOT NULL,
    total_dias_100 INT NOT NULL,
    alvo_75_percent INT NOT NULL
) ON COMMIT DROP;

INSERT INTO tmp_seed_metas_roda (nome_eixo, frequencia, titulo, total_dias_100, alvo_75_percent) VALUES
('Educação', 'Diária - Todo dia', 'Estudar vocabulário técnico de inglês', 365, 274),
('Educação', 'Semanal - Terça e Quinta', 'Praticar simulados para AZ-900 e ITIL 4', 104, 78),
('Educação', 'Semanal - Quarta', 'Ler artigos sobre engenharia de dados', 52, 39),
('Espiritualidade', 'Diária - Todo dia', 'Meditação ou reflexão matinal', 365, 274),
('Espiritualidade', 'Semanal - Domingo', 'Leitura de textos inspiracionais', 52, 39),
('Espiritualidade', 'Diária - Todo dia', 'Exercício de gratidão ao final do dia', 365, 274),
('Lazer e Diversão', 'Semanal - Domingo e Quarta', 'Ler novos capítulos de mangá', 104, 78),
('Lazer e Diversão', 'Diária - Todo dia', 'Ouvir playlists de samba e pagode', 365, 274),
('Lazer e Diversão', 'Semanal - Domingo e Quarta', 'Assistir aos jogos do Flamengo', 104, 78),
('Atividades Físicas', 'Semanal - Segunda a Sexta', 'Treino de musculação na academia', 260, 195),
('Atividades Físicas', 'Semanal - Terça e Quinta', 'Fazer cardio na escada', 104, 78),
('Atividades Físicas', 'Diária - Todo dia', 'Alongamento focado em quadril e lombar', 365, 274),
('Equilíbrio emocional', 'Diária - Todo dia', 'Pausas ativas durante o trabalho', 365, 274),
('Equilíbrio emocional', 'Diária - Todo dia', 'Desconectar de telas após as 22h', 365, 274),
('Equilíbrio emocional', 'Mensal - 1º Dia do Mês', 'Sessão de autocuidado ou terapia', 12, 9),
('Alimentação', 'Diária - Todo dia', 'Tomar café da manhã com café passado', 365, 274),
('Alimentação', 'Diária - Todo dia', 'Preparar lanches e barras de proteína', 365, 274),
('Alimentação', 'Diária - Todo dia', 'Beber 2 litros de água', 365, 274),
('Vida Amorosa', 'Semanal - Sábado', 'Sair para um date ou festival de música', 52, 39),
('Vida Amorosa', 'Mensal - 10º Dia Útil', 'Planejar as próximas viagens', 12, 9),
('Vida Amorosa', 'Diária - Todo dia', 'Tempo de qualidade sem celulares', 365, 274),
('Família', 'Semanal - Domingo', 'Almoço em família', 52, 39),
('Família', 'Semanal - Sexta', 'Ligar para parentes distantes', 52, 39),
('Família', 'Semanal - Sábado', 'Organizar e limpar o ambiente do lar', 52, 39),
('Vida social', 'Semanal - Sábado', 'Encontrar amigos para café ou treino conjunto', 52, 39),
('Vida social', 'Semanal - Terça e Quinta', 'Sessão de estudos ou projetos em grupo', 104, 78),
('Vida social', 'Mensal - 1º Sábado do Mês', 'Participar de eventos sociais ou confraternizações', 12, 9),
('Carreira', 'Semanal - Sexta', 'Atualizar repositórios de projetos no GitHub', 52, 39),
('Carreira', 'Semanal - Domingo', 'Revisar automações de dados e scripts', 52, 39),
('Carreira', 'Mensal - 1º Dia do Mês', 'Preparar materiais de treinamento de sistemas', 12, 9),
('Contribuição social', 'Semanal - Quarta', 'Revisar pautas e materiais do STEM for Women', 52, 39),
('Contribuição social', 'Mensal - 10º Dia Útil', 'Organizar cronograma de mentoria técnica', 12, 9),
('Contribuição social', 'Semanal - Terça e Quinta', 'Compartilhar conteúdo de tecnologia para iniciantes', 104, 78),
('Finanças Pessoais', 'Mensal - 10º Dia Útil', 'Revisar pagamentos de assinaturas e academia', 12, 9),
('Finanças Pessoais', 'Mensal - 1º Dia do Mês', 'Separar reserva para o programa habitacional', 12, 9),
('Finanças Pessoais', 'Semanal - Domingo', 'Registrar gastos e organizar fluxo de caixa', 52, 39);

-- Resolve eixo e frequência por nome (eixos da configuração 'Teia de Aranha').
CREATE TEMP TABLE tmp_seed_metas_roda_resolvidas ON COMMIT DROP AS
SELECT
    t.titulo,
    t.total_dias_100,
    t.alvo_75_percent,
    (SELECT MIN(e.id_eixo)
       FROM dim_eixos e
       JOIN configuracao_roda c ON c.id_config = e.id_config
      WHERE c.nome_config = 'Teia de Aranha (12 Eixos)'
        AND e.nome_eixo = t.nome_eixo) AS eixo_id,
    (SELECT MIN(f.id) FROM dim_frequencias f WHERE f.nome = t.frequencia) AS frequencia_id
FROM tmp_seed_metas_roda t;

-- Metas já existentes (mesmo título): religa ao eixo e à frequência corretos.
UPDATE dim_metas m
SET eixo_id = r.eixo_id,
    frequencia_id = r.frequencia_id,
    total_dias_100 = r.total_dias_100,
    alvo_75_percent = r.alvo_75_percent
FROM tmp_seed_metas_roda_resolvidas r
WHERE m.titulo = r.titulo
  AND (m.eixo_id IS DISTINCT FROM r.eixo_id
       OR m.frequencia_id IS DISTINCT FROM r.frequencia_id
       OR m.total_dias_100 IS DISTINCT FROM r.total_dias_100
       OR m.alvo_75_percent IS DISTINCT FROM r.alvo_75_percent);

-- Metas novas.
INSERT INTO dim_metas (eixo_id, frequencia_id, titulo, total_dias_100, alvo_75_percent)
SELECT r.eixo_id, r.frequencia_id, r.titulo, r.total_dias_100, r.alvo_75_percent
FROM tmp_seed_metas_roda_resolvidas r
WHERE NOT EXISTS (
    SELECT 1 FROM dim_metas m WHERE m.titulo = r.titulo
);

COMMIT;
