import pandas as pd,numpy as np
from pathlib import Path
r=Path('results')
def est(n):
 d=pd.read_csv(r/(n+'.csv'),index_col=0)
 x=np.exp(d[['mean','0.025quant','0.975quant']]);x.columns=['rr','lo','hi']
 return x
def fmt(x):return '%.3f (%.3f-%.3f)'%tuple(x)
if __name__=='__main__':
 for n in ['main','edu14','edu2','tax','subset','raw','post','covid','W1','W2','W3','seatbelt_wearing_rate','hit_and_run_rate','traffic_culture_index','GCA','INFECT','KHI','KHII']:
  if (r/(n+'.csv')).exists():
   x=est(n);print(n,*(fmt(q) for i,q in x.iterrows() if any(v in i for v in ['tert','dentist','income','seatbelt','hit_and','traffic'])))
 print(est('main').round(4).to_string());print(pd.read_csv(r/'main_map.csv').RR.describe())
