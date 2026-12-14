-- Pergunta: como cada grupo andou mês a mês desde jan/2020? (Brasil)
-- Número-índice com base dez/2019 = 100, acumulando as variações mensais
-- com uma soma de logaritmos em janela (equivale ao produto acumulado).
SELECT
    regiao, mes, codigo, nome AS categoria, var_mensal,
    ROUND(100.0 * EXP(SUM(LN(1 + var_mensal / 100.0))
          OVER (PARTITION BY regiao, codigo ORDER BY mes)), 2) AS indice_dez2019_100
FROM ipca
WHERE regiao = 'Brasil'
  AND (nivel IN ('geral', 'grupo') OR codigo IN ('11', '12'))
ORDER BY codigo, mes;
