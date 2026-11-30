import pandas as pd, numpy as np
d=pd.read_csv("data/GC_F.csv",index_col=0,parse_dates=True); px=d.Close.dropna(); px=px[px.index>="2006-01-01"]
# 1) Grandes caídas desde máximo histórico (>=20%)
dd=px/px.cummax()-1; ath=px.cummax()
ep=[];inside=False
for t in px.index:
    if not inside and dd[t]<=-0.20: inside=True; start_peak=px[:t].idxmax()
    if inside and dd[t]==0:
        seg=dd[start_peak:t]; ep.append((start_peak.date(),seg.idxmin().date(),seg.min(),t.date())); inside=False
if inside: seg=dd[start_peak:]; ep.append((start_peak.date(),seg.idxmin().date(),seg.min(),'sin recuperar'))
print("Caídas >=20% desde máximo histórico:")
for e in ep: print(f"  pico {e[0]}  suelo {e[1]}  {e[2]*100:.1f}%  recuperado {e[3]}")
# 2) Comprar al primer toque de -X% desde el máximo de 252 sesiones (señal sin mirar el futuro)
print("\nComprar al primer cierre a -X% del máximo de 1 año (reinicia cuando hace nuevo máximo):")
hi=px.rolling(252,min_periods=60).max(); ddr=px/hi-1
rows=[]
for X in [0.05,0.10,0.15,0.20,0.25,0.30]:
    sig=[];armed=True
    for t in px.index:
        if ddr[t]>=-0.001: armed=True
        if armed and ddr[t]<=-X: sig.append(t); armed=False
    res=[]
    for t in sig:
        i=px.index.get_loc(t); p=px.iloc[i]; fut=px.iloc[i+1:]
        r=lambda n: fut.iloc[n-1]/p-1 if len(fut)>=n else np.nan
        mae=lambda n: fut.iloc[:n].min()/p-1 if len(fut)>=1 else np.nan
        res.append([r(21),r(63),r(126),r(252),mae(63),mae(252), (fut>=hi[t]).any()])
    a=np.array(res,dtype=float)
    rows.append(dict(umbral=f"-{int(X*100)}%",senales=len(sig),
        r1m=np.nanmean(a[:,0]),r3m=np.nanmean(a[:,1]),r6m=np.nanmean(a[:,2]),r12m=np.nanmean(a[:,3]),
        pos_3m=np.nanmean(a[:,1]>0),pos_12m=np.nanmean(a[:,3][~np.isnan(a[:,3])]>0),
        peor_caida_extra_3m=np.nanmean(a[:,4]),peor_caida_extra_12m=np.nanmin(a[:,5]),
        recupero_max=np.nanmean(a[:,6]),ultimas=", ".join(str(s.date()) for s in sig[-3:])))
t=pd.DataFrame(rows); t.to_csv("resultados/entrada_por_umbral.csv",index=False)
pd.set_option('display.width',250); print(t.round(3).to_string(index=False))
# Base: rentabilidad incondicional
print("\nBase (cualquier día): r1m %.3f r3m %.3f r12m %.3f"%((px.shift(-21)/px-1).mean(),(px.shift(-63)/px-1).mean(),(px.shift(-252)/px-1).mean()))
