-- Pergunta: para vigiar os próximos 12 meses, qual lista de 15 itens montada
-- de antemão explica mais da inflação que vem depois? (Brasil)
--
-- Para cada mês de escolha, só com o que já se sabia naquele mês:
--   maior peso           = os 15 subitens de maior peso no mês de escolha
--   maior alta anterior  = os 15 que mais subiram nos 12 meses até o mês de
--                          escolha, entre os de peso de 0,2% ou mais (mesmo
--                          filtro dos rankings)
-- e, só como referência, uma lista que não dá para montar antes:
--   maior contribuição   = os 15 de maior contribuição no próprio período
--                          seguinte, escolhidos pelo resultado. Por construção,
--                          nenhuma outra lista de 15 itens explica mais que ela.
--
-- Depois mede quanto cada lista explica da inflação dos 12 meses seguintes:
-- contribuição = peso no primeiro mês do período x alta acumulada no período.
-- Só entram subitens com os 24 meses preenchidos (12 antes, 12 depois).
-- O primeiro mês de escolha é dez/2020 (precisa de 12 meses antes) e o
-- último fica 12 meses antes do último mês publicado.
WITH serie AS (
    SELECT
        nivel, codigo, mes, peso,
        COUNT(var_mensal) OVER w                                   AS meses_com_dado,
        100.0 * (EXP(SUM(LN(1 + var_mensal / 100.0)) OVER w) - 1)  AS alta_12m_pct
    FROM ipca
    WHERE regiao = 'Brasil' AND nivel IN ('geral', 'subitem')
    WINDOW w AS (PARTITION BY codigo ORDER BY mes ROWS BETWEEN 11 PRECEDING AND CURRENT ROW)
),
escolha AS (            -- uma linha por categoria e mês de escolha
    SELECT
        nivel, codigo, mes AS mes_escolha,
        peso                                AS peso_escolha,
        alta_12m_pct                        AS alta_anterior_pct,
        meses_com_dado                      AS meses_antes,
        LEAD(mes, 1)             OVER p     AS inicio_seguinte,
        LEAD(mes, 12)            OVER p     AS fim_seguinte,
        LEAD(peso, 1)            OVER p     AS peso_inicio_seguinte,
        LEAD(alta_12m_pct, 12)   OVER p     AS alta_seguinte_pct,
        LEAD(meses_com_dado, 12) OVER p     AS meses_depois
    FROM serie
    WINDOW p AS (PARTITION BY codigo ORDER BY mes)
),
completas AS (
    SELECT *, peso_inicio_seguinte * alta_seguinte_pct / 100.0 AS contribuicao_pp
    FROM escolha
    WHERE meses_antes = 12 AND meses_depois = 12
),
geral AS (
    SELECT mes_escolha, inicio_seguinte, fim_seguinte, alta_seguinte_pct AS ipca_seguinte_pct
    FROM completas WHERE nivel = 'geral'
),
subitens AS (
    SELECT * FROM completas WHERE nivel = 'subitem'
),
listas AS (
    SELECT 'maior peso' AS lista, s.*,
           ROW_NUMBER() OVER (PARTITION BY mes_escolha ORDER BY peso_escolha DESC) AS posicao
    FROM subitens s
    UNION ALL
    SELECT 'maior alta anterior', s.*,
           ROW_NUMBER() OVER (PARTITION BY mes_escolha ORDER BY alta_anterior_pct DESC)
    FROM subitens s WHERE peso_escolha >= 0.2
    UNION ALL
    SELECT 'maior contribuição (escolhida depois)', s.*,
           ROW_NUMBER() OVER (PARTITION BY mes_escolha ORDER BY contribuicao_pp DESC)
    FROM subitens s
)
SELECT
    g.mes_escolha,
    g.inicio_seguinte,
    g.fim_seguinte,
    l.lista,
    COUNT(*)                                                       AS itens,
    ROUND(SUM(l.peso_escolha), 1)                                  AS peso_somado_pct,
    ROUND(SUM(l.contribuicao_pp), 2)                               AS contribuicao_pp,
    ROUND(100.0 * SUM(l.contribuicao_pp) / g.ipca_seguinte_pct, 1) AS parte_do_ipca_pct,
    -- alta média da lista (ponderada pelo peso) dividida pelo IPCA do período:
    -- 1 = a lista subiu igual ao índice
    ROUND(100.0 * SUM(l.contribuicao_pp) / SUM(l.peso_inicio_seguinte)
          / g.ipca_seguinte_pct, 2)                                AS alta_vezes_o_ipca,
    ROUND(g.ipca_seguinte_pct, 2)                                  AS ipca_seguinte_pct
FROM listas l
JOIN geral g ON g.mes_escolha = l.mes_escolha
WHERE l.posicao <= 15
GROUP BY g.mes_escolha, g.inicio_seguinte, g.fim_seguinte, l.lista, g.ipca_seguinte_pct
ORDER BY g.mes_escolha, l.lista;
