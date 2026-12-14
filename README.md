# O café subiu 56,1% em três anos. O plano de saúde, 21,9%, e pesou mais no bolso

Português | [English](README.en.md)

De nov/2023 a out/2026, o IPCA subiu 14,7% no Brasil. Um quinto dessa alta, 20,2%, veio de só quatro itens: plano de saúde, gasolina, energia elétrica residencial e refeição fora de casa. Nenhum deles aparece entre os 15 que mais subiram de preço. Pesam porque ocupam uma fatia grande do orçamento.

O café moído mostra o contraste. Subiu 56,1% em 36 meses, mas ocupava 0,38% da cesta no começo do período. O plano de saúde subiu 21,9% e ocupava 3,9%: contribuiu com 0,86 ponto do IPCA, mais do que qualquer outro item.

A conta usa a variação e o peso de cada um dos 377 subitens do IPCA, de jan/2020 a out/2026, no Brasil e na Região Metropolitana de São Paulo. A tabela de todos os itens, com busca e escolha de janela, está no [painel](https://carvalhoo3.github.io/inflacao-por-item-ipca/painel.html).

![Itens que mais pesaram na inflação de 36 meses](graficos/contribuicoes_36m.png)

| Item | Peso no orçamento (nov/2023) | Alta em 36 meses | Pontos do IPCA |
|---|---|---|---|
| Plano de saúde | 3,9% | 21,9% | 0,86 |
| Gasolina | 5,1% | 14,9% | 0,76 |
| Energia elétrica residencial | 4,0% | 18,8% | 0,76 |
| Refeição | 3,6% | 16,8% | 0,60 |
| Os outros 373 subitens | | | 11,75 |

Os dez primeiros da lista somam 37,9% da inflação do período.

## Quem lidera o ranking de alta

Entre os subitens com peso de 0,2% ou mais no orçamento, o tomate foi o que mais subiu em 12 meses: 63,3%, 13,7 vezes o IPCA. Em 36 meses lideram transporte por aplicativo (60,9%), cigarro (60,2%) e café moído (56,1%), de 3,8 a 4,1 vezes o índice. Desde jan/2020, o café moído acumula 162,4%.

Do outro lado, refrigerador (-9,5%), automóvel usado (-6,9%) e aparelho telefônico (-6,5%) ficaram mais baratos em 36 meses.

## A comida de casa subiu mais que o índice, e mais ainda em São Paulo

A alimentação no domicílio subiu 18,5% no Brasil em 36 meses, contra 14,7% do índice geral. Na Região Metropolitana de São Paulo foram 22,1%. Desde jan/2020, a alta no Brasil chega a 67,2%, para um IPCA de 44,9%.

Pelos grupos, em 36 meses: saúde e cuidados pessoais subiu 18,0%, habitação 15,2% e transportes 9,7%. Educação foi a 20,3%, e comunicação ficou em 6,9%.

Entre os itens com peso de 0,2% ou mais nas duas cestas, o seguro voluntário de veículo foi o que mais se descolou em São Paulo: 18,7% na região, contra -1,4% no Brasil. O café moído foi para o lado contrário, 49,5% em São Paulo e 56,1% no país.

## A alta de um ano diz pouco sobre a do ano seguinte

O café moído subiu 48,1% de nov/2024 a out/2025 e caiu 18,4% nos 12 meses seguintes. Para ver se isso é regra, o `analise.py` mede a correlação de postos de Spearman entre a alta de cada item num período de 12 meses e no seguinte. Ela vai de -1 a 1: perto de 1, quem subiu mais num ano também sobe mais no outro; perto de 0, um ano não diz nada do seguinte.

No par mais recente (nov/2024 a out/2025 contra nov/2025 a out/2026), a correlação foi 0,25, com 111 itens. Sorteando os itens com reposição 10.000 vezes (bootstrap), o intervalo de 95% vai de 0,03 a 0,46. Embaralhando a alta do ano seguinte entre os itens outras 10.000 vezes, uma correlação desse tamanho aparece por acaso em 0,8% das vezes (p = 0,008). A relação provavelmente existe, e é fraca.

Nos 5 pares de anos-calendário de 2020 a 2025, a correlação ficou entre 0,05 e 0,22, e só 1 dos 5 pares teve p abaixo de 0,05. Os intervalos de cada par estão em `resultados/11_persistencia_pares_de_anos.csv`:

| Par de anos | Itens | Spearman | Intervalo de 95% | p |
|---|---|---|---|---|
| 2020 para 2021 | 104 | 0,05 | -0,16 a 0,26 | 0,590 |
| 2021 para 2022 | 103 | 0,17 | -0,05 a 0,39 | 0,089 |
| 2022 para 2023 | 105 | 0,11 | -0,11 a 0,32 | 0,262 |
| 2023 para 2024 | 112 | 0,05 | -0,18 a 0,29 | 0,606 |
| 2024 para 2025 | 109 | 0,22 | 0,01 a 0,42 | 0,023 |

Uma ilustração com cuidado: dos itens no quarto de maior alta de um ano, entre 33,3% e 78,6% ficaram na metade de cima no ano seguinte, quando o acaso daria 50%. São grupos de 26 a 28 itens, pequenos demais para conclusão.

## Como a reportagem foi apurada

Os dados são da tabela [7060 do SIDRA](https://sidra.ibge.gov.br/tabela/7060), do IBGE: "IPCA - Variação mensal, acumulada no ano, acumulada em 12 meses e peso mensal, para o índice geral, grupos, subgrupos, itens e subitens de produtos e serviços (a partir de janeiro/2020)". O `analise.py` baixa da API pública `https://apisidra.ibge.gov.br` a variação mensal (v63) e o peso mensal (v66) das 457 categorias da classificação 315 (índice geral, 9 grupos, 19 subgrupos, 51 itens e 377 subitens), para o Brasil (n1) e a RM de São Paulo (n7, código 3501). São 82 meses, de jan/2020 a out/2026, o último publicado quando o script rodou; ele sempre usa o último mês disponível.

Licença: o IBGE é uma fundação pública federal, e os dados abertos do Poder Executivo federal seguem o [Decreto 8.777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm) (Política de Dados Abertos). O art. 4º diz que esses dados "são de livre utilização pelos Poderes Públicos e pela sociedade", e o art. 2º, III, define dado aberto como o publicado sob licença que permite livre uso, "limitando-se a creditar a autoria ou a fonte". Crédito: IBGE, SIDRA, tabela 7060.

Antes das contas, o script confere se falta algum mês, se há linhas repetidas, se a soma dos pesos dos subitens dá 100% em cada mês e se há peso negativo. Depois grava tudo numa tabela `ipca` do SQLite e roda as consultas comentadas da pasta [`sql/`](sql/).

A contribuição de cada item é o peso no primeiro mês da janela vezes a alta acumulada. A consulta [`sql/04_maiores_contribuicoes.sql`](sql/04_maiores_contribuicoes.sql) calcula isso numa CTE e usa duas funções de janela: `ROW_NUMBER` para o ranking e uma soma acumulada para mostrar quanto do IPCA os primeiros itens explicam.

```sql
WITH geral AS (
    SELECT janela_meses, acumulado_pct AS geral_pct
    FROM acumulado WHERE regiao = 'Brasil' AND nivel = 'geral'
),
contrib AS (
    SELECT a.janela_meses, a.nome, a.peso_inicio, a.acumulado_pct,
           a.peso_inicio * a.acumulado_pct / 100.0 AS contribuicao_pp,
           g.geral_pct
    FROM acumulado a
    JOIN geral g ON g.janela_meses = a.janela_meses
    WHERE a.regiao = 'Brasil' AND a.nivel = 'subitem'
),
ranking AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY janela_meses ORDER BY contribuicao_pp DESC) AS posicao,
           SUM(contribuicao_pp) OVER (PARTITION BY janela_meses ORDER BY contribuicao_pp DESC
                                      ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS contribuicao_acumulada_pp
    FROM contrib
)
SELECT janela_meses, posicao, nome AS subitem,
       ROUND(contribuicao_pp, 2)                               AS contribuicao_pp,
       ROUND(100.0 * contribuicao_acumulada_pp / geral_pct, 1) AS parte_acumulada_pct
FROM ranking
WHERE posicao <= 15
ORDER BY janela_meses, posicao;
```

O trecho está resumido; o arquivo traz mais colunas. A tabela `acumulado` vem de [`sql/00_tabela_acumulado.sql`](sql/00_tabela_acumulado.sql), que compõe as variações mensais com `EXP(SUM(LN(1 + variacao / 100)))`, porque o SQLite não tem função de produto.

Três conferências seguram as contas. O acumulado de 12 meses do índice geral (4,6%) e da alimentação no domicílio (5,7%) bate, a menos do arredondamento, com o acumulado em 12 meses que o próprio IBGE publica na tabela 7060 (variável 2265). A soma das contribuições de todos os subitens dá 14,73 pontos para um IPCA de 14,7% em 36 meses. E o peso certo é o do próprio mês: com ele, a soma reproduz o índice geral com erro médio de 0,003 ponto; com o peso do mês anterior, o erro sobe para 0,021.

## Até onde os números vão

O recorte de São Paulo é a região metropolitana inteira. Campinas não tem IPCA próprio.

A cesta atual (POF 2017-2018) vale desde jan/2020, e no Brasil os 377 subitens têm dado nos 82 meses. Na RM de São Paulo, 134 subitens não entram na cesta local (peixes regionais e açaí, por exemplo) e ficam fora das contas da região. Um item só entra numa janela se tiver variação em todos os meses dela.

Nos rankings de alta e de queda entram só subitens com peso de 0,2% ou mais no início da janela, para não destacar o que quase ninguém compra. A tabela completa está em `resultados/08_subitens_completo.csv` e no painel.

O teste de persistência mede associação entre anos seguidos, sem explicar o motivo, e com 103 a 112 itens por par uma correlação de 0,2 é pequena.

É uma análise de dados históricos, sem recomendação de investimento nem orientação financeira individual.

## Para o orçamento de casa ou de um pequeno negócio

Comece pelos itens grandes. Plano de saúde, gasolina, energia, refeição fora e aluguel ocupam muito do orçamento, e uma economia pequena num deles pesa mais do que cortar um item que dobrou de preço e quase não entra na conta.

Refaça a conta com a sua cesta. Um restaurante, uma lanchonete ou uma família que gasta muito com comida em casa sentiu mais do que os 14,7% do IPCA em 36 meses. O painel mostra o peso e a alta de cada item para quem quer reajustar preço ou planejar gasto.

E acompanhe mês a mês, sem contar que a alta do ano passado vai se repetir. O café moído subiu 48,1% num período de 12 meses e caiu 18,4% no seguinte.

## Reproduzir

```
python -m pip install pandas matplotlib
python -I analise.py
```

Na primeira vez o script baixa sozinho os dois arquivos da API do SIDRA para `dados/` (cerca de 48 MB em JSON, menos de um minuto). Para baixar à mão, no PowerShell, dentro da pasta do projeto:

```powershell
mkdir dados
curl.exe -L --retry 5 -o dados\ipca_brasil.json "https://apisidra.ibge.gov.br/values/t/7060/n1/all/v/63,66/p/all/c315/all/d/v63%202,v66%204"
curl.exe -L --retry 5 -o dados\ipca_rm_sao_paulo.json "https://apisidra.ibge.gov.br/values/t/7060/n7/3501/v/63,66/p/all/c315/all/d/v63%202,v66%204"
```

O comando gera `graficos/`, `resultados/` (com `numeros.json`, `conclusoes.md` e os dados do painel) e `painel.html`, a partir de `painel_modelo.html`. Para incluir um mês novo, apague os dois arquivos de `dados/` e rode de novo. Se o `-I` esconder o pandas instalado só para o seu usuário, use um ambiente virtual.

Outros gráficos em [`graficos/`](graficos/): maiores altas por janela, grupos no Brasil e em São Paulo, índice por grupo desde jan/2020 e a persistência ano a ano.
