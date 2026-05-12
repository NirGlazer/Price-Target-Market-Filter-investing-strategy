# A Simple High-Upside Revenue-Growth Stock Screen

**Nir Glazer**  
*Exploratory historical basket test using S&P 500 stocks*

> **Important note:** This is not financial advice, not a trading recommendation, and not a claim that this will keep working. This is a historical screen test I ran because I wanted to see whether a stock-picking rule I have used informally had any measurable support in the data.

---

## Abstract

This project tests a simple stock screening idea: among large profitable companies, do stocks with both high modeled upside and strong year-over-year revenue growth outperform broad market benchmarks?

The final screen I focus on is:

1. S&P 500 universe from the collected dataset
2. Market capitalization of at least $10B
3. Excluding Healthcare / Pharma
4. Positive adjusted operating income
5. Modeled target upside of at least 30%
6. Revenue growth of at least 20% year-over-year

The screen is tested historically by forming equal-weight baskets by real calendar quarter, holding each basket for one year, and comparing the forward one-year return to SPY and QQQ over the same periods.

The results were stronger than I expected. Across 14 real calendar-quarter baskets, the screened basket averaged a 53.5% one-year forward return, compared to 16.1% for SPY and 20.9% for QQQ over the same periods. The basket beat SPY in every quarter and beat QQQ in 71.4% of quarters.

I would not interpret this as a finished investing strategy. There are data limitations, possible survivorship bias, and the sample is not enormous. But as an exploratory screen test, it suggests that the combination of **profitability + revenue growth + valuation upside** may be much more informative than valuation upside alone.

---

## 1. Problem Background

The motivation for this project was pretty simple. I have used a rough stock-picking process for a few years that is based on looking for companies that appear undervalued relative to projected future revenue and operating income. The basic idea is not complicated: if a company is still growing revenue, is profitable, and looks cheap relative to a conservative target model, maybe the market is underpricing it.

At first, I expected the relationship to show up as something clean, like:

> higher projected upside → higher future return

But that is not really what happened. When I tested target upside by itself, the scatterplots and R² values were not very impressive. The relationship was noisy, and a simple linear regression did not explain much.

That was disappointing at first, because if a method has worked personally, the natural hope is that the data will show a clear line. But after digging into it more, I think the better interpretation is that the edge is not just the target model. The target model by itself is too blunt. The real signal seems to come from using it as one filter inside a broader fundamental screen.

The screen started looking much better once I added revenue growth and profitability. That also makes more intuitive sense. A stock that is “cheap” but not growing can be cheap for a reason. A stock that is cheap relative to modeled forward income, still profitable, and growing revenue quickly is a more interesting situation.

---

## 2. Why I Exclude Healthcare and Pharma

I exclude Healthcare and Pharma from the main screen intentionally.

This is not because Healthcare is a bad sector. It is because the type of risk is different from what I am trying to model. A lot of Healthcare and Pharma stocks can be driven by things that do not behave like normal business fundamentals:

- one drug trial succeeding or failing
- FDA decisions
- patent cliffs
- reimbursement rules
- a single regulation or legal decision
- binary clinical outcomes that can make or break the stock

That is not the type of setup I am trying to analyze here. I am trying to test a fundamentals-based screen where revenue growth, operating income, valuation, and business momentum are the main drivers. Healthcare often requires a different research process, and I do not want a screen like this to accidentally say “this stock is cheap” when the real question is whether a trial result or regulation will destroy the thesis.

So for this analysis, I exclude Healthcare / Pharma and focus on companies where the fundamentals are more directly interpretable.

---

## 3. Data

The analysis uses a historical dataset built from S&P 500 companies. The dataset includes quarterly financial data, market capitalization, stock prices at quarter-end, one-year-later stock prices, modeled target prices, revenue growth, forward PE, current PE, and sector labels.

The main data fields used in the final screen are:

- `ticker`
- `company`
- `sector`
- `period_end`
- `market_cap`
- `stock_price_at_date`
- `stock_price_1y_later`
- `target_price`
- `target_upside_pct`
- `revenue_growth_yoy`
- `operating_income_ex_other_op_income`
- `estimated_income`
- `estimated_forward_4q_income`
- SPY and QQQ forward one-year returns over the same window

Revenue growth is **year-over-year**, not quarter-over-quarter. Specifically, the filter `revenue_growth_yoy >= 0.20` means the company’s quarterly revenue is at least 20% higher than the same quarter one year earlier.

### Adjusted operating income

For the profitability check, I use an adjusted operating income measure:

```text
adjusted operating income = operating income - max(other operating revenue, 0)
```

The reason is that some companies can show positive operating income because of one-off “other” operating income. In actual investing, I generally care more about the core business being profitable. For most companies this adjustment does not change much, but it prevents a few edge cases from sneaking into the screen.

