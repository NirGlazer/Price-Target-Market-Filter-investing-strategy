#!/usr/bin/env python3
"""Broad exploratory filter search with adjusted operating income and benchmarked basket returns."""
from __future__ import annotations
from pathlib import Path
import itertools, math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'metadata'/'analysis'/'deep_strategy_research'
FWD=ROOT/'metadata'/'analysis'/'benchmark_comparison'/'all_positive_target_with_benchmarks.csv'
SA=ROOT/'data'/'processed'/'stockanalysis_SPY_quarterly_all.csv'

CANDIDATE_FEATURES=[
 'Gross Margin','Operating Margin','Profit Margin','Free Cash Flow Margin','Return on Equity (ROE)','Return on Invested Capital (ROIC)',
 'Debt / Equity Ratio','Net Debt / EBITDA','Current Ratio','Asset Turnover','Revenue Growth (YoY)','EPS Growth','Free Cash Flow Growth',
 'PE Ratio','Forward PE','PEG Ratio','Price to Sales Ratio','Price to Free Cash Flow','EV/EBITDA','Earnings Yield','Dividend Yield',
 'Other Operating Expenses','Other Revenues','Other Non-Operating Income (Expense)','Net Income Growth','Market Cap Growth','Cash Growth'
]

def load():
    df=pd.read_csv(FWD)
    # Add additional StockAnalysis features + adjusted op income. Merge by source ticker/fq/period.
    with open(SA, newline='') as f:
        import csv; cols=next(csv.reader(f))
    use=set(['source_ticker','ticker','fiscal_quarter','period_end','Operating Income','operating_income','Other Operating Expenses','Other Revenues']+CANDIDATE_FEATURES)
    sa=pd.read_csv(SA,usecols=lambda c:c in use)
    sa['merge_ticker']=sa.get('source_ticker',sa.get('ticker')).fillna(sa.get('ticker'))
    keep=['merge_ticker','fiscal_quarter','period_end']+[c for c in sa.columns if c not in ['source_ticker','ticker','merge_ticker','fiscal_quarter','period_end']]
    sa=sa[keep]
    df=df.merge(sa,left_on=['ticker','fiscal_quarter','period_end'],right_on=['merge_ticker','fiscal_quarter','period_end'],how='left',suffixes=('','_sa'))
    # Prefer original operating_income, subtract 'Other Revenues' if present (positive one-off other operating revenue), and add Other Operating Expenses back if negative/expense column is separate? 
    # Conservative definition: operating income excluding other operating revenue = operating_income - max(Other Revenues,0). If Other Operating Expenses is positive expense, do not add it back.
    other_rev=df['Other Revenues'] if 'Other Revenues' in df else 0
    df['operating_income_ex_other_op_income']=df['operating_income']-pd.Series(other_rev,index=df.index).fillna(0).clip(lower=0)
    df['profitable_adj']= (df.operating_income_ex_other_op_income>0) & (df.estimated_income>0) & (df.estimated_forward_4q_income>0)
    df['base_adj']=df.profitable_adj & (df.market_cap>=10_000) & (df.sector!='Health Care')
    return df

