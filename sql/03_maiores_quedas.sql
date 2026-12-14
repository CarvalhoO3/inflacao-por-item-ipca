-- Pergunta: quais itens do dia a dia ficaram mais baratos (ou subiram menos)?
-- Mesmo filtro de peso da consulta 02 (0,2% ou mais), Brasil.
WITH ranking AS (
    SELECT janela_meses, inicio, fim, codigo, nome, grupo, peso_inicio, acumulado_pct,
           ROW_NUMBER() OVER (PARTITION BY janela_meses ORDER BY acumulado_pct) AS posicao
    FROM acumulado
    WHERE regiao = 'Brasil' AND nivel = 'subitem' AND peso_inicio >= 0.2
)
SELECT
    janela_meses, inicio, fim, posicao, codigo, nome AS subitem, grupo,
    ROUND(peso_inicio, 2)     AS peso_inicio_pct,
    ROUND(acumulado_pct, 1)   AS acumulado_pct
FROM ranking
WHERE posicao <= 10
ORDER BY janela_meses, posicao;
