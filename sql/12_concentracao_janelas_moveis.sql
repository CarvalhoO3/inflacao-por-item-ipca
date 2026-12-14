-- Pergunta: a inflação de três anos se concentra em poucos itens grandes só
-- agora, ou isso se repete em qualquer período de 36 meses desde jan/2020?
--
-- Para cada mês final possível (dez/2022 em diante), monta a janela móvel
-- de 36 meses que termina nele e calcula, para cada subitem do Brasil:
--   alta acumulada  = produto de (1 + variação mensal) na janela, menos 1,
--                     com EXP(SUM(LN(...))) OVER (... ROWS BETWEEN 35 PRECEDING ...)
--   peso no início  = FIRST_VALUE(peso) na mesma janela
--   contribuição    = peso no início x alta acumulada (pontos do IPCA)
-- Depois ordena os subitens dentro de cada janela (ROW_NUMBER) e soma os 4
-- maiores. A parte dos 4 é comparada com o IPCA da mesma janela, calculado
-- do mesmo jeito a partir do índice geral.
WITH series AS (
    SELECT
        nivel, codigo, nome, mes,
        FIRST_VALUE(mes)  OVER w                                   AS inicio,
        COUNT(var_mensal) OVER w                                   AS meses_com_dado,
        FIRST_VALUE(peso) OVER w                                   AS peso_inicio,
        100.0 * (EXP(SUM(LN(1 + var_mensal / 100.0)) OVER w) - 1)  AS acumulado_pct
    FROM ipca
    WHERE regiao = 'Brasil' AND nivel IN ('geral', 'subitem')
    WINDOW w AS (PARTITION BY codigo ORDER BY mes ROWS BETWEEN 35 PRECEDING AND CURRENT ROW)
),
completas AS (            -- só janelas com os 36 meses preenchidos
    SELECT * FROM series WHERE meses_com_dado = 36
),
geral AS (
    SELECT mes AS fim, inicio, acumulado_pct AS ipca_pct
    FROM completas WHERE nivel = 'geral'
),
ranking AS (
    SELECT
        mes AS fim, nome,
        peso_inicio * acumulado_pct / 100.0 AS contribuicao_pp,
        ROW_NUMBER() OVER (PARTITION BY mes ORDER BY peso_inicio * acumulado_pct DESC) AS posicao
    FROM completas
    WHERE nivel = 'subitem'
)
SELECT
    g.inicio,
    g.fim,
    ROUND(g.ipca_pct, 2)                                                  AS ipca_36m_pct,
    ROUND(SUM(r.contribuicao_pp), 2)                                      AS top4_pp,
    ROUND(100.0 * SUM(r.contribuicao_pp) / g.ipca_pct, 1)                 AS top4_parte_do_ipca_pct,
    -- nomes na ordem da posição, montados um a um: GROUP_CONCAT com ORDER BY
    -- só existe a partir do SQLite 3.44, e sem ele a ordem não é garantida
    MAX(CASE WHEN r.posicao = 1 THEN r.nome END) || '; ' ||
    MAX(CASE WHEN r.posicao = 2 THEN r.nome END) || '; ' ||
    MAX(CASE WHEN r.posicao = 3 THEN r.nome END) || '; ' ||
    MAX(CASE WHEN r.posicao = 4 THEN r.nome END)                          AS top4_itens
FROM geral g
JOIN ranking r ON r.fim = g.fim AND r.posicao <= 4
GROUP BY g.inicio, g.fim, g.ipca_pct
ORDER BY g.fim;
