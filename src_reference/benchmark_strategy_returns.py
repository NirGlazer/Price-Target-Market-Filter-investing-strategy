#!/usr/bin/env python3
"""Compare screened equal-weight projection strategies to SPY/QQQ same-date 1Y returns."""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import yfinance as yf

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'metadata'/'analysis'/'benchmark_comparison'
FWD=ROOT/'metadata'/'analysis'/'forward_pe_growth'/'all_positive_target_with_pe_growth_fields.csv'


def download_prices(tickers, start, end):
    data=yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False, threads=True)
    if isinstance(data.columns, pd.MultiIndex):
        px=data['Close'].copy()
    else:
        px=data[['Close']].rename(columns={'Close':tickers[0]})
    px=px.dropna(how='all')
    return px


def price_on_or_after(px, date, ticker, max_days=7):
    if ticker not in px.columns: return np.nan
    s=px[ticker].dropna()
    if s.empty: return np.nan
    date=pd.Timestamp(date)
    loc=s.index.searchsorted(date)
    if loc>=len(s): return np.nan
    idx=s.index[loc]
    if (idx-date).days>max_days: return np.nan
    return float(s.iloc[loc])


def add_benchmarks(df):
    dates=pd.to_datetime(df.period_end)
    start=(dates.min()-pd.Timedelta(days=10)).strftime('%Y-%m-%d')
    end=(dates.max()+pd.DateOffset(years=1)+pd.Timedelta(days=14)).strftime('%Y-%m-%d')
    px=download_prices(['SPY','QQQ'],start,end)
    out=[]
    for _,r in df.iterrows():
        d=pd.Timestamp(r.period_end)
        d1=d+pd.DateOffset(years=1)
        row={}
        for t in ['SPY','QQQ']:
            p0=price_on_or_after(px,d,t); p1=price_on_or_after(px,d1,t)
            row[f'{t.lower()}_1y_return']=p1/p0-1 if p0 and p1 else np.nan
        out.append(row)
    return pd.concat([df.reset_index(drop=True),pd.DataFrame(out)],axis=1)


def screen_defs(df):
    base=df[df.profitable & df.cap_10b & df.ex_healthcare].copy()
    return {
        'base_profitable_10b_exHC': base,
        'base_target30': base[base.target_upside_pct>=.30],
        'base_rev20': base[base.revenue_growth_yoy>=.20],
        'base_target30_rev20': base[(base.target_upside_pct>=.30)&(base.revenue_growth_yoy>=.20)],
        'forward_pe_exact': base[(base.target_upside_pct>.20)&(base.revenue_growth_yoy>=.20)&(base.forward_pe>0)&(base.forward_pe<12)&(base.pe_ratio>0)&(base.pe_expansion_ratio>=1.5)],
        'target30_rev20_fpe30_peexp1': base[(base.target_upside_pct>=.30)&(base.revenue_growth_yoy>=.20)&(base.forward_pe>0)&(base.forward_pe<=30)&(base.pe_ratio>0)&(base.pe_expansion_ratio>=1.0)],
        'target30_rev20_fpe30_peexp1_exTech': base[(base.target_upside_pct>=.30)&(base.revenue_growth_yoy>=.20)&(base.forward_pe>0)&(base.forward_pe<=30)&(base.pe_ratio>0)&(base.pe_expansion_ratio>=1.0)&(base.sector!='Information Technology')],
    }