### Price Target Calculation

```text
Price Target = ((Adjusted Estimated 4Q Forward Income)*25 + Net Cash)/(Shares outstanding)
```
I decided to use real wall street estimates becuase that is how I've been doing it for the past few years. I cannot use actual future revenues and incomes because that is too much forward looking data, and is unusable for me in real life. My 25 multiplier is the rough average of the S&P500 historical PE ratio. 


---

## 4. Screen Definition

The main screen is:

```text
market_cap >= $10B
sector != Healthcare
target_upside_pct >= 30%
revenue_growth_yoy >= 20%
adjusted operating income > 0
estimated income > 0
estimated forward 4Q income > 0
```

Where:

```text
target_upside_pct = target_price / stock_price_at_date - 1
actual_1y_return = stock_price_1y_later / stock_price_at_date - 1
```

This is not meant to be a high-frequency strategy. It is more like a quarterly rebalance screen. At each real calendar quarter, the qualifying stocks are put into an equal-weight basket and held for one year.

---

## 5. Methodology

The methodology is intentionally straightforward:

1. Start with the S&P 500 historical stock dataset.
2. Compute the modeled target upside for each stock-quarter.
3. Apply the final screen.
4. Group qualifying stocks by their actual calendar quarter, based on `period_end`.
5. For each quarter, compute the equal-weight average one-year forward return of the basket.
6. Compare that basket return to SPY and QQQ over the same forward one-year period.

One important detail is that I group by **real calendar quarter**, not by the company’s fiscal-quarter label. This matters because fiscal quarters are not aligned across companies. Apple’s fiscal Q1 and Google’s fiscal Q1 do not necessarily refer to the same real-world period. Grouping by actual period-end dates avoids mixing together stocks from different real market windows.

So the relevant unit is:

> “What stocks passed the screen in this real calendar quarter, and how did that equal-weight basket perform over the next year?”

---

## 6. Main Results

The final screen produced:

- 279 stock-quarter rows
- 113 unique tickers
- 14 real calendar-quarter baskets
- 19.8 average unique stocks per quarter
- 15 median unique stocks per quarter

### Headline results

| Metric | Basket | SPY | QQQ |
|---|---:|---:|---:|
| Average 1Y forward return | **53.5%** | 16.1% | 20.9% |
| Median quarter return | **46.2%** | 17.5% | 25.0% |
| Average excess return | — | **+37.3 pts** | **+32.6 pts** |
| Beat rate by quarter | — | **100.0%** | **71.4%** |

The main thing I take from this is not that every stock in the basket works. They definitely do not. The point is that the basket performs well on average. That matters because this is how I would actually think about using the screen: not as a guarantee for any single stock, but as a way to generate a basket of candidates with favorable expected return.

![Summary card](assets/00_summary_card.png)

---

## 7. Quarter-by-Quarter Performance

The chart below shows the screened basket, SPY, and QQQ for each real calendar-quarter basket. Each point is the one-year forward return from that quarter.

![Quarterly basket vs SPY and QQQ](assets/01_quarterly_basket_vs_spy_qqq_line.png)

A few things stand out:

1. The basket was positive in every real calendar quarter in this sample.
2. It beat SPY in every quarter.
3. It beat QQQ in most quarters, but not all of them.
4. QQQ was hard to beat in some 2022–2023 windows because large-cap tech rebounded very strongly.

The grouped bar version shows the same result in a slightly more direct way.

![Grouped bar returns](assets/02_quarterly_grouped_bar_returns.png)

---

## 8. Excess Returns

Looking at excess returns makes the comparison clearer. The screen’s average excess return was:

- +37.3 percentage points vs SPY
- +32.6 percentage points vs QQQ

![Excess returns](assets/03_quarterly_excess_returns.png)

This is where the screen looks most interesting. The rule is not just finding stocks that go up in a bull market. It also appears to be identifying a basket that outperformed the benchmark over the same forward windows.

---

## 9. Weak Market Windows

One question I cared about was whether the screen only works when the whole market is doing well. To test that, I looked at periods where SPY or QQQ had weak forward one-year returns.

When SPY and QQQ were negative over the same forward year, the basket still averaged a positive return. When SPY or QQQ were under 10%, the basket also held up well.

![Weak market highlight](assets/04_weak_market_highlight.png)

This is one of the more encouraging results. A strategy that only outperforms in strong bull markets is less interesting. In this sample, the screen seems to have done particularly well in weak benchmark windows.

That said, the number of weak market windows is not huge, so I would not overstate this. It is evidence, not proof.

---

## 10. Basket Size

The screen is selective, but not so selective that it becomes useless. On average, it produced about 20 qualifying stocks per real calendar quarter.

![Basket size and return](assets/05_basket_size_and_return.png)

