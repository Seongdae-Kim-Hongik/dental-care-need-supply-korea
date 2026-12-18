from pathlib import Path
import pandas as pd,shutil
r=Path('results');b=Path('../04_분석/PERIO')
s=pd.read_csv(b/'results_std3/S6_spatial_RR.csv')[['area','fbd_region','sigungu_cd']]
a=pd.read_csv(r/'main_map.csv');assert list(a.region)==list(s.fbd_region)
s['RR']=a.RR;s['class']=a.prob.map(lambda x:'hotspot' if x>.95 else 'coldspot' if x<.05 else 'neutral')
s.to_csv(r/'S6_spatial_RR.csv',index=False)
shutil.copyfile(b/'results_std3/nb_PERIO.graph',r/'nb_PERIO.graph')
t=next(Path('.').glob('lib/88g*py')).read_text().splitlines()
import sys
sys.argv=['prep','PERIO','std3']
t[14]="B=str(b);R='results'"
t[15]=t[15].replace('f"{B}/panel_{TAG}{SUF}.csv"',"'panel.csv'")
exec('\n'.join(t[11:60]))
cells=pd.read_csv('cells.csv').set_index(['key','year','variable'])
flag={v:cells.xs(v,level='variable').reindex(pd.MultiIndex.from_frame(P[['key','year']])).filled.values for v in ALLV}
flag['older_single_household_share']|=(P.year<2015).values
nimp={v:x.sum() for v,x in flag.items() if x.any()}
assert np.isfinite(pd.read_csv('results/S41_panel_splus.csv')[ALLV]).all().all()
exec('\n'.join(next(Path('.').glob('lib/88g*py')).read_text().splitlines()[65:77]).replace('S41_panel_noise_r','perturb'))