def basket_summary(name,g):
    q=g.dropna(subset=['actual_return_1y_pct','spy_1y_return','qqq_1y_return']).copy()
    if q.empty: return None
    q['calendar_month']=pd.to_datetime(q.period_end).dt.to_period('M').astype(str)
    q['calendar_quarter']=pd.to_datetime(q.period_end).dt.to_period('Q').astype(str)
    bym=q.groupby('calendar_month').agg(picks=('ticker','size'),unique_tickers=('ticker','nunique'),strategy=('actual_return_1y_pct','mean'),spy=('spy_1y_return','mean'),qqq=('qqq_1y_return','mean')).reset_index()
    byq=q.groupby('calendar_quarter').agg(picks=('ticker','size'),unique_tickers=('ticker','nunique'),strategy=('actual_return_1y_pct','mean'),spy=('spy_1y_return','mean'),qqq=('qqq_1y_return','mean')).reset_index()
    bym['excess_spy']=bym.strategy-bym.spy; bym['excess_qqq']=bym.strategy-bym.qqq
    byq['excess_spy']=byq.strategy-byq.spy; byq['excess_qqq']=byq.strategy-byq.qqq
    x=q.target_upside_pct.replace([np.inf,-np.inf],np.nan); y=q.actual_return_1y_pct.replace([np.inf,-np.inf],np.nan)
    d=pd.concat([x,y],axis=1).dropna()
    spear=d.iloc[:,0].corr(d.iloc[:,1],method='spearman') if len(d)>5 else np.nan
    return dict(strategy=name,rows=len(q),tickers=q.ticker.nunique(),months=bym.calendar_month.nunique(),quarters=byq.calendar_quarter.nunique(),
        avg_picks_per_month=bym.picks.mean(),median_picks_per_month=bym.picks.median(),avg_unique_tickers_per_month=bym.unique_tickers.mean(),median_unique_tickers_per_month=bym.unique_tickers.median(),
        avg_picks_per_quarter=byq.picks.mean(),median_picks_per_quarter=byq.picks.median(),
        row_mean=q.actual_return_1y_pct.mean(),row_median=q.actual_return_1y_pct.median(),row_win=(q.actual_return_1y_pct>0).mean(),
        month_mean=bym.strategy.mean(),month_median=bym.strategy.median(),quarter_mean=byq.strategy.mean(),quarter_median=byq.strategy.median(),
        spy_month_mean=bym.spy.mean(),qqq_month_mean=bym.qqq.mean(),excess_spy_month=bym.excess_spy.mean(),excess_qqq_month=bym.excess_qqq.mean(),
        beat_spy_month=(bym.excess_spy>0).mean(),beat_qqq_month=(bym.excess_qqq>0).mean(),
        spy_quarter_mean=byq.spy.mean(),qqq_quarter_mean=byq.qqq.mean(),excess_spy_quarter=byq.excess_spy.mean(),excess_qqq_quarter=byq.excess_qqq.mean(),
        spearman=spear)

