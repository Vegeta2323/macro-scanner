"""Análisis de caídas del oro (2006-hoy) con zigzag de umbral 5 %."""
import pandas as pd, numpy as np, sys
src = sys.argv[1] if len(sys.argv) > 1 else "data/GC_F.csv"
d = pd.read_csv(src, index_col=0, parse_dates=True)
px = d["Close"].dropna(); px = px[px.index >= "2006-01-01"]
hi = d["High"].reindex(px.index); lo = d["Low"].reindex(px.index)

def zigzag(s, th=0.05):
    piv=[(s.index[0], s.iloc[0], 'start')]; trend=None; ext_i, ext_v = s.index[0], s.iloc[0]
    for t,v in s.items():
        if trend in (None,'up'):
            if v>ext_v: ext_i,ext_v=t,v
            elif v<=ext_v*(1-th): piv.append((ext_i,ext_v,'peak')); trend='down'; ext_i,ext_v=t,v
        else:
            if v<ext_v: ext_i,ext_v=t,v
            elif v>=ext_v*(1+th): piv.append((ext_i,ext_v,'trough')); trend='up'; ext_i,ext_v=t,v
    piv.append((ext_i,ext_v,'last')); return piv

piv=[p for p in zigzag(px) if p[2] in('peak','trough','last')]
rows=[]
for i,(t,v,k) in enumerate(piv):
    if k!='peak' or i+1>=len(piv): continue
    tt,tv,_=piv[i+1]; caida=tv/v-1
    after=px[px.index>tt]
    rebote = (piv[i+2][1]/tv-1) if i+2<len(piv) else np.nan
    rec = after[after>=v]
    dias_rec = (rec.index[0]-tt).days if len(rec) else np.nan
    def fwd(n):
        a=px[px.index>=tt]; return a.iloc[n]/tv-1 if len(a)>n else np.nan
    rows.append(dict(pico=t.date(),precio_pico=round(v,1),suelo=tt.date(),precio_suelo=round(tv,1),
        caida=caida,dias_caida=(tt-t).days,rebote_siguiente=rebote,
        recupero_pico= len(rec)>0, dias_recuperar=dias_rec,
        r1m=fwd(21),r3m=fwd(63),r6m=fwd(126),r12m=fwd(252), en_curso=(piv[i+1][2]=='last')))
ep=pd.DataFrame(rows)
bins=[-1,-0.5,-0.3,-0.2,-0.15,-0.10,-0.05]; labels=['>50%','30-50%','20-30%','15-20%','10-15%','5-10%']
ep['rango']=pd.cut(ep.caida,bins=bins,labels=labels)
ep.to_csv("resultados/episodios_caidas.csv",index=False)
pd.set_option('display.width',250); pd.set_option('display.max_rows',200)
f=lambda x: f"{x*100:+.1f}%" if pd.notna(x) else "—"
show=ep.copy()
for c in ['caida','rebote_siguiente','r1m','r3m','r6m','r12m']: show[c]=show[c].map(f)
print(show.drop(columns=['rango']).to_string(index=False))
g=ep.groupby('rango',observed=False)
tab=pd.DataFrame({'veces':g.size(),'pct_del_total':g.size()/len(ep),
 'caida_media':g.caida.mean(),'dias_caida_med':g.dias_caida.median(),
 'rebote_medio':g.rebote_siguiente.mean(),'rebote_mediano':g.rebote_siguiente.median(),
 'recupero_pico_%':g.recupero_pico.mean(),'dias_recup_mediana':g.dias_recuperar.median(),
 'r1m':g.r1m.mean(),'r3m':g.r3m.mean(),'r6m':g.r6m.mean(),'r12m':g.r12m.mean()}).iloc[::-1]
tab.to_csv("resultados/resumen_por_rango.csv")
print(); print(tab.round(3).to_string())
print("\nTotal episodios:",len(ep),"| caída media:",f(ep.caida.mean()),"| mediana:",f(ep.caida.median()))
# Máximo drawdown desde máximo histórico
dd=px/px.cummax()-1
print("Max drawdown desde máx. histórico:",f(dd.min()),"el",dd.idxmin().date(),"| DD actual:",f(dd.iloc[-1]),"| máx",px.max().round(1),px.idxmax().date())
