-- Pergunta: na RM de São Paulo, quais itens do dia a dia subiram muito mais
-- (ou muito menos) que no Brasil em 36 meses?
-- Só subitens com peso de 0,2% ou mais nas duas cestas e com dado nos dois lugares.
WITH br AS (
    SELECT codigo, nome, grupo, peso_inicio, acumulado_pct
    FROM acumulado WHERE regiao = 'Brasil' AND nivel = 'subitem' AND janela_meses = 36
),
sp AS (
    SELECT codigo, peso_inicio, acumulado_pct
    FROM acumulado WHERE regiao = 'RM São Paulo' AND nivel = 'subitem' AND janela_meses = 36
)
SELECT
    br.codigo, br.nome AS subitem, br.grupo,
    ROUND(br.peso_inicio, 2)                       AS peso_brasil_pct,
    ROUND(sp.peso_inicio, 2)                       AS peso_sp_pct,
    ROUND(br.acumulado_pct, 1)                     AS brasil_36m_pct,
    ROUND(sp.acumulado_pct, 1)                     AS sp_36m_pct,
    ROUND(sp.acumulado_pct - br.acumulado_pct, 1)  AS diferenca_sp_menos_brasil_pp
FROM br JOIN sp ON sp.codigo = br.codigo
WHERE br.peso_inicio >= 0.2 AND sp.peso_inicio >= 0.2
ORDER BY diferenca_sp_menos_brasil_pp DESC;
