# Coffee rose 56.1% in three years. Health insurance rose 21.9% and weighed more on the budget

[Português](README.md) | English

From Nov/2023 to Oct/2026, Brazil's consumer price index (IPCA) rose 14.7%. A fifth of that, 20.2%, came from just four items: health insurance, gasoline, residential electricity and eating out. None of them is among the 15 biggest price increases. They matter because they take a large share of the budget.

Ground coffee shows the contrast: up 56.1% over 36 months, but only 0.38% of the basket at the start. Health insurance rose 21.9% with a 3.9% weight and contributed 0.86 points to the IPCA, more than any other item.

The [dashboard](https://carvalhoo3.github.io/inflacao-por-item-ipca/painel.html) (in Portuguese) has the full table of 377 sub-items, Brazil and the São Paulo metropolitan area, Jan/2020 to Oct/2026.

![Items that weighed most on 36-month inflation](graficos/contribuicoes_36m.png)

## More findings

Food at home rose 18.5% in Brazil and 22.1% in the São Paulo metropolitan area over the same 36 months, above the headline index.

Last year's increase says little about next year's. The Spearman rank correlation between consecutive 12-month periods was 0.25 in the latest pair (111 items; bootstrap 95% interval 0.03 to 0.46; permutation p = 0.008, 10,000 draws each), and between 0.05 and 0.22 in the calendar-year pairs from 2020 to 2025, with only 1 of 5 pairs below p = 0.05. Coffee rose 48.1% from Nov/2024 to Oct/2025 and fell 18.4% in the next 12 months.

## How it was reported

Source: IBGE, SIDRA [table 7060](https://sidra.ibge.gov.br/tabela/7060), monthly change and monthly weight of all 457 IPCA categories, via the public SIDRA API. License: open federal data, free to reuse with attribution under [Decree 8,777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm). Credit: IBGE, SIDRA, table 7060.

`analise.py` checks for missing months, duplicates and that sub-item weights add up to 100% each month, loads everything into SQLite and runs the commented queries in [`sql/`](sql/). Cumulative change uses `EXP(SUM(LN(1 + x)))`; contributions are ranked with a CTE, `ROW_NUMBER` and a running `SUM ... OVER`. Summing all sub-items gives 14.73 points for a 14.7% IPCA over 36 months.

## Limits

The São Paulo figures cover the whole metropolitan area; Campinas has no IPCA of its own. 134 sub-items are not in the São Paulo basket. Rankings only include sub-items with a weight of 0.2% or more. The persistence test measures association, with no explanation of why. Historical data analysis only, not investment or personal financial advice.

## Reproduce

```
python -m pip install pandas matplotlib
python -I analise.py
```

The script downloads the data on the first run and writes `resultados/`, `graficos/` and `painel.html`.
