-- Monta a tabela "acumulado", base de quase todas as consultas.
-- Uma linha por região, categoria (índice geral, grupo, subgrupo, item ou
-- subitem) e janela de tempo. As janelas terminam no último mês publicado
-- e têm 12, 24 e 36 meses, mais o período inteiro desde jan/2020.
--
-- Variação acumulada: produto de (1 + variação mensal / 100) menos 1.
-- Variações mensais não podem ser somadas. Como o SQLite não tem PRODUCT(),
-- uso EXP(SUM(LN(...))), que dá o mesmo resultado.
--
-- Peso no início: peso do subitem no primeiro mês da janela (% do orçamento
-- das famílias na cesta do IPCA). Multiplicado pela variação acumulada, dá
-- a contribuição em pontos percentuais (p.p.) para a inflação da janela.
-- A soma das contribuições dos subitens bate com o índice geral (o script
-- confere).
--
-- Só entra quem tem variação em todos os meses da janela. Na RM de São Paulo
-- 134 subitens não fazem parte da cesta local e ficam de fora.
CREATE TABLE acumulado AS
WITH fim AS MATERIALIZED (
    SELECT MAX(mes) AS fim FROM ipca
),
janelas AS MATERIALIZED (
    SELECT 12 AS meses UNION ALL SELECT 24 UNION ALL SELECT 36
    UNION ALL SELECT COUNT(DISTINCT mes) FROM ipca           -- desde jan/2020
),
limites AS MATERIALIZED (   -- calculado uma vez só, não a cada linha
    SELECT j.meses,
           strftime('%Y-%m', date(f.fim || '-01', '-' || (j.meses - 1) || ' months')) AS inicio,
           f.fim
    FROM janelas j CROSS JOIN fim f
)
SELECT
    i.regiao,
    i.codigo,
    i.nome,
    i.nivel,
    i.grupo,
    l.meses                                              AS janela_meses,
    l.inicio,
    l.fim,
    COUNT(i.var_mensal)                                  AS meses_com_dado,
    100.0 * (EXP(SUM(LN(1 + i.var_mensal / 100.0))) - 1) AS acumulado_pct,
    MAX(CASE WHEN i.mes = l.inicio THEN i.peso END)      AS peso_inicio
FROM ipca i
JOIN limites l ON i.mes BETWEEN l.inicio AND l.fim
GROUP BY i.regiao, i.codigo, i.nome, i.nivel, i.grupo, l.meses, l.inicio, l.fim
HAVING COUNT(i.var_mensal) = l.meses;
