# Methodology Notes

These are extra notes for polishing the report or turning it into a cleaner GitHub project.

## Final screen

```text
market_cap >= 10,000  # data is in millions, so this is $10B
sector != 'Health Care'
target_upside_pct >= 0.30
revenue_growth_yoy >= 0.20
operating_income_ex_other_op_income > 0
estimated_income > 0
estimated_forward_4q_income > 0
```

## Key derived variables

```text
target_upside_pct = target_price / stock_price_at_date - 1
actual_1y_return = stock_price_1y_later / stock_price_at_date - 1
operating_income_ex_other_op_income = operating_income - max(Other Revenues, 0)
```

## Why calendar quarters instead of fiscal quarter labels?

Fiscal-quarter labels do not align across companies. AAPL Q1 and GOOGL Q1 can refer to different real-world periods. For the basket test, stocks are grouped by actual `period_end` calendar quarter.

## Current strongest result

Real-calendar-quarter basket test:

- 279 stock-quarter rows
- 113 unique tickers
- 14 calendar-quarter baskets
- average unique stocks / quarter: 19.8
- average 1Y basket return: 53.5%
- SPY same-period average: 16.1%
- QQQ same-period average: 20.9%
- beat SPY quarters: 100.0%
- beat QQQ quarters: 71.4%

## Suggested phrasing to avoid overclaiming

Use:

- "historical basket test"
- "exploratory evidence"
- "screen appears to select strong baskets in this sample"
- "requires point-in-time validation"
- "not a finished trading strategy"

Avoid:

- "proves alpha"
- "guaranteed outperformance"
- "market-beating strategy"
- "free money"

## High-priority caveats

1. **Survivorship bias:** if the ticker universe uses current or recent S&P 500 constituents, historical results may be inflated.
2. **Look-ahead bias:** period-end financials may not have been known at period end. A stricter test should use report dates / filing dates.
3. **Estimate timing:** forward revenue / income estimates need point-in-time availability checks.
4. **Small sample:** 14 calendar-quarter baskets is interesting, not definitive.
5. **Sector regime:** tech and growth-heavy names helped a lot in some periods.

## Best visuals for report/video

1. `assets/00_summary_card.png`
2. `assets/01_quarterly_basket_vs_spy_qqq_line.png`
3. `assets/03_quarterly_excess_returns.png`
4. `assets/04_weak_market_highlight.png`
5. `assets/05_basket_size_and_return.png`

## Possible YouTube narrative

1. "I thought my stock screen might just be luck."
2. "Target upside alone was actually not that impressive."
3. "The screen got much stronger after adding revenue growth and profitability."
4. "The final screen beat SPY and QQQ in the historical basket test."
5. "But this is exploratory and has real limitations."
6. "The next step is point-in-time and live forward testing."
