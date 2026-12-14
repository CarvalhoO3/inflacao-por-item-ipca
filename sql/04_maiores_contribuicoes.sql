-- Pergunta: quais itens mais pesaram na inflação? (Brasil)
-- Contribuição (p.p.) = peso no início da janela x variação acumulada / 100.
-- Um item com alta moderada mas peso grande (ex.: energia, gasolina) pode
-- pesar mais que um item que dobrou de preço mas quase não entra no orçamento.
-- parte_do_ipca_pct = contribuição / IPCA acumulado da janela.
WITH geral AS (
    SELECT janela_meses, acumulado_pct AS geral_pct
    FROM acumulado WHERE regiao = 'Brasil' AND nivel = 'geral'
),
contrib AS (
    SELECT a.janela_meses, a.inicio, a.fim, a.codigo, a.nome, a.grupo,
           a.peso_inicio, a.acumulado_pct,
           a.peso_inicio * a.acumulado_pct / 100.0 AS contribuicao_pp,
           g.geral_pct
    FROM acumulado a
    JOIN geral g ON g.janela_meses = a.janela_meses
    WHERE a.regiao = 'Brasil' AND a.nivel = 'subitem'
),
ranking AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY janela_meses ORDER BY contribuicao_pp DESC) AS posicao,
           SUM(contribuicao_pp) OVER (PARTITION BY janela_meses ORDER BY contribuicao_pp DESC
                                      ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS contribuicao_acumulada_pp
    FROM contrib
)
SELECT
    janela_meses, inicio, fim, posicao, codigo, nome AS subitem, grupo,
    ROUND(peso_inicio, 2)                                   AS peso_inicio_pct,
    ROUND(acumulado_pct, 1)                                 AS acumulado_pct,
    ROUND(contribuicao_pp, 2)                               AS contribuicao_pp,
    ROUND(100.0 * contribuicao_pp / geral_pct, 1)           AS parte_do_ipca_pct,
    ROUND(100.0 * contribuicao_acumulada_pp / geral_pct, 1) AS parte_acumulada_pct,
    ROUND(geral_pct, 2)                                     AS ipca_geral_pct
FROM ranking
WHERE posicao <= 15
ORDER BY janela_meses, posicao;
