#!/usr/bin/env python3
"""Polished visuals for target>=30% + revenue growth>=20% basket report/video."""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT=Path(__file__).resolve().parents[1]
BENCH=ROOT/'metadata'/'analysis'/'benchmark_comparison'
OUT=ROOT/'metadata'/'analysis'/'report_visuals'

COLORS={
    'basket':'#2563eb', # blue
    'spy':'#16a34a',    # green
    'qqq':'#9333ea',    # purple
    'excess':'#f97316', # orange
    'neg':'#ef4444',
    'gray':'#64748b'
}

def setup():
    OUT.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({
        'figure.facecolor':'white','axes.facecolor':'white','axes.edgecolor':'#cbd5e1',
        'axes.titleweight':'bold','axes.titlesize':16,'axes.labelsize':11,
        'xtick.labelsize':9,'ytick.labelsize':10,'legend.fontsize':10,
        'grid.color':'#e2e8f0','grid.linewidth':0.8,
        'font.family':'DejaVu Sans',
    })

def annotate_values(ax, x, y, fmt='{:.0%}', dy=0.015, fontsize=8):
    for xi, yi in zip(x,y):
        if np.isfinite(yi):
            ax.text(xi, yi+dy, fmt.format(yi), ha='center', va='bottom', fontsize=fontsize, color='#334155')

