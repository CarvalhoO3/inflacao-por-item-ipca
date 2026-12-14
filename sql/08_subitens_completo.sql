-- Tabela completa para o painel: todos os subitens, nas duas regiões e nas
-- quatro janelas, com variação acumulada, peso no início e contribuição.
SELECT
    regiao, janela_meses, inicio, fim, codigo, nome AS subitem, grupo,
    ROUND(peso_inicio, 4)                              AS peso_inicio_pct,
    ROUND(acumulado_pct, 2)                            AS acumulado_pct,
    ROUND(peso_inicio * acumulado_pct / 100.0, 3)      AS contribuicao_pp
FROM acumulado
WHERE nivel = 'subitem'
ORDER BY regiao, janela_meses, acumulado_pct DESC;
