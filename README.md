# Inflação por item do IPCA: o que mais subiu e o que mais pesou no bolso

Português | [English](README.en.md)

**Pergunta:** quais itens do dia a dia ficaram mais caros que a inflação média nos últimos 3 anos, e quais pesaram mais no orçamento das famílias?

## Resultado em 30 segundos

- De nov/2023 a out/2026 o IPCA subiu 14,7% no Brasil, e só 4 itens (plano de saúde, gasolina, energia elétrica e refeição fora de casa) responderam por **20,2%** dessa alta. Nenhum deles está entre os que mais subiram: pesam porque ocupam uma parte grande do orçamento.
- A alimentação no domicílio subiu 18,5% no Brasil e 22,1% na Região Metropolitana de São Paulo no mesmo período, acima do índice geral.
- A alta de um ano diz pouco sobre a do ano seguinte: a correlação de postos (Spearman) entre um ano e o seguinte ficou entre 0,05 e 0,22 nos pares de anos de 2020 a 2025.

**[Ver o painel](https://carvalhoo3.github.io/inflacao-por-item-ipca/painel.html)**

![Itens que mais pesaram na inflação de 36 meses](graficos/contribuicoes_36m.png)

## O que fazer com isso

Para quem cuida do orçamento de casa ou de um pequeno negócio:

1. **Comece pelos itens grandes.** Plano de saúde, gasolina, energia, refeição fora e aluguel ocupam muito do orçamento. Uma economia pequena num deles pesa mais que cortar um item que dobrou de preço mas quase não entra na conta.
2. **Use a sua cesta, não só o índice geral.** Em 36 meses a alimentação no domicílio subiu 18,5% no Brasil e 22,1% na Região Metropolitana de São Paulo, contra 14,7% do índice geral. Um restaurante, uma lanchonete ou uma família que gasta muito com comida em casa sentiu mais que o IPCA. Para reajustar preço ou planejar gasto, vale refazer a conta com os itens que você compra de verdade (o painel mostra o peso e a alta de cada um).
3. **Não planeje contando que a alta do ano passado vai se repetir.** A correlação entre a alta de um ano e a do ano seguinte ficou entre 0,05 e 0,22 nos pares de anos desde 2020. O café moído subiu 48,1% de nov/2024 a out/2025 e caiu 18,4% nos 12 meses seguintes. Melhor acompanhar mês a mês do que extrapolar.

Análise de dados históricos. Não é recomendação de investimento nem orientação financeira individual.

## Perguntas respondidas

1. Quanto subiu o índice geral em 12, 24 e 36 meses e desde jan/2020, no Brasil e na RM de São Paulo.
2. Quais itens do dia a dia mais subiram em cada janela, comparados ao índice geral.
3. Quais itens ficaram mais baratos.
4. Quais itens mais pesaram na inflação (contribuição = peso x variação).
5. Como os grupos se comportaram (alimentação no domicílio, habitação, transportes, saúde e os demais).
6. Onde a RM de São Paulo se descolou do Brasil.
7. Se quem subiu muito num ano continua subindo no ano seguinte (teste estatístico).

## Dados

- **Fonte:** IBGE, Sistema IBGE de Recuperação Automática (SIDRA), [tabela 7060](https://sidra.ibge.gov.br/tabela/7060): "IPCA - Variação mensal, acumulada no ano, acumulada em 12 meses e peso mensal, para o índice geral, grupos, subgrupos, itens e subitens de produtos e serviços (a partir de janeiro/2020)". Baixada pela API pública `https://apisidra.ibge.gov.br`.
- **Variáveis usadas:** variação mensal (v63) e peso mensal (v66), para todas as 457 categorias da classificação 315 (índice geral, 9 grupos, 19 subgrupos, 51 itens e 377 subitens).
- **Recortes:** Brasil (n1) e Região Metropolitana de São Paulo (n7, código 3501).
- **Período:** jan/2020 a out/2026 (82 meses). Out/2026 era o último mês publicado na API quando o script rodou; ele usa sempre o último mês disponível.
- **Licença:** o IBGE é uma fundação pública federal, e os dados abertos do Poder Executivo federal seguem o [Decreto 8.777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm) (Política de Dados Abertos). O art. 4º diz que esses dados "são de livre utilização pelos Poderes Públicos e pela sociedade", e o art. 2º, III, define dado aberto como o publicado sob licença que permite livre uso, "limitando-se a creditar a autoria ou a fonte". Crédito: IBGE, SIDRA, tabela 7060.
- **Filtro "do dia a dia":** nos rankings de alta e queda entram só subitens com peso de 0,2% ou mais no orçamento no início da janela, para não destacar itens que quase ninguém compra. A tabela completa (todos os subitens) fica em `resultados/08_subitens_completo.csv` e no painel.

Os arquivos baixados (cerca de 48 MB em JSON) ficam em `dados/` e não vão para o repositório. Ficam só os resultados agregados.

## O que foi feito

1. **Download e conferência:** o `analise.py` baixa as duas tabelas da API, confere se falta algum mês, se há linhas repetidas, se a soma dos pesos dos subitens dá 100% em cada mês e se há peso negativo, e mostra tudo na tela antes das contas.
2. **Banco SQLite:** uma tabela `ipca` com região, código, nome, nível (geral, grupo, subgrupo, item, subitem), mês, variação mensal e peso.
3. **Consultas SQL comentadas** na pasta [`sql/`](sql/):
   - `00_tabela_acumulado.sql`: variação acumulada de cada categoria em 12, 24 e 36 meses e desde jan/2020, com o peso no início de cada janela
   - `01_visao_geral.sql`: índice geral por janela, quantos subitens subiram acima dele e a soma das contribuições
   - `02_maiores_altas.sql` e `03_maiores_quedas.sql`: rankings por janela
   - `04_maiores_contribuicoes.sql`: os itens que mais pesaram, com a parte acumulada do IPCA
   - `05_grupos.sql` e `06_indice_mensal.sql`: grupos por janela e mês a mês (dez/2019 = 100)
   - `07_brasil_vs_sao_paulo.sql`: diferença entre RM de São Paulo e Brasil em 36 meses
   - `08_subitens_completo.sql`: tabela completa para o painel
   - `09_persistencia.sql` e `10_variacao_anual_subitens.sql`: base do teste de persistência
4. **Estatística em Python:** correlação de postos (Spearman) entre a alta de cada item num período de 12 meses e no seguinte, no par mais recente e em cada par de anos-calendário de 2020 a 2025, com p-valor por permutação e intervalo de 95% por bootstrap feitos com numpy (`resultados/11_persistencia_pares_de_anos.csv`).
5. **Gráficos** em [`graficos/`](graficos/), feitos com matplotlib.
6. **Painel** de uma página ([`painel.html`](painel.html)), gerado pelo script a partir de `painel_modelo.html`: indicadores do topo, achados, tabela de todos os itens com escolha de região, janela e ordem (contribuição, alta ou peso) e busca, gráficos e a seção "Como foi feito". Os dados do painel ficam organizados em `resultados/painel_dados.json`.
7. Os números citados no texto ficam em `resultados/numeros.json` e as conclusões em `resultados/conclusoes.md`.

## SQL em destaque

Consulta [`sql/04_maiores_contribuicoes.sql`](sql/04_maiores_contribuicoes.sql): uma CTE calcula a contribuição de cada subitem (peso no início da janela x alta acumulada), e duas funções de janela fazem o ranking e a soma acumulada, que mostra quanto do IPCA os primeiros itens explicam:

```sql
ranking AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY janela_meses ORDER BY contribuicao_pp DESC) AS posicao,
           SUM(contribuicao_pp) OVER (PARTITION BY janela_meses ORDER BY contribuicao_pp DESC
                                      ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS contribuicao_acumulada_pp
    FROM contrib
)
```

A variação acumulada de cada janela (arquivo [`sql/00_tabela_acumulado.sql`](sql/00_tabela_acumulado.sql)) usa `EXP(SUM(LN(1 + variacao / 100)))`, porque o SQLite não tem função de produto.

## Estatística: quem subiu muito num ano continua subindo?

Para cada par de períodos de 12 meses seguidos, o `analise.py` calcula a correlação de postos de Spearman entre a alta de cada item no primeiro período e no segundo. A correlação vai de -1 a 1: perto de 1, quem subiu mais num ano também subiria mais no seguinte; perto de 0, uma coisa não diz nada sobre a outra.

- No par mais recente (nov/2024 a out/2025 contra nov/2025 a out/2026), deu 0,25 com 111 itens. Para medir a incerteza, o script faz dois testes com 10.000 sorteios cada: embaralhando a alta do ano seguinte entre os itens (permutação), uma correlação desse tamanho aparece por acaso só em 0,8% das vezes (p = 0,008); sorteando os itens com reposição (bootstrap), o intervalo de 95% vai de 0,03 a 0,46.
- Nos 5 pares de anos-calendário de 2020 a 2025, ficou entre 0,05 e 0,22, e só 1 dos 5 pares teve p abaixo de 0,05 (os p-valores vão de 0,023 a 0,606; os intervalos de 95%, de -0,18 a 0,42).
- Dos itens no quarto de maior alta de um ano, entre 33,3% e 78,6% ficaram na metade de cima no ano seguinte, quando o acaso daria 50%. Essa faixa vem de grupos pequenos (26 a 28 itens por par), então varia muito de um ano para outro e serve só como ilustração.

Em português simples: a alta do ano passado ajuda pouco a prever a deste ano. No período mais recente a relação provavelmente existe, mas é fraca; nos anos-calendário, na maioria dos pares, não dá para distinguir de zero. Os números ficam em `resultados/numeros.json` (chaves `rho_*` e `pares_*`) e em `resultados/11_persistencia_pares_de_anos.csv` (com p-valor e intervalo de cada par).

## Cuidados nas contas

- **Variações não se somam.** A variação acumulada é o produto de (1 + variação mensal / 100), menos 1. Como o SQLite não tem função de produto, a conta usa `EXP(SUM(LN(...)))`, que dá o mesmo resultado. O acumulado de 12 meses do índice geral (4,6%) e da alimentação no domicílio (5,7%) bate, a menos do arredondamento, com o acumulado em 12 meses que o próprio IBGE publica na tabela 7060 (variável 2265).
- **Contribuição.** Contribuição em pontos percentuais = peso do item no primeiro mês da janela x variação acumulada / 100. Somando todos os subitens, dá 14,73 pontos para um IPCA de 14,7% em 36 meses; a pequena diferença vem do arredondamento das variações mensais (duas casas) e dos pesos.
- **Peso do mês certo.** O peso que o IBGE publica para um mês é o que multiplica a variação daquele mesmo mês. Foi conferido nos dados: com o peso do próprio mês, a soma reproduz o índice geral com erro médio de 0,003 ponto; com o peso do mês anterior, o erro é 0,021.
- **Itens que entram ou saem da cesta.** A cesta atual (POF 2017-2018) vale desde jan/2020, então no Brasil os 377 subitens têm dado nos 82 meses. Na RM de São Paulo, 134 subitens não fazem parte da cesta local (ex.: peixes regionais, açaí); eles ficam de fora das contas de São Paulo. Mesmo assim, as consultas só aceitam um item numa janela se ele tiver variação em todos os meses dela.
- **Correlação fraca, sem previsão.** O teste de persistência mostra associação fraca entre um ano e o seguinte. Ele não explica por quê, e com 103 a 112 itens por par uma correlação de 0,2 é pequena.
- **Região metropolitana.** O recorte de São Paulo é a região metropolitana, não só a capital. Campinas não tem IPCA próprio.

## Conclusões

Números gerados pelo `analise.py` (também em `resultados/conclusoes.md`):

1. Índice geral: até out/2026 (último mês publicado), o IPCA acumulou 4,6% em 12 meses, 9,5% em 24 meses e 14,7% em 36 meses no Brasil. Desde jan/2020 foram 44,9%. Na Região Metropolitana de São Paulo: 4,9%, 10,4%, 15,9% e 47,0%.
2. Itens que mais subiram (com peso de 0,2% ou mais no orçamento): em 12 meses, tomate (+63,3%, 13,7 vezes o IPCA); em 36 meses, transporte por aplicativo (+60,9%), cigarro (+60,2%) e café moído (+56,1%), cerca de 3,8 a 4,1 vezes o índice. Desde jan/2020, café moído lidera com +162,4%.
3. O que mais pesou: em 36 meses, plano de saúde (0,86 ponto), gasolina (0,76), energia elétrica residencial (0,76) e refeição (0,60) somam 2,98 dos 14,7 pontos do IPCA, ou 20,2% da inflação do período. Nenhum deles está entre as 15 maiores altas: pesam porque ocupam uma parte grande do orçamento.
4. Grupos em 36 meses (Brasil): alimentação no domicílio +18,5%, saúde e cuidados pessoais +18,0%, habitação +15,2% e transportes +9,7%, contra 14,7% do índice geral. Educação subiu 20,3% e comunicação só 6,9%. Desde jan/2020, a alimentação no domicílio subiu 67,2%, bem acima dos 44,9% do índice.
5. São Paulo: em 36 meses a alimentação no domicílio subiu 22,1% na RM de São Paulo, contra 18,5% no Brasil. Entre os itens com peso de 0,2% ou mais nas duas cestas, seguro voluntário de veículo foi o que mais se descolou para cima (18,7% em SP contra -1,4% no Brasil), e café moído para baixo (49,5% contra 56,1%).
6. Quedas e persistência: em 36 meses, refrigerador (-9,5%), automóvel usado (-6,9%) e aparelho telefônico (-6,5%) ficaram mais baratos. A alta de um ano diz pouco sobre a do ano seguinte: a correlação de postos entre os dois últimos períodos de 12 meses foi 0,25 (111 itens; intervalo de 95% por bootstrap de 0,03 a 0,46, p = 0,008 por permutação), e nos 5 pares de anos de 2020 a 2025 ficou entre 0,05 e 0,22 (correlação fraca; só 1 dos 5 pares com p abaixo de 0,05). Dos itens no quarto de maior alta de um ano (26 a 28 itens por par, grupos pequenos e com muito ruído), entre 33,3% e 78,6% ficaram na metade de cima no ano seguinte (50% seria o esperado por acaso). Exemplo de virada: café moído subiu 48,1% de nov/2024 a out/2025 e caiu 18,4% de nov/2025 a out/2026.

Mais gráficos:

![Maiores altas em 36 meses](graficos/altas_36m.png)
![Grupos em 36 meses, Brasil e RM de São Paulo](graficos/grupos_36m_brasil_sp.png)
![Preços por grupo desde jan/2020](graficos/indice_grupos.png)
![Quem subiu muito num ano continua subindo?](graficos/persistencia.png)
![RM de São Paulo x Brasil](graficos/sao_paulo_vs_brasil.png)

As maiores altas em 12 e 24 meses estão em `graficos/altas_12m.png` e `graficos/altas_24m.png`.

## Como rodar

Precisa de Python 3.9 ou mais novo, com pandas e matplotlib:

```
python -m pip install pandas matplotlib
python -I analise.py
```

Na primeira vez o script baixa sozinho os dois arquivos da API do SIDRA para `dados/` (leva menos de um minuto). Para baixar à mão (PowerShell, dentro da pasta do projeto):

```powershell
mkdir dados
curl.exe -L --retry 5 -o dados\ipca_brasil.json "https://apisidra.ibge.gov.br/values/t/7060/n1/all/v/63,66/p/all/c315/all/d/v63%202,v66%204"
curl.exe -L --retry 5 -o dados\ipca_rm_sao_paulo.json "https://apisidra.ibge.gov.br/values/t/7060/n7/3501/v/63,66/p/all/c315/all/d/v63%202,v66%204"
```

Para atualizar com um mês novo, apague os dois arquivos de `dados/` e rode de novo. O comando gera `graficos/`, `resultados/` e `painel.html`.

O `-I` faz o Python ignorar pacotes instalados só para o seu usuário. Se aparecer "No module named pandas", instale num ambiente virtual (`python -m venv .venv`, ative e rode o pip de novo) ou rode sem o `-I`.

## Ferramentas

SQL (SQLite, com CTE e funções de janela), Python, pandas, numpy, matplotlib, HTML/CSS/JavaScript.
