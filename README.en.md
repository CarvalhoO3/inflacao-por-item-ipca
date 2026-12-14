# Four items explain 20.2% of three years of inflation, and none of them is among the biggest price increases

[Português](README.md) | English

> To contain the effect of inflation on a household or small business budget, should you watch the items whose prices rise the most, or the ones that weigh the most?

In the 2020 to 2026 data, the ones that weigh the most. I built both lists using only what was known in the month of the choice and measured how much of the next 12 months of inflation each one explained, over 59 periods (from Jan/2021-Dec/2021 to Nov/2025-Oct/2026). The 15 heaviest items explained more than the 15 biggest risers of the previous 12 months in **59 of the 59**, with medians of **43.6% against 7.7%**. Much of the gap is size: the weight list covers about 41.7% of the budget and the risers list 11.8%.

From Nov/2023 to Oct/2026 Brazil's consumer price index (IPCA) rose 14.7%, and health insurance, gasoline, residential electricity and eating out accounted for **20.2%** of that rise. I redid the calculation for all 47 36-month windows since Jan/2020: the share of the four largest contributors in each window ranged from **13.4% to 26.7%**.

Last year's increase says little about next year's. The rank correlation between each item's rise in two consecutive 12-month periods was 0.25, with a 95% interval from 0.03 to 0.46.

