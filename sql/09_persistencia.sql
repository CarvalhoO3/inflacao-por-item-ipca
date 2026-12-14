-- Pergunta: quem subiu muito num ano continua subindo no ano seguinte?
-- Compara, para cada subitem do Brasil, a variação acumulada em dois
-- períodos de 12 meses seguidos: o ano anterior (os 12 meses antes dos
-- últimos 12) e o ano recente (os últimos 12 meses).
-- O analise.py usa esta tabela para medir a correlação de postos (Spearman)
-- entre os dois anos. Mesmo filtro de peso das outras consultas (0,2% ou mais
-- no início do ano anterior).
WITH fim AS MATERIALIZED (
    SELECT MAX(mes) AS fim FROM ipca
),
periodos AS MATERIALIZED (
    SELECT
        strftime('%Y-%m', date(fim || '-01', '-23 months')) AS ini_anterior,
        strftime('%Y-%m', date(fim || '-01', '-12 months')) AS fim_anterior,
        strftime('%Y-%m', date(fim || '-01', '-11 months')) AS ini_recente,
        fim                                                 AS fim_recente
    FROM fim
),
marcado AS (
    SELECT i.codigo, i.nome, i.grupo, i.mes, i.var_mensal, i.peso, p.ini_anterior,
           CASE WHEN i.mes <= p.fim_anterior THEN 'anterior' ELSE 'recente' END AS periodo
    FROM ipca i CROSS JOIN periodos p
    WHERE i.regiao = 'Brasil' AND i.nivel = 'subitem'
      AND i.mes BETWEEN p.ini_anterior AND p.fim_recente
),
por_periodo AS (
    SELECT codigo, nome, grupo, periodo,
           COUNT(var_mensal)                                    AS meses,
           100.0 * (EXP(SUM(LN(1 + var_mensal / 100.0))) - 1)   AS acumulado_pct,
           MAX(CASE WHEN mes = ini_anterior THEN peso END)      AS peso_inicio
    FROM marcado
    GROUP BY codigo, nome, grupo, periodo
)
SELECT
    a.codigo, a.nome AS subitem, a.grupo,
    ROUND(a.peso_inicio, 2)      AS peso_inicio_pct,
    ROUND(a.acumulado_pct, 2)    AS ano_anterior_pct,
    ROUND(r.acumulado_pct, 2)    AS ano_recente_pct
FROM por_periodo a
JOIN por_periodo r ON r.codigo = a.codigo AND r.periodo = 'recente'
WHERE a.periodo = 'anterior' AND a.meses = 12 AND r.meses = 12
  AND a.peso_inicio >= 0.2
ORDER BY a.acumulado_pct DESC;
