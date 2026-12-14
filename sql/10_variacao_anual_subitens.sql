-- Variação de cada subitem do Brasil em cada ano-calendário completo
-- (jan a dez), com o peso de janeiro. Serve para repetir o teste de
-- persistência da consulta 09 em todos os pares de anos seguidos
-- (2020->2021, 2021->2022, ...), e não só num par.
SELECT
    codigo, nome AS subitem, grupo,
    substr(mes, 1, 4)                                              AS ano,
    COUNT(var_mensal)                                              AS meses,
    ROUND(MAX(CASE WHEN substr(mes, 6, 2) = '01' THEN peso END), 4) AS peso_janeiro_pct,
    ROUND(100.0 * (EXP(SUM(LN(1 + var_mensal / 100.0))) - 1), 2)   AS variacao_ano_pct
FROM ipca
WHERE regiao = 'Brasil' AND nivel = 'subitem'
GROUP BY codigo, nome, grupo, substr(mes, 1, 4)
HAVING COUNT(var_mensal) = 12
ORDER BY codigo, ano;
