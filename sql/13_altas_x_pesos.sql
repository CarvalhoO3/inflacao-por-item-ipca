-- Pergunta: quem explica mais a inflação, a lista dos 15 itens que mais
-- subiram de preço ou a lista dos 15 que mais pesaram (peso x alta)? (Brasil)
--
-- A lista de altas usa o mesmo filtro dos rankings (peso de 0,2% ou mais no
-- início da janela). A lista de peso não precisa de filtro: item minúsculo
-- não chega ao topo da contribuição.
WITH geral AS (
    SELECT janela_meses, acumulado_pct AS ipca_pct
    FROM acumulado WHERE regiao = 'Brasil' AND nivel = 'geral'
),
base AS (
    SELECT janela_meses, codigo, peso_inicio, acumulado_pct,
           peso_inicio * acumulado_pct / 100.0 AS contribuicao_pp
    FROM acumulado WHERE regiao = 'Brasil' AND nivel = 'subitem'
),
listas AS (
    SELECT 'maiores altas' AS lista, b.*,
           ROW_NUMBER() OVER (PARTITION BY janela_meses ORDER BY acumulado_pct DESC) AS posicao
    FROM base b WHERE peso_inicio >= 0.2
    UNION ALL
    SELECT 'maiores contribuições', b.*,
           ROW_NUMBER() OVER (PARTITION BY janela_meses ORDER BY contribuicao_pp DESC)
    FROM base b
)
SELECT
    l.janela_meses,
    l.lista,
    COUNT(*)                                            AS itens,
    ROUND(SUM(l.peso_inicio), 1)                        AS peso_somado_pct,
    ROUND(SUM(l.contribuicao_pp), 2)                    AS contribuicao_pp,
    ROUND(100.0 * SUM(l.contribuicao_pp) / g.ipca_pct, 1) AS parte_do_ipca_pct,
    ROUND(g.ipca_pct, 2)                                AS ipca_pct
FROM listas l
JOIN geral g ON g.janela_meses = l.janela_meses
WHERE l.posicao <= 15
GROUP BY l.janela_meses, l.lista, g.ipca_pct
ORDER BY l.janela_meses, l.lista;
