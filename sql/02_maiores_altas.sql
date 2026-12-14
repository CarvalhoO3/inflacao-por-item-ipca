-- Pergunta: quais itens do dia a dia mais subiram em 12, 24 e 36 meses,
-- comparados ao índice geral? (Brasil)
-- "Do dia a dia" = subitens com peso de 0,2% ou mais no orçamento no início
-- da janela, para não destacar itens que quase ninguém compra.
-- vezes_o_geral = quantas vezes a alta do subitem é maior que a do índice geral.
WITH geral AS (
    SELECT janela_meses, acumulado_pct AS geral_pct
    FROM acumulado WHERE regiao = 'Brasil' AND nivel = 'geral'
),
ranking AS (
    SELECT a.janela_meses, a.inicio, a.fim, a.codigo, a.nome, a.grupo,
           a.peso_inicio, a.acumulado_pct, g.geral_pct,
           ROW_NUMBER() OVER (PARTITION BY a.janela_meses ORDER BY a.acumulado_pct DESC) AS posicao
    FROM acumulado a
    JOIN geral g ON g.janela_meses = a.janela_meses
    WHERE a.regiao = 'Brasil' AND a.nivel = 'subitem' AND a.peso_inicio >= 0.2
)
SELECT
    janela_meses, inicio, fim, posicao, codigo, nome AS subitem, grupo,
    ROUND(peso_inicio, 2)                    AS peso_inicio_pct,
    ROUND(acumulado_pct, 1)                  AS acumulado_pct,
    ROUND(geral_pct, 1)                      AS ipca_geral_pct,
    ROUND(acumulado_pct - geral_pct, 1)      AS diferenca_pp,
    ROUND(acumulado_pct / geral_pct, 1)      AS vezes_o_geral
FROM ranking
WHERE posicao <= 15
ORDER BY janela_meses, posicao;