The [dashboard](https://carvalhoo3.github.io/inflacao-por-item-ipca/painel.html) (in Portuguese) has the receipt below, the rolling windows and a searchable table of all 377 sub-items for Brazil and the São Paulo metropolitan area.

| IPCA receipt, Brazil, Nov/2023 to Oct/2026 | Starting weight | Rise | IPCA points |
|---|---:|---:|---:|
| Health insurance | 3.9% | 21.9% | 0.86 |
| Gasoline | 5.1% | 14.9% | 0.76 |
| Residential electricity | 4.0% | 18.8% | 0.76 |
| Eating out (meals) | 3.6% | 16.8% | 0.60 |
| The other 373 sub-items | | | 11.75 |
| Total | | | 14.73 |

Ground coffee rose 56.1% over the same period and sits in the "other 373" line: it was 0.38% of the basket in Nov/2023.

## Lists built before the outcome

An item's contribution is its budget weight at the start of the period times its cumulative rise. A watch list has to exist before the period it watches. In Oct/2025 two lists could be built: the 15 heaviest items that month, and the 15 that had risen the most in the previous 12 months among items with at least 0.2% of the budget. The third row is different: the 15 largest contributions of the period itself, picked after seeing the outcome. By construction no list of 15 items explains more, so it is only a ceiling.

| List, Nov/2025 to Oct/2026 | Share of budget in Oct/2025 | Share of inflation |
|---|---:|---:|
| 15 heaviest | 42.0% | 40.5% |
| 15 biggest risers of the previous 12 months | 7.5% | 13.9% |
| 15 largest contributions, picked afterwards (ceiling) | 33.7% | 49.0% |

Repeated for every possible choice month from Dec/2020 to Oct/2025, always measuring the following 12 months:

| List, 59 12-month periods | Share of budget (median) | Share of inflation (median) | Lowest | Highest |
|---|---:|---:|---:|---:|
| 15 heaviest | 41.7% | 43.6% | -1.7% | 66.5% |
| 15 biggest risers of the previous 12 months | 11.8% | 7.7% | -61.2% | 26.2% |
| 15 largest contributions, picked afterwards (ceiling) | 34.0% | 56.3% | 41.5% | 90.5% |

The weight list beat the risers list in all 59 periods, though it swings a lot (a negative share means the list's items, added up, fell while the index rose). Adjusted for size, the risers list still loses: the weight-adjusted average rise of its items was 0.83 times the next period's IPCA at the median, against 1.03 for the weight list.

Query: [`sql/13_altas_x_pesos.sql`](sql/13_altas_x_pesos.sql) (a 12-row moving frame for the previous rise, `LEAD` for the next 12 months, `ROW_NUMBER` to cut each list at 15). Period-by-period results: `resultados/13_altas_x_pesos.csv`.

## Same calculation, 47 windows

One window could be luck. [`sql/12_concentracao_janelas_moveis.sql`](sql/12_concentracao_janelas_moveis.sql) runs inside the pipeline and computes every sub-item's contribution in every 36-month window ending between Dec/2022 and Oct/2026, using window functions over a 36-row frame:

```sql
WINDOW w AS (PARTITION BY codigo ORDER BY mes ROWS BETWEEN 35 PRECEDING AND CURRENT ROW)
-- cumulative rise: SQLite has no PRODUCT(), so EXP(SUM(LN(1 + x))) OVER w
-- starting weight: FIRST_VALUE(peso) OVER w
-- rank inside each window: ROW_NUMBER() OVER (PARTITION BY mes ORDER BY contribution DESC)
```

The lowest share was 13.4% (Feb/2020 to Jan/2023), the highest 26.7% (Nov/2022 to Oct/2025), median 19.5%. The top four change over time (new cars and vehicle licensing fees appear in the early windows); health insurance was among them in 38 of the 47 windows.

## Last year's rise is a poor guide

Spearman rank correlation between consecutive 12-month rises, items with weight of 0.2% or more. 95% interval from 10,000 bootstrap resamples of items; p-value from 10,000 permutations.

| Periods | Items | Spearman | 95% interval | p |
|---|---:|---:|---:|---:|
| 2020 to 2021 | 104 | 0.05 | -0.16 to 0.26 | 0.590 |
| 2021 to 2022 | 103 | 0.17 | -0.05 to 0.39 | 0.089 |
| 2022 to 2023 | 105 | 0.11 | -0.11 to 0.32 | 0.262 |
| 2023 to 2024 | 112 | 0.05 | -0.18 to 0.29 | 0.606 |
| 2024 to 2025 | 109 | 0.22 | 0.01 to 0.42 | 0.023 |
| Nov/2024-Oct/2025 to Nov/2025-Oct/2026 | 111 | 0.25 | 0.03 to 0.46 | 0.008 |

## São Paulo, item by item

Food at home rose 22.1% in the São Paulo metropolitan area over 36 months, against 18.5% nationally. To compare like with like I paired the 98 sub-items with a weight of 0.2% or more in both baskets. On average São Paulo's rise was 1.2 points higher (bootstrap 95% interval 0.4 to 2.2; sign-flip test p = 0.005), but the median difference is only 0.3 points and São Paulo rose more in 55 of the 98 items, so a few items drive the mean.

## What the source does not tell you

IBGE publishes no sampling error for the IPCA. The 20.2% describes the whole basket in one period and has no confidence interval; the 13.4% to 26.7% range across windows is the variation I can measure. Weights start from the 2017-2018 household budget survey (POF) and move with relative prices. Table 7060 starts in Jan/2020. Using the starting weight is an approximation: all sub-items add up to 14.73 points for a 14.7% IPCA. The São Paulo metropolitan area is part of the national sample, so the paired test compares series that are not independent, and 134 sub-items are not in the São Paulo basket. Historical data analysis only, not investment or personal financial advice.

## Decisions along the way

I picked the same-month weight after testing both options: it rebuilds the headline index with a mean error of 0.003 points, against 0.021 with the previous month's weight. My first published version reported Spearman correlations without intervals or p-values; with intervals, four of the five calendar-year pairs include zero. The previous version also answered the opening question by comparing the 15 biggest risers with the 15 largest contributions of the same period; a review pointed out that the second list is picked by the outcome and always wins, so I rebuilt the comparison with lists that could be made beforehand.

I wanted a confidence interval for the 20.2% and dropped the idea. The 20.2% describes this basket in this period, with no sample of items behind it; resampling items would ask what the number would be with a different basket. The Spearman correlation and the São Paulo test also use every item that passes the cut, but they ask about a tendency (does a rise tend to repeat, do São Paulo prices tend to rise more), so there I treat the items as a sample from the process that generates price changes, and the bootstrap measures how the answer would move with other items of similar behavior. The weak spot of that premise: if related items move together (meats, fuels), they are not independent and the intervals come out too narrow. Resampling months for the 20.2% would break the 36-month sequence; the rolling windows show whether the number holds in other periods. For São Paulo I report both mean and median because they tell different stories.

## Next

Run the same analysis on the INPC (lower-income households' basket), schedule the script after each monthly IBGE release, and replace the starting-weight approximation with an exact month-by-month decomposition.

## Run it

```
python -m pip install pandas matplotlib
python -I analise.py
```

The queries need SQLite 3.35 or newer with the `LN` and `EXP` functions. SQLite ships inside Python; the script checks the version and those functions first and stops with a message if anything is missing. Tested with Python 3.12 and SQLite 3.49.

The first run downloads about 48 MB of JSON from the SIDRA API into `dados/` (not versioned) and writes `resultados/`, `graficos/` and `painel.html`.

## Source and license

Data: IBGE, [SIDRA table 7060](https://sidra.ibge.gov.br/tabela/7060), variables 63 (monthly change) and 66 (monthly weight), 457 categories, Brazil and São Paulo metropolitan area, Jan/2020 to Oct/2026. The table page names no license; as open data from the Brazilian federal executive branch it falls under [Decree 8,777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm), free reuse with credit to the source. Credit: IBGE, SIDRA, table 7060.

Code: [MIT license](LICENSE).