This matters because if a screen only gives one or two names, the results can be dominated by luck. A basket of around 15–20 stocks per quarter is still concentrated, but it is at least a real basket rather than a single-stock bet.

---

## 11. Basket vs QQQ Scatter

This chart compares each quarter’s basket return to QQQ’s return over the same forward year. The dotted line is the 1:1 line. Points above the line are quarters where the basket beat QQQ.

![Basket vs QQQ scatter](assets/06_basket_vs_qqq_scatter.png)

The basket does not beat QQQ every time, but it is above the line in most quarters. It also shows that some of the strongest basket returns happened in periods where QQQ was not especially strong.

---

## 12. What Did Not Work As Well

The most important negative finding was that **target upside alone was not enough**.

A screen based only on target upside of at least 30% produced many more stocks, but the performance was not nearly as compelling. It did not meaningfully beat QQQ in the same way.

That makes sense. A stock can look cheap for bad reasons. The revenue growth filter seems to remove many of those weaker cases. In other words, the screen is not simply “buy cheap stocks.” It is closer to:

> buy profitable large-cap companies that are still growing quickly and look cheap relative to modeled forward operating income.

That is a much better story.

---

## 13. Interpretation

My interpretation is that the screen works because it combines three things:

1. **Quality / survival filter**: profitable companies with market cap above $10B
2. **Growth filter**: revenue growth of at least 20% year-over-year
3. **Valuation filter**: target upside of at least 30%

The growth filter is probably doing a lot of work. It helps separate companies that are cheap because the business is deteriorating from companies that are cheap despite still growing.

The valuation target is still useful, but not as a precise prediction. It should not be interpreted as:

> a 50% target upside means the stock should return 50%

That is too literal. The better interpretation is:

> the target model helps identify stocks where the market price may be low relative to future business scale.

The screen seems to work better as a basket selection tool than as a single-stock return predictor.

---

## 14. Limitations

This analysis has several important limitations.

### 1. Survivorship bias

The dataset is based on an S&P 500 universe from the collected data. If the historical universe does not perfectly represent the S&P 500 membership at each point in time, then survivorship bias may be present. This can make historical performance look better than it would have been in real time.

### 2. Data availability and timing

The analysis uses quarter-end financial and price data. In a real trading process, financial statements and estimates are not always available exactly on the period-end date. A stricter version should use report dates or filing dates to avoid look-ahead bias.

### 3. Target model simplicity

The target price model is simplified and based on projected forward operating income and valuation multiples. It is not a full discounted cash flow model. That is partly the point — I wanted to test a simple screen — but it means the target should not be treated as a precise fair value estimate.

### 4. Small sample after filtering

The final screen has 279 rows and 14 calendar-quarter baskets. That is enough to be interesting, but not enough to claim the strategy is proven.

### 5. Equal-weight assumption

The analysis assumes equal-weight baskets. Real portfolios may not be equal-weighted, and transaction costs, taxes, liquidity, and position sizing are not modeled here.

### 6. Sector effects

Technology contributed strongly to the results. The screen is not limited to technology, but tech was clearly important in some periods. This could be a feature or a risk depending on the market regime.

---

## 15. Conclusion

This project started with a simple question: does my high-upside stock screen actually show anything in historical data, or was I just getting lucky?

The answer seems to be somewhere in the middle, but more encouraging than I expected.

Target upside by itself was not a strong enough signal. The relationship between projected upside and future return was noisy and did not produce a clean linear fit. But once I added profitability and revenue growth, the screen became much more compelling.

The final screen — large profitable non-healthcare companies with at least 30% modeled upside and at least 20% year-over-year revenue growth — produced strong historical basket returns compared with SPY and QQQ over the same forward one-year periods.

I would not call this a finished trading strategy. It needs more validation, cleaner point-in-time data, and live forward testing. But as a first empirical pass, the results are interesting enough to justify further work.

The main takeaway is:

> The edge does not appear to be “target upside predicts returns perfectly.” The edge appears to be that target upside becomes useful when combined with real revenue growth and basic profitability screens.

That is a much more believable finding, and honestly a more useful one.

---

## Future Work

The next steps I would want to test are:

1. Use true point-in-time S&P 500 membership.
2. Use filing/report dates instead of period-end dates.
3. Test quarterly rebalancing with overlapping portfolios.
4. Add transaction costs and slippage.
5. Compare equal-weight vs conviction-weighted portfolios.
6. Run the same screen on out-of-sample future data.
7. Test whether excluding Energy improves stability.
8. Test whether a gross margin or operating margin floor improves results.
9. Build a live version of the screener using current prices and current analyst estimates.

The most important future test is live forward testing. Historical backtests can look good for accidental reasons. A live tracker would be the best way to see whether the screen continues to identify useful candidates going forward.
