# Quatro itens explicam 20,2% da inflação de três anos, e nenhum deles está entre os que mais subiram

Português | [English](README.en.md)

> Para conter o efeito da inflação no orçamento de uma casa ou de um pequeno negócio, vale mais vigiar os itens que mais sobem de preço ou os que mais pesam?

Nos dados de 2020 a 2026, os que mais pesam. Montei as duas listas só com o que se sabia no mês da escolha e medi quanto cada uma explicou da inflação dos 12 meses seguintes, em 59 períodos (de jan/2021 a dez/2021 até nov/2025 a out/2026). Os 15 itens de maior peso explicaram mais que os 15 de maior alta nos 12 meses anteriores em **59 dos 59**, com mediana de **43,6% contra 7,7%**. Boa parte da diferença é tamanho: a lista de peso cobre cerca de 41,7% do orçamento e a de altas, 11,8%.

De nov/2023 a out/2026 o IPCA subiu 14,7% no Brasil, e plano de saúde, gasolina, energia elétrica residencial e refeição responderam por **20,2%** dessa alta. A conta foi refeita nas 47 janelas de 36 meses que cabem desde jan/2020: a parte dos quatro itens de maior contribuição em cada janela ficou entre **13,4% e 26,7%**.

Olhar a alta do ano passado ajuda pouco a prever a do próximo. A correlação de postos entre a alta de cada item em dois períodos seguidos de 12 meses foi 0,25, com intervalo de 95% de 0,03 a 0,46.

