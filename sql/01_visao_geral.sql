-- Pergunta: quanto subiu o índice geral do IPCA em 12, 24 e 36 meses e
-- desde jan/2020, no Brasil e na Região Metropolitana de São Paulo?
-- Também traz quantos subitens subiram mais que o índice geral e que parte
-- do orçamento (peso no início da janela) eles representam.
WITH geral AS (
    SELECT regiao, janela_meses, inicio, fim, acumulado_pct AS geral_pct
    FROM acumulado
    WHERE nivel = 'geral'
),
subitens AS (
    SELECT a.regiao, a.janela_meses,
           COUNT(*)                                              AS subitens,
           SUM(a.acumulado_pct > g.geral_pct)                    AS subitens_acima_geral,
           SUM(CASE WHEN a.acumulado_pct > g.geral_pct THEN a.peso_inicio ELSE 0 END)
                                                                 AS peso_acima_geral,
           SUM(a.acumulado_pct < 0)                              AS subitens_em_queda,
           SUM(a.peso_inicio * a.acumulado_pct / 100.0)          AS soma_contribuicoes
    FROM acumulado a
    JOIN geral g ON g.regiao = a.regiao AND g.janela_meses = a.janela_meses
    WHERE a.nivel = 'subitem'
    GROUP BY a.regiao, a.janela_meses
)
SELECT
    g.regiao,
    g.janela_meses,
    g.inicio,
    g.fim,
    ROUND(g.geral_pct, 2)                 AS ipca_acumulado_pct,
    s.subitens,
    s.subitens_acima_geral,
    ROUND(s.peso_acima_geral, 1)          AS peso_acima_geral_pct,
    s.subitens_em_queda,
    ROUND(s.soma_contribuicoes, 2)        AS soma_contribuicoes_pp
FROM geral g
JOIN subitens s ON s.regiao = g.regiao AND s.janela_meses = g.janela_meses
ORDER BY g.regiao, g.janela_meses;