def main():
    setup()
    q=pd.read_csv(BENCH/'target30_rev20_calendar_quarter_from_months_rolling_1y_returns.csv')
    m=pd.read_csv(BENCH/'target30_rev20_monthly_rolling_1y_returns.csv')
    q['label']=q['signal_calendar_quarter']
    x=np.arange(len(q))

    # 1. Main time-series line chart
    fig,ax=plt.subplots(figsize=(14,7))
    ax.plot(x,q.basket_mean,marker='o',lw=3,color=COLORS['basket'],label='Basket: target ≥30% + revenue growth ≥20%')
    ax.plot(x,q.spy,marker='o',lw=2.4,color=COLORS['spy'],label='SPY same forward year')
    ax.plot(x,q.qqq,marker='o',lw=2.4,color=COLORS['qqq'],label='QQQ same forward year')
    ax.fill_between(x,q.basket_mean,q.qqq,where=q.basket_mean>=q.qqq,color=COLORS['basket'],alpha=.10,interpolate=True,label='Basket above QQQ')
    ax.axhline(0,color='#0f172a',lw=1)
    ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax.set_xticks(x); ax.set_xticklabels(q.label,rotation=45,ha='right')
    ax.set_ylabel('1-year forward return')
    ax.set_title('High-upside revenue growers vs SPY/QQQ\nEqual-weight basket formed each real calendar quarter, held 1 year')
    ax.grid(axis='y',alpha=.9); ax.legend(frameon=False,loc='upper left')
    # label only notable peak/end to avoid clutter
    for idx in [0,1,5,8,9,12,13]:
        ax.text(x[idx], q.basket_mean.iloc[idx]+.05, f"{q.basket_mean.iloc[idx]:.0%}", ha='center', fontsize=8, color=COLORS['basket'])
    fig.tight_layout(); fig.savefig(OUT/'01_quarterly_basket_vs_spy_qqq_line.png',dpi=220); plt.close(fig)

    # 2. Grouped bar chart by quarter
    fig,ax=plt.subplots(figsize=(15,7))
    w=.25
    ax.bar(x-w,q.basket_mean,w,color=COLORS['basket'],label='Basket')
    ax.bar(x,q.spy,w,color=COLORS['spy'],label='SPY')
    ax.bar(x+w,q.qqq,w,color=COLORS['qqq'],label='QQQ')
    ax.axhline(0,color='#0f172a',lw=1)
    ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax.set_xticks(x); ax.set_xticklabels(q.label,rotation=45,ha='right')
    ax.set_ylabel('1-year forward return')
    ax.set_title('Quarter-by-quarter 1Y forward return comparison')
    ax.grid(axis='y',alpha=.9); ax.legend(frameon=False,ncol=3,loc='upper left')
    fig.tight_layout(); fig.savefig(OUT/'02_quarterly_grouped_bar_returns.png',dpi=220); plt.close(fig)

    # 3. Excess return bars vs QQQ/SPY
    fig,ax=plt.subplots(figsize=(14,6.5))
    ax.bar(x-.18,q.excess_spy,.36,color=COLORS['spy'],alpha=.75,label='Excess vs SPY')
    ax.bar(x+.18,q.excess_qqq,.36,color=COLORS['qqq'],alpha=.75,label='Excess vs QQQ')
    ax.axhline(0,color='#0f172a',lw=1)
    ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax.set_xticks(x); ax.set_xticklabels(q.label,rotation=45,ha='right')
    ax.set_ylabel('Basket return minus benchmark return')
    ax.set_title('Excess 1Y forward returns by real calendar quarter')
    ax.grid(axis='y',alpha=.9); ax.legend(frameon=False,ncol=2,loc='upper left')
    fig.tight_layout(); fig.savefig(OUT/'03_quarterly_excess_returns.png',dpi=220); plt.close(fig)

    # 4. Weak-market highlight chart (QQQ/SPY under 10%)
    weak=(q.spy<.10)|(q.qqq<.10)
    fig,ax=plt.subplots(figsize=(14,7))
    ax.plot(x,q.basket_mean,marker='o',lw=3,color=COLORS['basket'],label='Basket')
    ax.plot(x,q.spy,marker='o',lw=2.2,color=COLORS['spy'],label='SPY')
    ax.plot(x,q.qqq,marker='o',lw=2.2,color=COLORS['qqq'],label='QQQ')
    for i,v in enumerate(weak):
        if v: ax.axvspan(i-.5,i+.5,color='#facc15',alpha=.18)
    ax.axhline(0,color='#0f172a',lw=1); ax.axhline(.10,color='#94a3b8',lw=1,ls='--')
    ax.text(.01,.92,'Yellow = SPY or QQQ returned <10% over the same forward year',transform=ax.transAxes,fontsize=10,color='#334155')
    ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax.set_xticks(x); ax.set_xticklabels(q.label,rotation=45,ha='right')
    ax.set_ylabel('1-year forward return')
    ax.set_title('The screen held up especially well in weak benchmark windows')
    ax.grid(axis='y',alpha=.9); ax.legend(frameon=False,loc='upper left')
    fig.tight_layout(); fig.savefig(OUT/'04_weak_market_highlight.png',dpi=220); plt.close(fig)

    # 5. Picks per quarter + return overlay
    fig,ax1=plt.subplots(figsize=(14,6.5))
    ax1.bar(x,q.unique_tickers,color='#cbd5e1',label='Unique stocks in basket')
    ax1.set_ylabel('Unique stocks in basket',color=COLORS['gray'])
    ax1.tick_params(axis='y',labelcolor=COLORS['gray'])
    ax2=ax1.twinx()
    ax2.plot(x,q.basket_mean,marker='o',lw=3,color=COLORS['basket'],label='Basket 1Y return')
    ax2.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax2.set_ylabel('1-year forward return',color=COLORS['basket'])
    ax2.tick_params(axis='y',labelcolor=COLORS['basket'])
    ax1.set_xticks(x); ax1.set_xticklabels(q.label,rotation=45,ha='right')
    ax1.set_title('Basket size and subsequent return by real calendar quarter')
    ax1.grid(axis='y',alpha=.7)
    lines,labs=ax1.get_legend_handles_labels(); lines2,labs2=ax2.get_legend_handles_labels()
    ax1.legend(lines+lines2,labs+labs2,frameon=False,loc='upper left')
    fig.tight_layout(); fig.savefig(OUT/'05_basket_size_and_return.png',dpi=220); plt.close(fig)

    # 6. Scatter basket vs QQQ
    fig,ax=plt.subplots(figsize=(8.5,7))
    sizes=60+q.unique_tickers*8
    ax.scatter(q.qqq,q.basket_mean,s=sizes,color=COLORS['basket'],alpha=.65,edgecolor='white',linewidth=.8)
    lo=min(q.qqq.min(),q.basket_mean.min(),q.spy.min())-.05; hi=max(q.qqq.max(),q.basket_mean.max())+.05
    ax.plot([lo,hi],[lo,hi],color='#0f172a',ls='--',label='Same as QQQ')
    for _,r in q.iterrows():
        ax.annotate(r.label,(r.qqq,r.basket_mean),fontsize=8,xytext=(4,4),textcoords='offset points')
    ax.axhline(0,color='#94a3b8',lw=1); ax.axvline(0,color='#94a3b8',lw=1)
    ax.xaxis.set_major_formatter(PercentFormatter(1.0)); ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax.set_xlabel('QQQ 1-year forward return')
    ax.set_ylabel('Basket 1-year forward return')
    ax.set_title('Basket return vs QQQ by signal quarter\nBubble size = number of qualifying stocks')
    ax.legend(frameon=False); ax.grid(alpha=.8)
    fig.tight_layout(); fig.savefig(OUT/'06_basket_vs_qqq_scatter.png',dpi=220); plt.close(fig)

    # 7. Compact summary card as image
    metrics={
        'Quarters':len(q),
        'Avg basket return':q.basket_mean.mean(),
        'Avg SPY return':q.spy.mean(),
        'Avg QQQ return':q.qqq.mean(),
        'Avg excess vs QQQ':q.excess_qqq.mean(),
        'Beat SPY quarters':q.beat_spy.mean(),
        'Beat QQQ quarters':q.beat_qqq.mean(),
        'Avg stocks / quarter':q.unique_tickers.mean(),
    }
    fig,ax=plt.subplots(figsize=(10,5.6)); ax.axis('off')
    ax.text(.02,.92,'Screen Summary',fontsize=22,fontweight='bold',color='#0f172a')
    ax.text(.02,.84,'Target upside ≥30% • YoY revenue growth ≥20% • profitable • market cap ≥$10B • ex-Healthcare',fontsize=11,color='#475569')
    entries=[
        ('Avg basket 1Y return',f"{metrics['Avg basket return']:.1%}"),('Avg QQQ same-period return',f"{metrics['Avg QQQ return']:.1%}"),('Avg excess vs QQQ',f"+{metrics['Avg excess vs QQQ']:.1%}"),('Beat QQQ quarters',f"{metrics['Beat QQQ quarters']:.0%}"),('Avg stocks / quarter',f"{metrics['Avg stocks / quarter']:.1f}"),('Real calendar quarters',f"{metrics['Quarters']}")]
    positions=[(.05,.62),(.38,.62),(.71,.62),(.05,.34),(.38,.34),(.71,.34)]
    for (label,val),(px,py) in zip(entries,positions):
        ax.text(px,py,val,fontsize=24,fontweight='bold',color=COLORS['basket'])
        ax.text(px,py-.08,label,fontsize=10,color='#475569')
    ax.text(.02,.06,'Returns are equal-weight baskets by actual calendar quarter, held one year, compared to same forward-year SPY/QQQ returns.',fontsize=9,color='#64748b')
    fig.tight_layout(); fig.savefig(OUT/'00_summary_card.png',dpi=220); plt.close(fig)

    # export data and README
    q.to_csv(OUT/'report_quarterly_data.csv',index=False)
    summary=f"""# Report visuals

Screen: target upside >=30%, YoY revenue growth >=20%, adjusted profitable, market cap >=$10B, excluding Healthcare.

Real calendar quarter grouping, not fiscal-quarter labels.

Headline metrics:
- Quarters: {len(q)}
- Avg basket 1Y return: {q.basket_mean.mean():.1%}
- Avg SPY same-period return: {q.spy.mean():.1%}
- Avg QQQ same-period return: {q.qqq.mean():.1%}
- Avg excess vs SPY: {q.excess_spy.mean():.1%}
- Avg excess vs QQQ: {q.excess_qqq.mean():.1%}
- Beat SPY quarters: {q.beat_spy.mean():.1%}
- Beat QQQ quarters: {q.beat_qqq.mean():.1%}
- Avg unique stocks per quarter: {q.unique_tickers.mean():.1f}

PNG files are numbered in suggested presentation order.
"""
    (OUT/'README_report_visuals.md').write_text(summary)
    print(f'outdir={OUT}')
    print(summary)

if __name__=='__main__': main()
