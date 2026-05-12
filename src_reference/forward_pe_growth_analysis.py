#!/usr/bin/env python3
"""Revenue-growth and forward-PE strategy analysis."""
from __future__ import annotations
from pathlib import Path
import itertools
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'metadata'/'analysis'/'forward_pe_growth'
MEGA=ROOT/'data'/'processed'/'mega_projection_file.csv'
SA=ROOT/'data'/'processed'/'stockanalysis_SPY_quarterly_all.csv'

def stats(g):
    g=g.replace([np.inf,-np.inf],np.nan)
    d=g[['target_upside_pct','actual_return_1y_pct']].dropna()
    if len(d)>=8 and d.target_upside_pct.nunique()>2:
        x=d.target_upside_pct.to_numpy(); y=d.actual_return_1y_pct.to_numpy()
        slope,inter=np.polyfit(x,y,1); pred=slope*x+inter
        r2=1-((y-pred)**2).sum()/((y-y.mean())**2).sum() if ((y-y.mean())**2).sum() else np.nan
        pear=d.target_upside_pct.corr(d.actual_return_1y_pct); spear=d.target_upside_pct.corr(d.actual_return_1y_pct,method='spearman')
    else:
        r2=pear=spear=slope=np.nan
    return dict(rows=len(g),tickers=g.ticker.nunique(),median_return=g.actual_return_1y_pct.median(),mean_return=g.actual_return_1y_pct.mean(),win_rate=(g.actual_return_1y_pct>0).mean(),beat_10=(g.actual_return_1y_pct>.1).mean(),beat_20=(g.actual_return_1y_pct>.2).mean(),median_upside=g.target_upside_pct.median(),median_rev_growth=g.revenue_growth_yoy.median(),median_forward_pe=g.forward_pe.median(),median_pe_ratio=g.pe_ratio.median(),spearman=spear,pearson=pear,r2=r2,slope=slope)

def load():
    mega=pd.read_csv(MEGA)
    sa_cols=['source_ticker','ticker','fiscal_quarter','period_end','Forward PE','PE Ratio','Revenue Growth (YoY)','Market Cap']
    sa=pd.read_csv(SA,usecols=lambda c:c in sa_cols)
    sa=sa.rename(columns={'source_ticker':'sa_source_ticker','Forward PE':'forward_pe','PE Ratio':'pe_ratio','Revenue Growth (YoY)':'revenue_growth_yoy','Market Cap':'sa_market_cap'})
    # Source ticker is the stock identity; ticker can differ for statement internals. Merge on ticker/fiscal quarter/period.
    sa['merge_ticker']=sa['sa_source_ticker'].fillna(sa['ticker'])
    df=mega.merge(sa[['merge_ticker','fiscal_quarter','period_end','forward_pe','pe_ratio','revenue_growth_yoy','sa_market_cap']], left_on=['ticker','fiscal_quarter','period_end'], right_on=['merge_ticker','fiscal_quarter','period_end'], how='left')
    df=df[df.has_backtest_price_1y.astype(bool)].copy()
    df['target_upside_pct']=df.target_price/df.stock_price_at_date-1
    df['actual_return_1y_pct']=df.stock_price_1y_later/df.stock_price_at_date-1
    finite=np.isfinite(df[['target_price','stock_price_at_date','stock_price_1y_later','target_upside_pct','actual_return_1y_pct']]).all(axis=1)
    df=df[(df.target_price>0)&(df.stock_price_at_date>0)&(df.stock_price_1y_later>0)&finite].copy()
    df['profitable']=(df.operating_income>0)&(df.estimated_income>0)&(df.estimated_forward_4q_income>0)
    df['cap_10b']=(df.market_cap>=10_000)
    df['ex_healthcare']=(df.sector!='Health Care')
    df['pe_expansion_ratio']=df.pe_ratio/df.forward_pe
    return df

def bar_summary(rows,path,title):
    d=pd.DataFrame(rows)
    fig,ax=plt.subplots(figsize=(12,6))
    x=np.arange(len(d)); labels=d['sample']
    ax.bar(x,d['median_return'],alpha=.75,label='Median return')
    ax.plot(x,d['win_rate'],marker='o',color='darkorange',label='Win rate')
    ax.axhline(0,color='gray',lw=1)
    ax.set_xticks(x); ax.set_xticklabels(labels,rotation=35,ha='right')
    ax.set_title(title); ax.set_ylabel('Return / rate'); ax.grid(alpha=.2,axis='y')
    ax.legend(frameon=False); fig.tight_layout(); fig.savefig(path,dpi=180); plt.close(fig)