O [painel](https://carvalhoo3.github.io/inflacao-por-item-ipca/painel.html) traz o cupom abaixo, as janelas móveis e a tabela dos 377 subitens com busca, nas duas regiões.

| Cupom do IPCA, Brasil, nov/2023 a out/2026 | Peso no início | Alta | Pontos do IPCA |
|---|---:|---:|---:|
| Plano de saúde | 3,9% | 21,9% | 0,86 |
| Gasolina | 5,1% | 14,9% | 0,76 |
| Energia elétrica residencial | 4,0% | 18,8% | 0,76 |
| Refeição | 3,6% | 16,8% | 0,60 |
| Os outros 373 subitens | | | 11,75 |
| Total | | | 14,73 |

O café moído, que subiu 56,1% no mesmo período, está na linha dos outros 373: ocupava 0,38% da cesta em nov/2023.

![Itens que mais pesaram na inflação de 36 meses](graficos/contribuicoes_36m.png)

## Listas montadas antes do resultado

A contribuição de um item é o peso dele no orçamento no começo do período vezes a alta acumulada. Para comparar listas de vigilância, a lista tem de existir antes do período. Em out/2025 dava para montar duas: os 15 itens de maior peso naquele mês e os 15 que mais tinham subido nos 12 meses anteriores, entre os que ocupam ao menos 0,2% do orçamento. A terceira linha da tabela é outra coisa: os 15 de maior contribuição no próprio período, escolhidos depois de ver o resultado. Por construção nenhuma lista de 15 itens explica mais que ela, então ela serve só de teto.

| Lista, nov/2025 a out/2026 | Parte do orçamento em out/2025 | Parte da inflação |
|---|---:|---:|
| 15 de maior peso | 42,0% | 40,5% |
| 15 maiores altas dos 12 meses anteriores | 7,5% | 13,9% |
| 15 maiores contribuições, escolhidas depois (teto) | 33,7% | 49,0% |

Um período só pode ser sorte, então repeti a escolha em cada mês possível, de dez/2020 a out/2025, e medi sempre os 12 meses seguintes:

| Lista, 59 períodos de 12 meses | Parte do orçamento (mediana) | Parte da inflação (mediana) | Menor | Maior |
|---|---:|---:|---:|---:|
| 15 de maior peso | 41,7% | 43,6% | -1,7% | 66,5% |
| 15 maiores altas dos 12 meses anteriores | 11,8% | 7,7% | -61,2% | 26,2% |
| 15 maiores contribuições, escolhidas depois (teto) | 34,0% | 56,3% | 41,5% | 90,5% |

A lista de peso explicou mais que a de altas nos 59 períodos, mas oscila bastante: parte negativa quer dizer que os itens da lista, somados, caíram enquanto o índice subiu. Descontado o tamanho, a lista de altas também perde. A alta média dos seus itens, ponderada pelo peso, foi 0,83 vez o IPCA do período seguinte na mediana; a da lista de peso, 1,03 vez. Quem tinha subido muito subiu, na mediana, menos que o índice no ano seguinte.

A consulta é [`sql/13_altas_x_pesos.sql`](sql/13_altas_x_pesos.sql). O mesmo `EXP(SUM(LN(...)))` das outras consultas, sobre uma moldura móvel de 12 linhas, dá a alta anterior; `LEAD` busca o peso e a alta dos 12 meses seguintes na mesma série, e `ROW_NUMBER` corta cada lista no 15º item. O resultado, período a período, está em `resultados/13_altas_x_pesos.csv`.

## A mesma conta em 47 janelas

Um número de uma janela só pode ser sorte do período. Por isso a consulta [`sql/12_concentracao_janelas_moveis.sql`](sql/12_concentracao_janelas_moveis.sql) calcula a contribuição de cada subitem em toda janela de 36 meses que termina entre dez/2022 e out/2026, ordena os itens dentro de cada janela e soma os quatro primeiros. Ela roda no `analise.py` junto com as outras e grava `resultados/12_concentracao_janelas_moveis.csv`.

```sql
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
    ROUND(g.ipca_pct, 2)                                    AS ipca_36m_pct,
    ROUND(SUM(r.contribuicao_pp), 2)                        AS top4_pp,
    ROUND(100.0 * SUM(r.contribuicao_pp) / g.ipca_pct, 1)   AS top4_parte_do_ipca_pct,
    MAX(CASE WHEN r.posicao = 1 THEN r.nome END) || '; ' ||
    MAX(CASE WHEN r.posicao = 2 THEN r.nome END) || '; ' ||
    MAX(CASE WHEN r.posicao = 3 THEN r.nome END) || '; ' ||
    MAX(CASE WHEN r.posicao = 4 THEN r.nome END)            AS top4_itens
FROM geral g
JOIN ranking r ON r.fim = g.fim AND r.posicao <= 4
GROUP BY g.inicio, g.fim, g.ipca_pct
ORDER BY g.fim;
```

O SQLite não tem função de produto, então a alta acumulada sai de `EXP(SUM(LN(1 + x)))` sobre a moldura de 36 linhas. `FIRST_VALUE` pega o peso do primeiro mês da mesma moldura, e o `COUNT` descarta as janelas incompletas do começo da série. Os quatro nomes de cada janela saem em ordem por `MAX(CASE ...)`; um `GROUP_CONCAT` com `ORDER BY` faria o mesmo em menos linhas, mas só existe a partir do SQLite 3.44.

A menor parte foi 13,4% (fev/2020 a jan/2023) e a maior, 26,7% (nov/2022 a out/2025), com mediana de 19,5%. Os itens do topo mudam: nas primeiras janelas apareciam automóvel novo e emplacamento. O plano de saúde esteve entre os quatro em 38 das 47 janelas.

![Parte da inflação explicada pelos 4 itens que mais pesaram, em cada janela de 36 meses](graficos/concentracao_janelas.png)

## A alta de um ano prevê mal a do seguinte

O café moído subiu 48,1% de nov/2024 a out/2025 e caiu 18,4% nos 12 meses seguintes. Para ver se isso é regra, medi a correlação de postos de Spearman entre a alta de cada item (peso de 0,2% ou mais) num período de 12 meses e no seguinte. O intervalo de 95% vem de 10.000 sorteios de itens com reposição (bootstrap), e o p-valor de 10.000 embaralhamentos da alta do segundo período entre os itens.

| Períodos | Itens | Spearman | Intervalo de 95% | p |
|---|---:|---:|---:|---:|
| 2020 para 2021 | 104 | 0,05 | -0,16 a 0,26 | 0,590 |
| 2021 para 2022 | 103 | 0,17 | -0,05 a 0,39 | 0,089 |
| 2022 para 2023 | 105 | 0,11 | -0,11 a 0,32 | 0,262 |
| 2023 para 2024 | 112 | 0,05 | -0,18 a 0,29 | 0,606 |
| 2024 para 2025 | 109 | 0,22 | 0,01 a 0,42 | 0,023 |
| nov/2024 a out/2025 para nov/2025 a out/2026 | 111 | 0,25 | 0,03 a 0,46 | 0,008 |

Só 1 dos 5 pares de anos-calendário teve p abaixo de 0,05. Quando a relação aparece, ela é fraca: uma lista de "quem subiu muito no ano passado" serve mal como lista de vigilância para o ano que vem.

## São Paulo, item por item

Na Região Metropolitana de São Paulo a alimentação no domicílio subiu 22,1% em 36 meses, contra 18,5% no Brasil. Comparar índices de cestas diferentes mistura preço com composição, então juntei os 98 subitens com peso de 0,2% ou mais nas duas cestas e calculei a diferença de alta item a item, na mesma janela.

Em média, a alta em SP ficou 1,2 ponto acima da nacional. O intervalo de 95% por bootstrap vai de 0,4 a 2,2, e um teste de troca de sinal (10.000 sorteios) dá p = 0,005. A mediana da diferença, porém, é só 0,3 ponto, e SP subiu mais em 55 dos 98 itens: boa parte da média vem de poucos casos, como o seguro voluntário de veículo (18,7% em SP, -1,4% no Brasil). O resultado está em `resultados/14_sp_x_brasil_teste.csv`.

## Até onde a fonte deixa ir

O IBGE não publica margem de erro para o IPCA. Os 20,2% descrevem a cesta inteira de um período e não ganharam intervalo de confiança. A faixa de 13,4% a 26,7% mostra quanto o número varia no tempo, que é a incerteza que dá para medir com esses dados.

Os pesos partem da POF 2017-2018 e mudam mês a mês com os preços relativos. Uma família com gasto muito diferente da média (sem plano de saúde, sem carro) tem outra cesta, e a conta dela muda.

A tabela 7060 começa em jan/2020, com a cesta atual. Não dá para estender as janelas para antes disso sem trocar de tabela e de estrutura de subitens.

A contribuição usa o peso do primeiro mês da janela. A soma de todos os subitens dá 14,73 pontos para um IPCA de 14,7% em 36 meses, uma sobra pequena que vem dessa aproximação.

O recorte paulista é a região metropolitana inteira; Campinas não tem IPCA próprio. Na RM, 134 subitens ficam fora da cesta local (peixes regionais e açaí, por exemplo). E a RM de São Paulo faz parte da amostra nacional, então o teste da seção anterior compara séries que não são independentes.

É uma análise de dados históricos, sem recomendação de investimento nem orientação financeira individual.

## Como eu cheguei aqui

Escolhi o peso do próprio mês depois de testar as duas opções. Com ele, a soma de peso vezes variação dos subitens reproduz o índice geral com erro médio de 0,003 ponto; com o peso do mês anterior, o erro sobe para 0,021. O `analise.py` refaz esse teste toda vez que roda.

Cortei os rankings de alta em 0,2% do orçamento. Sem o corte, o topo vira uma lista de itens que quase ninguém compra, e a lista de maiores altas perderia por falta de peso antes de qualquer conta.

A versão anterior respondia à pergunta de abertura comparando, no mesmo período, as 15 maiores altas com as 15 maiores contribuições. Numa revisão apareceu o defeito: a segunda lista é escolhida pelo próprio resultado e ganha de qualquer outra lista de 15 itens, então a vitória dela estava garantida antes da conta. Refiz com listas que dava para montar no mês anterior ao período e mantive a lista das maiores contribuições só como teto.

A primeira versão que publiquei trazia a correlação de Spearman sem intervalo e sem p-valor. Sem intervalo, uma correlação de 0,17 não diz se é diferente de zero; com ele, quatro dos cinco pares de anos passam pelo zero. Fiz o bootstrap e a permutação à mão, com numpy, para não depender do scipy.

Quis dar um intervalo de confiança aos 20,2% e desisti, e o motivo está na pergunta que cada número responde. Os 20,2% descrevem esta cesta neste período: quanto do IPCA medido veio de quatro itens. Ali não há amostra de itens, e sortear itens com reposição mediria como o número seria com outra cesta, coisa que ninguém perguntou. A correlação de Spearman e o teste SP x Brasil também usam todos os itens que passam no corte, mas perguntam por uma tendência: se a alta de um item costuma se repetir no ano seguinte, se os preços em SP costumam subir mais. Nesses testes a premissa é tratar os itens como amostra do processo que gera as variações de preço, e o bootstrap mede quanto a resposta mudaria com outros itens de comportamento parecido. A premissa tem um ponto fraco: se itens próximos andam juntos (carnes entre si, combustíveis entre si), eles não são independentes, e os intervalos saem estreitos demais. Sortear meses, no caso dos 20,2%, quebraria a sequência que a janela de 36 meses precisa. Troquei pela faixa entre janelas móveis, que mostra se o número se repete em outros períodos.

Na comparação com São Paulo, a média sozinha passaria a ideia de uma diferença maior do que a típica. A mediana de 0,3 ponto mostra que ela depende de poucos itens, por isso as duas estão no texto.

A versão anterior deste texto mostrava a persistência também pelo quarto de itens de maior alta de cada ano: entre 33,3% e 78,6% deles ficaram na metade de cima no ano seguinte. Com 26 a 28 itens por grupo o número oscila demais, e tirei do texto. Ele continua em `resultados/11_persistencia_pares_de_anos.csv`.

## O que eu faria a seguir

Repetiria a conta com o INPC, que usa a cesta das famílias de renda mais baixa, onde comida e energia pesam mais. A pergunta passa a ser se os quatro itens mudam com a renda.

Agendaria o `analise.py` para rodar todo mês, logo depois da divulgação do IBGE, para a janela móvel ganhar um ponto novo sem trabalho manual.

E trocaria a aproximação do peso inicial pela decomposição exata, mês a mês, para a soma das contribuições bater com o índice até a última casa.

## Para rodar

```
python -m pip install pandas matplotlib
python -I analise.py
```

As consultas pedem o SQLite 3.35 ou mais novo, com as funções `LN` e `EXP`. O SQLite vem dentro do Python, e o script confere a versão e essas funções antes de rodar, parando com um aviso se faltar algo. Rodei com Python 3.12 e SQLite 3.49.

Na primeira vez o script baixa da API do SIDRA cerca de 48 MB em JSON para `dados/` (pasta fora do Git). Depois monta o SQLite, roda as consultas de [`sql/`](sql/) e grava `resultados/`, `graficos/` e `painel.html`. Para pegar um mês novo, apague os arquivos de `dados/` e rode de novo.

## Fonte e licença

Dados: IBGE, [SIDRA, tabela 7060](https://sidra.ibge.gov.br/tabela/7060) ("IPCA - Variação mensal, acumulada no ano, acumulada em 12 meses e peso mensal..."), variáveis 63 (variação mensal) e 66 (peso mensal), 457 categorias da classificação 315, Brasil e RM de São Paulo, jan/2020 a out/2026. A página da tabela não nomeia uma licença. Como dado aberto do Poder Executivo federal, vale o [Decreto 8.777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm), que garante livre uso pela sociedade com crédito à fonte. Crédito: IBGE, SIDRA, tabela 7060.

Código: licença [MIT](LICENSE).