def summarize_equal_weight(name,g):
    # row-level = equal weight every signal row. quarter-level = equal weight candidates per quarter, then average quarters.
    q=g.dropna(subset=['actual_return_1y_pct','spy_1y_return','qqq_1y_return']).copy()
    if q.empty:
        return {'strategy':name,'rows':0}
    byq=q.groupby('period_end').agg(
        picks=('ticker','nunique'), rows=('ticker','size'),
        strategy_mean=('actual_return_1y_pct','mean'), strategy_median=('actual_return_1y_pct','median'),
        spy=('spy_1y_return','mean'), qqq=('qqq_1y_return','mean'),
        win_rate=('actual_return_1y_pct',lambda s:(s>0).mean()),
        beat_spy_rate=('actual_return_1y_pct',lambda s: np.nan),
    ).reset_index()
    # benchmark same per quarter, use first in period.
    byq['spy']=q.groupby('period_end')['spy_1y_return'].first().values
    byq['qqq']=q.groupby('period_end')['qqq_1y_return'].first().values
    byq['excess_spy']=byq.strategy_mean-byq.spy
    byq['excess_qqq']=byq.strategy_mean-byq.qqq
    byq_path=OUT/f'{name}_quarterly_returns.csv'
    byq.to_csv(byq_path,index=False)
    return {
        'strategy':name,'rows':len(q),'tickers':q.ticker.nunique(),'quarters':byq.period_end.nunique(),
        'avg_picks_per_quarter':byq.picks.mean(),'median_picks_per_quarter':byq.picks.median(),
        'row_mean_return':q.actual_return_1y_pct.mean(),'row_median_return':q.actual_return_1y_pct.median(),
        'quarter_equal_mean_return':byq.strategy_mean.mean(),'quarter_equal_median_return':byq.strategy_mean.median(),
        'spy_same_quarters_mean':byq.spy.mean(),'qqq_same_quarters_mean':byq.qqq.mean(),
        'excess_vs_spy_mean':byq.excess_spy.mean(),'excess_vs_qqq_mean':byq.excess_qqq.mean(),
        'quarters_beat_spy_rate':(byq.excess_spy>0).mean(),'quarters_beat_qqq_rate':(byq.excess_qqq>0).mean(),
        'row_win_rate':(q.actual_return_1y_pct>0).mean(),
        'byq_file':str(byq_path.relative_to(ROOT)),
    }


def plot_summary(summary):
    s=summary.copy()
    fig,ax=plt.subplots(figsize=(13,6))
    x=np.arange(len(s)); w=.25
    ax.bar(x-w,s.quarter_equal_mean_return,width=w,label='Screen avg 1Y return')
    ax.bar(x,s.spy_same_quarters_mean,width=w,label='SPY same quarters')
    ax.bar(x+w,s.qqq_same_quarters_mean,width=w,label='QQQ same quarters')
    ax.set_xticks(x); ax.set_xticklabels(s.strategy,rotation=35,ha='right')
    ax.set_ylabel('Average quarter equal-weight 1Y return')
    ax.set_title('Strategy screens vs SPY/QQQ over same signal dates')
    ax.axhline(0,color='gray',lw=1); ax.grid(alpha=.2,axis='y'); ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(OUT/'strategy_vs_benchmarks_summary.png',dpi=180); plt.close(fig)

    fig,ax=plt.subplots(figsize=(13,6))
    ax.bar(x-w/2,s.excess_vs_spy_mean,width=w,label='Excess vs SPY')
    ax.bar(x+w/2,s.excess_vs_qqq_mean,width=w,label='Excess vs QQQ')
    ax.set_xticks(x); ax.set_xticklabels(s.strategy,rotation=35,ha='right')
    ax.set_ylabel('Average excess 1Y return')
    ax.set_title('Average excess returns by strategy screen')
    ax.axhline(0,color='gray',lw=1); ax.grid(alpha=.2,axis='y'); ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(OUT/'strategy_excess_returns_summary.png',dpi=180); plt.close(fig)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(FWD)
    df=add_benchmarks(df)
    df.to_csv(OUT/'all_positive_target_with_benchmarks.csv',index=False)
    rows=[]
    for name,g in screen_defs(df).items():
        g.to_csv(OUT/f'{name}_rows.csv',index=False)
        rows.append(summarize_equal_weight(name,g))
    summary=pd.DataFrame(rows)
    summary.to_csv(OUT/'strategy_benchmark_summary.csv',index=False)
    plot_summary(summary)
    md=['# Benchmark comparison','', 'Returns are 1-year forward from each signal quarter. Strategy return is equal-weight across selected stocks per quarter, then averaged across quarters; this avoids quarters with more candidates dominating the result.','']
    for _,r in summary.iterrows():
        md.append(f"- {r.strategy}: rows {int(r.rows):,}, tickers {int(r.tickers):,}, quarters {int(r.quarters):,}, avg picks/q {r.avg_picks_per_quarter:.1f}; strategy {r.quarter_equal_mean_return:.1%}, SPY {r.spy_same_quarters_mean:.1%}, QQQ {r.qqq_same_quarters_mean:.1%}; excess SPY {r.excess_vs_spy_mean:.1%}, excess QQQ {r.excess_vs_qqq_mean:.1%}; beat SPY quarters {r.quarters_beat_spy_rate:.1%}, beat QQQ quarters {r.quarters_beat_qqq_rate:.1%}")
    (OUT/'README_benchmark_comparison.md').write_text('\n'.join(md)+'\n')
    print(f'outdir={OUT}')
    print(summary.to_string(index=False))

if __name__=='__main__': main()
