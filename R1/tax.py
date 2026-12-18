import pandas as pd, numpy as np
from pathlib import Path
p=pd.read_csv('panel.csv')
a=pd.read_csv(next(Path('.').glob('DT_133*csv')))
a=a[(a.C1.str.len()==5)|(a.C1=='A09')]
a['key']=a.C1_NM.str.replace('미추홀구(남구)','미추홀구',regex=False).replace({'세종':'세종시'})
x=p[['year','key','fbd_region']].copy()
x['name']=x.key.str.split('|').str[-1]
x['code']=x.key.str[:2].map({'서울':'A02','인천':'A03','경기':'A04','강원':'A05','대전':'A06','충청':None,'세종':'A09','광주':'A10','전라':None,'대구':'A13','경상':None,'부산':'A15','울산':'A16','제주':'A18'})
x['code']=x['code'].fillna(x.key.str[:3].map({'충청북':'A07','충청남':'A08','전라북':'A11','전라남':'A12','경상북':'A14','경상남':'A17'}))
a['code']=a.C1.str[:3];a.loc[a.key=='군위군','code']='A13'
x.loc[x.name=='군위군','code']='A13'
b=a.pivot(index=['PRD_DE','code','key'],columns='C2_NM',values='DT').reset_index().rename(columns={'key':'name','PRD_DE':'year'})
x=x[x.year>=2018].merge(b,on=['year','code','name'],how='left',validate='1:1')
print(pd.read_csv(next(Path('.').glob('DT_133*csv'))).query('C1.str.len()==3',engine='python')[['C1','C1_NM']].drop_duplicates().values.tolist())
print(x[x.신고인원.isna()].key.unique()[:15])
print(x.shape,x.신고인원.min(),x.종합소득금액.min())
assert x.신고인원.notna().all() and x.신고인원.min()>0 and len(x)==1603
x['avg']=x.종합소득금액/x.신고인원
x.to_csv('tax.csv',index=False)