def add_filter(df, feature, op, val):
    if feature not in df.columns: return pd.Series(False,index=df.index)
    s=df[feature]
    if op=='>=': return s>=val
    if op=='<=': return s<=val
    if op=='>': return s>val
    if op=='<': return s<val
    raise ValueError(op)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    df=load()
    df.to_csv(OUT/'all_rows_with_adjusted_operating_income_and_features.csv',index=False)
    base=df[df.base_adj].copy()
    base.to_csv(OUT/'base_adjusted_profitable_10b_ex_healthcare.csv',index=False)
    # Hand-built named screens
    screens={
        'base_adj_profitable_10B_exHC':base,
        'target30':base[base.target_upside_pct>=.30],
        'rev20':base[base.revenue_growth_yoy>=.20],
        'target30_rev20':base[(base.target_upside_pct>=.30)&(base.revenue_growth_yoy>=.20)],
        'target30_rev20_fpe30_peexp1':base[(base.target_upside_pct>=.30)&(base.revenue_growth_yoy>=.20)&(base.forward_pe>0)&(base.forward_pe<=30)&(base.pe_ratio>0)&(base.pe_expansion_ratio>=1.0)],
        'target30_rev20_fpe30_peexp1_nonTechOnlyExcludedNo':base[(base.target_upside_pct>=.30)&(base.revenue_growth_yoy>=.20)&(base.forward_pe>0)&(base.forward_pe<=30)&(base.pe_ratio>0)&(base.pe_expansion_ratio>=1.0)],
        'target30_rev20_opmargin10':base[(base.target_upside_pct>=.30)&(base.revenue_growth_yoy>=.20)&(base.get('Operating Margin',np.nan)>=.10)],
        'target30_rev20_grossmargin30':base[(base.target_upside_pct>=.30)&(base.revenue_growth_yoy>=.20)&(base.get('Gross Margin',np.nan)>=.30)],
        'target30_rev20_ps10':base[(base.target_upside_pct>=.30)&(base.revenue_growth_yoy>=.20)&(base.get('Price to Sales Ratio',np.nan)<=10)&(base.get('Price to Sales Ratio',np.nan)>0)],
        'target30_rev20_fcf_growth_pos':base[(base.target_upside_pct>=.30)&(base.revenue_growth_yoy>=.20)&(base.get('Free Cash Flow Growth',np.nan)>0)],
        'target30_rev20_roe10':base[(base.target_upside_pct>=.30)&(base.revenue_growth_yoy>=.20)&(base.get('Return on Equity (ROE)',np.nan)>=.10)],
    }
    summaries=[]
    for name,g in screens.items():
        sm=basket_summary(name,g)
        if sm: summaries.append(sm); g.to_csv(OUT/f'{name}_rows.csv',index=False)
    summary=pd.DataFrame(summaries).sort_values('excess_qqq_month',ascending=False)
    summary.to_csv(OUT/'named_screen_benchmark_summary.csv',index=False)

    # broad grid: target/rev/forward PE/PE expansion/sector/cap + optional quality filters
    rows=[]
    base_filters=[]
    for target,rev,fpe,peexp,cap in itertools.product([.2,.3,.4,.5,.75,1.0], [.1,.2,.3,.4,.5], [12,15,20,30,50,999], [1.0,1.25,1.5,2.0], [10_000,50_000,100_000]):
        mask=(base.target_upside_pct>=target)&(base.revenue_growth_yoy>=rev)&(base.forward_pe>0)&(base.forward_pe<=fpe)&(base.pe_ratio>0)&(base.pe_expansion_ratio>=peexp)&(base.market_cap>=cap)
        base_filters.append((f'target>={target:.0%},rev>={rev:.0%},fpe<={fpe},peexp>={peexp},cap>={cap/1000:.0f}B',mask))
    optional=[('none',pd.Series(True,index=base.index))]
    for feat,op,vals in [
        ('Operating Margin','>=',[.05,.10,.15,.20]),('Gross Margin','>=',[.20,.30,.40,.50]),('Price to Sales Ratio','<=',[3,5,8,10,15]),
        ('Return on Equity (ROE)','>=',[.05,.10,.15,.20]),('Free Cash Flow Growth','>=',[0,.1,.2]),('Debt / Equity Ratio','<=',[1,2,3]),
        ('Market Cap Growth','>=',[0,.1,.2]),('EPS Growth','>=',[0,.1,.2]),
    ]:
        if feat in base.columns:
            for v in vals: optional.append((f'{feat}{op}{v}',add_filter(base,feat,op,v)))
    for desc,mask in base_filters:
        for optdesc,optmask in optional:
            g=base[mask&optmask]
            if len(g)<30 or g.ticker.nunique()<10: continue
            sm=basket_summary(desc+';'+optdesc,g)
            if not sm: continue
            # score favors benchmark excess, monthly win, enough breadth, but not solely tiny moonshots
            sm['filter_desc']=desc; sm['optional_filter']=optdesc
            sm['score']=sm['excess_qqq_month']*.40 + sm['excess_spy_month']*.25 + sm['beat_qqq_month']*.15 + min(sm['avg_unique_tickers_per_month']/8,1)*.10 + min(sm['months']/12,1)*.10
            rows.append(sm)
    grid=pd.DataFrame(rows).sort_values(['score','excess_qqq_month','avg_unique_tickers_per_month'],ascending=False)
    grid.to_csv(OUT/'broad_filter_search_ranked.csv',index=False)

    # sector-level baseline for target30_rev20
    sec=[]
    sbase=screens['target30_rev20']
    for sector,g in sbase.groupby('sector'):
        sm=basket_summary(sector,g)
        if sm and sm['rows']>=10: sm['sector']=sector; sec.append(sm)
    pd.DataFrame(sec).sort_values('excess_qqq_month',ascending=False).to_csv(OUT/'target30_rev20_sector_benchmark_summary.csv',index=False)

    # Charts
    topnamed=summary.head(10).copy()
    fig,ax=plt.subplots(figsize=(13,6)); x=np.arange(len(topnamed)); w=.25
    ax.bar(x-w,topnamed.month_mean,w,label='Screen')
    ax.bar(x,topnamed.spy_month_mean,w,label='SPY')
    ax.bar(x+w,topnamed.qqq_month_mean,w,label='QQQ')
    ax.set_xticks(x); ax.set_xticklabels(topnamed.strategy,rotation=35,ha='right'); ax.set_ylabel('Avg monthly-basket 1Y return')
    ax.set_title('Named screens vs SPY/QQQ'); ax.grid(alpha=.2,axis='y'); ax.legend(frameon=False); fig.tight_layout(); fig.savefig(OUT/'named_screens_vs_benchmarks.png',dpi=180); plt.close(fig)

    # Top screen cumulative-ish quarter excess bar
    if not grid.empty:
        # save rows for top 5 filters by reconstructing approximate? just export top list and chart top 15 excess
        top=grid.head(15).copy()
        fig,ax=plt.subplots(figsize=(13,7)); y=np.arange(len(top))
        ax.barh(y,top.excess_qqq_month,label='Excess vs QQQ')
        ax.barh(y,top.excess_spy_month,alpha=.55,label='Excess vs SPY')
        labels=[(r.filter_desc+'; '+r.optional_filter)[:85] for _,r in top.iterrows()]
        ax.set_yticks(y); ax.set_yticklabels(labels,fontsize=7); ax.invert_yaxis(); ax.set_xlabel('Average excess 1Y return'); ax.set_title('Top broad filter candidates'); ax.legend(frameon=False); ax.grid(alpha=.2,axis='x'); fig.tight_layout(); fig.savefig(OUT/'top_filter_candidates_excess_returns.png',dpi=180); plt.close(fig)

    md=['# Deep strategy research','', 'Operating income adjusted by subtracting positive `Other Revenues` from operating income where available; profitability uses adjusted operating income plus positive estimated income and forward estimated income.','']
    md.append('## Named screens')
    for _,r in summary.iterrows():
        md.append(f"- {r.strategy}: rows {int(r.rows)}, tickers {int(r.tickers)}, avg unique/mo {r.avg_unique_tickers_per_month:.1f}, median unique/mo {r.median_unique_tickers_per_month:.1f}, return {r.month_mean:.1%}, SPY {r.spy_month_mean:.1%}, QQQ {r.qqq_month_mean:.1%}, excess QQQ {r.excess_qqq_month:.1%}, beat QQQ months {r.beat_qqq_month:.1%}")
    md.append('\n## Top broad search candidates')
    for _,r in grid.head(20).iterrows():
        md.append(f"- {r.filter_desc}; {r.optional_filter}: rows {int(r.rows)}, tickers {int(r.tickers)}, avg unique/mo {r.avg_unique_tickers_per_month:.1f}, return {r.month_mean:.1%}, excess QQQ {r.excess_qqq_month:.1%}, beat QQQ {r.beat_qqq_month:.1%}")
    (OUT/'README_deep_strategy_research.md').write_text('\n'.join(md)+'\n')
    print(f'outdir={OUT}')
    print('\nNamed screens')
    print(summary[['strategy','rows','tickers','avg_unique_tickers_per_month','month_mean','spy_month_mean','qqq_month_mean','excess_spy_month','excess_qqq_month','beat_qqq_month']].to_string(index=False))
    print('\nTop broad')
    print(grid.head(20)[['filter_desc','optional_filter','rows','tickers','avg_unique_tickers_per_month','month_mean','excess_qqq_month','beat_qqq_month','score']].to_string(index=False))

if __name__=='__main__': main()
