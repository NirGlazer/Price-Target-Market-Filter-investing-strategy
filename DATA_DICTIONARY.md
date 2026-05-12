# Data Dictionary

This is a lightweight dictionary for the fields used in the report tables.

## Core identifiers

| Column | Meaning |
|---|---|
| `ticker` | Stock ticker |
| `company` | Company name |
| `sector` | S&P-style sector label |
| `period_end` | Actual quarter/reporting period end date |
| `signal_calendar_quarter` | Calendar quarter derived from `period_end` |

## Screen fields

| Column | Meaning |
|---|---|
| `market_cap` | Market capitalization, in millions of dollars in the source data |
| `target_price` | Modeled target price from the projection model |
| `stock_price_at_date` | Stock price at the period date used for the signal |
| `stock_price_1y_later` | Stock price roughly one year later |
| `target_upside_pct` | `target_price / stock_price_at_date - 1` |
| `revenue_growth_yoy` | Year-over-year quarterly revenue growth |
| `operating_income_ex_other_op_income` | Operating income adjusted by subtracting positive other operating revenue |
| `estimated_income` | Estimated income based on revenue estimate and margin assumptions |
| `estimated_forward_4q_income` | Forward four-quarter estimated income used in the target model |

## Return fields

| Column | Meaning |
|---|---|
| `actual_1y_return` | `stock_price_1y_later / stock_price_at_date - 1` |
| `basket_mean` | Equal-weight mean one-year return of screened stocks in a calendar quarter |
| `basket_median` | Median one-year return of screened stocks in a calendar quarter |
| `basket_win_rate` | Share of screened stocks with positive one-year return |
| `spy` | SPY one-year forward return over the same window |
| `qqq` | QQQ one-year forward return over the same window |
| `excess_spy` | `basket_mean - spy` |
| `excess_qqq` | `basket_mean - qqq` |

## Basket-size fields

| Column | Meaning |
|---|---|
| `picks` | Number of qualifying stock rows in the quarter |
| `unique_tickers` | Number of unique tickers in the quarter |
