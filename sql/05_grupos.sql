-- Pergunta: como os grupos do IPCA se comportaram, no Brasil e na RM de São Paulo?
-- Entram os 9 grupos e os dois subgrupos de alimentação (no domicílio e fora).
-- Contribuição (p.p.) = peso no início x variação acumulada / 100.
WITH geral AS (
    SELECT regiao, janela_meses, acumulado_pct AS geral_pct
    FROM acumulado WHERE nivel = 'geral'
)
SELECT
    a.regiao, a.janela_meses, a.inicio, a.fim,
    a.codigo, a.nome AS categoria, a.nivel,
    ROUND(a.peso_inicio, 2)                              AS peso_inicio_pct,
    ROUND(a.acumulado_pct, 1)                            AS acumulado_pct,
    ROUND(g.geral_pct, 1)                                AS ipca_geral_pct,
    ROUND(a.acumulado_pct - g.geral_pct, 1)              AS diferenca_pp,
    ROUND(a.peso_inicio * a.acumulado_pct / 100.0, 2)    AS contribuicao_pp
FROM acumulado a
JOIN geral g ON g.regiao = a.regiao AND g.janela_meses = a.janela_meses
WHERE a.nivel = 'grupo' OR a.codigo IN ('11', '12')
ORDER BY a.regiao, a.janela_meses, a.codigo;
