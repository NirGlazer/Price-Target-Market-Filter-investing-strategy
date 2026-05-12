# High-Upside Revenue-Growth Stock Screen

This is an exploratory historical basket test of a simple large-cap stock screen:

```text
market cap >= $10B
exclude Healthcare / Pharma
target upside >= 30%
YoY revenue growth >= 20%
adjusted operating income > 0
estimated income > 0
estimated forward 4Q income > 0
```

The main question was whether this screen historically selected baskets of stocks that outperformed SPY and QQQ over the same forward one-year periods.

**Short answer:** in this dataset, yes — but this should be treated as exploratory, not investment advice.

![Summary](assets/00_summary_card.png)

## Main report

Read the full writeup here:

[`REPORT.md`](REPORT.md)

## Headline result

Using real calendar-quarter grouping, not fiscal-quarter labels:

| Metric | Basket | SPY | QQQ |
|---|---:|---:|---:|
| Average 1Y forward return | **53.5%** | 16.1% | 20.9% |
| Average excess return | — | **+37.3 pts** | **+32.6 pts** |
| Beat rate by quarter | — | **100.0%** | **71.4%** |
| Avg unique stocks / quarter | **19.8** | — | — |

## Key visuals

![Quarterly line chart](assets/01_quarterly_basket_vs_spy_qqq_line.png)

![Excess returns](assets/03_quarterly_excess_returns.png)

![Weak market highlight](assets/04_weak_market_highlight.png)

## Folder structure

```text
assets/         selected PNG charts for the report
data/           small CSV result tables used by the report
src_reference/  scripts used to generate the analysis/visuals
REPORT.md       main writeup
README.md       repo landing page
```

## Important limitations

This is not a finished trading strategy. Major limitations include:

- possible survivorship bias
- possible timing/look-ahead issues around when statements and estimates became available
- simplified target-price model
- small sample after filtering
- no transaction costs or taxes
- equal-weight portfolio assumption
- no live out-of-sample validation yet

The report is best read as an exploratory empirical writeup, not as proof that the screen will continue to outperform.

## Reproducibility

The copied scripts in `src_reference/` are the scripts used during the analysis pass. Paths may need adjustment if this folder is moved outside the original project directory.

The most relevant output table for the report is:

`data/report_quarterly_data.csv`
