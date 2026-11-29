-- Dados do radar da Roda da Vida: progresso por eixo de cada configuração.
-- Origem: database/ddl/schema_dinamico.sql. Usa dim_metas.eixo_id (DDL 09).
-- As execuções são agregadas por meta antes do join para não multiplicar
-- o alvo das metas pelo número de check-ins.
CREATE OR REPLACE VIEW vw_radar_roda_da_vida AS
SELECT
    c.id_config,
    c.nome_config,
    e.id_eixo,
    e.ordem_apresentacao,
    e.nome_eixo,
    COUNT(m.id) AS total_metas_eixo,
    COALESCE(SUM(m.alvo_75_percent), 0) AS alvo_total_eixo,
    COALESCE(SUM(x.qtd), 0) AS execucoes_realizadas,
    CASE
        WHEN SUM(m.alvo_75_percent) > 0
            THEN ROUND((COALESCE(SUM(x.qtd), 0)::NUMERIC / SUM(m.alvo_75_percent)) * 100, 2)
        ELSE 0
    END AS percentual_preenchimento
FROM dim_eixos e
JOIN configuracao_roda c ON e.id_config = c.id_config
LEFT JOIN dim_metas m ON e.id_eixo = m.eixo_id
LEFT JOIN (
    SELECT meta_id, COUNT(*) AS qtd
    FROM fact_execucoes
    GROUP BY meta_id
) x ON x.meta_id = m.id
GROUP BY c.id_config, c.nome_config, e.id_eixo, e.ordem_apresentacao, e.nome_eixo
ORDER BY c.nome_config, e.ordem_apresentacao;