def scatter(df,path,title,color_col='sector'):
    d=df[['target_upside_pct','actual_return_1y_pct',color_col]].replace([np.inf,-np.inf],np.nan).dropna().copy()
    if d.empty: return
    for c in ['target_upside_pct','actual_return_1y_pct']:
        lo,hi=d[c].quantile([.01,.99]); d[c]=d[c].clip(lo,hi)
    fig,ax=plt.subplots(figsize=(11,7)); cmap=plt.get_cmap('tab10')
    for i,(name,g) in enumerate(d.groupby(color_col)):
        ax.scatter(g.target_upside_pct,g.actual_return_1y_pct,s=18,alpha=.55,label=str(name),color=cmap(i%10))
    # inline fit because the plotting frame intentionally only has x/y/color columns
    st={'rows':len(d),'r2':np.nan,'spearman':np.nan,'slope':np.nan,'intercept':np.nan}
    if len(d)>=8 and d.target_upside_pct.nunique()>2:
        x=d.target_upside_pct.to_numpy(); y=d.actual_return_1y_pct.to_numpy()
        slope,inter=np.polyfit(x,y,1); pred=slope*x+inter
        st['slope']=slope; st['intercept']=inter
        st['r2']=1-((y-pred)**2).sum()/((y-y.mean())**2).sum() if ((y-y.mean())**2).sum() else np.nan
        st['spearman']=d.target_upside_pct.corr(d.actual_return_1y_pct,method='spearman')
        xs=np.linspace(d.target_upside_pct.min(),d.target_upside_pct.max(),100)
        ax.plot(xs,slope*xs+inter,color='black',ls='--',lw=2,label=f"ALL R²={st['r2']:.3f}, ρ={st['spearman']:.3f}")
    ax.axhline(0,color='gray',lw=1); ax.axvline(.2,color='gray',lw=1,ls=':')
    ax.set_title(title); ax.set_xlabel('Projected target upside'); ax.set_ylabel('Actual 1Y return'); ax.grid(alpha=.2)
    ax.legend(fontsize=8,frameon=False,bbox_to_anchor=(1.02,1),loc='upper left')
    fig.tight_layout(rect=[0,0,.82,1]); fig.savefig(path,dpi=180); plt.close(fig)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    df=load()
    df.to_csv(OUT/'all_positive_target_with_pe_growth_fields.csv',index=False)
    base=df[df.profitable & df.cap_10b & df.ex_healthcare].copy()
    base.to_csv(OUT/'base_profitable_10b_ex_healthcare_with_pe_growth.csv',index=False)

    samples=[]
    definitions={
        'base profitable 10B ex-HC': base,
        'base + rev growth >=20%': base[base.revenue_growth_yoy>=.20],
        'base + target >=30%': base[base.target_upside_pct>=.30],
        'base + target >=30% + rev >=20%': base[(base.target_upside_pct>=.30)&(base.revenue_growth_yoy>=.20)],
    }
    fpe=base[(base.target_upside_pct>.20)&(base.revenue_growth_yoy>=.20)&(base.forward_pe>0)&(base.forward_pe<12)&(base.pe_ratio>0)&(base.pe_expansion_ratio>=1.5)].copy()
    definitions['forward PE rule exact']=fpe
    for name,g in definitions.items():
        samples.append({'sample':name,**stats(g)})
        g.to_csv(OUT/(name.replace(' ','_').replace('+','plus').replace('>=','gte').replace('%','pct').replace('/','_')+'.csv'),index=False)
    pd.DataFrame(samples).to_csv(OUT/'sample_comparison_stats.csv',index=False)
    bar_summary(samples,OUT/'sample_comparison_returns.png','Revenue growth / forward PE screen comparison')
    scatter(fpe,OUT/'forward_pe_rule_scatter_by_sector.png','Forward PE exact rule: projected upside vs actual return')

    # Sector breakdowns
    sector_rows=[]
    for sample_name,g0 in [('rev20_target30',definitions['base + target >=30% + rev >=20%']),('forward_pe_rule',fpe)]:
        for sec,g in g0.groupby('sector'):
            if len(g)>=5: sector_rows.append({'sample':sample_name,'sector':sec,**stats(g)})
    pd.DataFrame(sector_rows).sort_values(['sample','rows'],ascending=[True,False]).to_csv(OUT/'sector_breakdowns.csv',index=False)

    # Grid search for useful cuts. Not necessarily linear: score by median return + win rate + rank corr + sample size.
    rows=[]
    for target_min, rev_min, fpe_max, exp_min, cap_min in itertools.product([0,.2,.3,.5,.75,1.0], [0,.1,.2,.3,.5], [12,15,20,30,999], [1.0,1.25,1.5,2.0], [10_000,50_000,100_000]):
        g=base[(base.target_upside_pct>=target_min)&(base.revenue_growth_yoy>=rev_min)&(base.forward_pe>0)&(base.forward_pe<=fpe_max)&(base.pe_ratio>0)&(base.pe_expansion_ratio>=exp_min)&(base.market_cap>=cap_min)]
        if len(g)<25 or g.ticker.nunique()<8: continue
        st=stats(g)
        score=st['median_return']*.45 + st['win_rate']*.25 + (0 if pd.isna(st['spearman']) else st['spearman'])*.20 + min(st['rows']/200,1)*.10
        rows.append({'target_min':target_min,'rev_growth_min':rev_min,'forward_pe_max':fpe_max,'pe_expansion_min':exp_min,'market_cap_min':cap_min,**st,'score':score})
    grid=pd.DataFrame(rows).sort_values(['score','median_return','rows'],ascending=False)
    grid.to_csv(OUT/'grid_search_ranked.csv',index=False)

    # Same grid by sector, more exploratory.
    srows=[]
    for sec,sbase in base.groupby('sector'):
        for target_min, rev_min, fpe_max, exp_min in itertools.product([.2,.3,.5,.75,1.0], [.1,.2,.3,.5], [12,15,20,30,999], [1.0,1.5,2.0]):
            g=sbase[(sbase.target_upside_pct>=target_min)&(sbase.revenue_growth_yoy>=rev_min)&(sbase.forward_pe>0)&(sbase.forward_pe<=fpe_max)&(sbase.pe_ratio>0)&(sbase.pe_expansion_ratio>=exp_min)]
            if len(g)<20 or g.ticker.nunique()<5: continue
            st=stats(g); score=st['median_return']*.45+st['win_rate']*.25+(0 if pd.isna(st['spearman']) else st['spearman'])*.20+min(st['rows']/100,1)*.10
            srows.append({'sector':sec,'target_min':target_min,'rev_growth_min':rev_min,'forward_pe_max':fpe_max,'pe_expansion_min':exp_min,**st,'score':score})
    sgrid=pd.DataFrame(srows).sort_values(['score','median_return','rows'],ascending=False)
    sgrid.to_csv(OUT/'sector_grid_search_ranked.csv',index=False)

    md=['# Forward PE + revenue growth analysis','']
    for r in samples:
        md.append(f"- {r['sample']}: rows {r['rows']:,}, tickers {r['tickers']:,}, median return {r['median_return']:.1%}, mean {r['mean_return']:.1%}, win {r['win_rate']:.1%}, Spearman {r['spearman']:.3f}, R² {r['r2']:.3f}")
    md.append('\n## Top grid candidates')
    for _,r in grid.head(15).iterrows():
        md.append(f"- target>={r.target_min:.0%}, rev>={r.rev_growth_min:.0%}, FPE<={r.forward_pe_max:g}, PE/FPE>={r.pe_expansion_min:g}, cap>={r.market_cap_min/1000:.0f}B: rows {int(r.rows)}, tickers {int(r.tickers)}, median {r.median_return:.1%}, win {r.win_rate:.1%}, Spearman {r.spearman:.3f}, R² {r.r2:.3f}")
    md.append('\n## Top sector grid candidates')
    for _,r in sgrid.head(15).iterrows():
        md.append(f"- {r.sector}: target>={r.target_min:.0%}, rev>={r.rev_growth_min:.0%}, FPE<={r.forward_pe_max:g}, PE/FPE>={r.pe_expansion_min:g}: rows {int(r.rows)}, tickers {int(r.tickers)}, median {r.median_return:.1%}, win {r.win_rate:.1%}, Spearman {r.spearman:.3f}, R² {r.r2:.3f}")
    (OUT/'README_forward_pe_growth_summary.md').write_text('\n'.join(md)+'\n')
    print(f'outdir={OUT}')
    print(pd.DataFrame(samples).to_string(index=False))
    print('\nTop grid')
    print(grid.head(20)[['target_min','rev_growth_min','forward_pe_max','pe_expansion_min','market_cap_min','rows','tickers','median_return','win_rate','spearman','r2','score']].to_string(index=False))
    print('\nTop sector grid')
    print(sgrid.head(20)[['sector','target_min','rev_growth_min','forward_pe_max','pe_expansion_min','rows','tickers','median_return','win_rate','spearman','r2','score']].to_string(index=False))

if __name__=='__main__': main()
