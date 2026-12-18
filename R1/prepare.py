import pandas as pd,numpy as np,json,shutil
from pathlib import Path
h=Path('input')
b=Path('..')
o=pd.read_csv(b/'04_분석/PERIO/panel_PERIO_std3.csv')
c=pd.read_csv(next(h.glob('06*/공용공변량_v2.csv')))
k=['key','year']
c=c.set_index(k).loc[pd.MultiIndex.from_frame(o[k])].reset_index()
assert len(c)==3206 and c.excluded.sum()==6
ok=c.excluded.eq(0)
d=o.copy()
m=dict(urban_population_share='urban_population_share',physicians_per_1000='physicians_per_1000',sex_ratio='sex_ratio',fiscal_independence='fiscal_autonomy',pop80_share='pop80_share',basic_livelihood_rate='general_recipient_rate',tertiary_educated_share='university_graduate_share',older_single_household_share='living_alone_elderly',current_smoking_rate='smoking_rate',screening_uptake='screening_uptake',walking_practice_rate='walking_rate',hit_and_run_rate='hit_and_run_rate',traffic_culture_index='traffic_culture_index',obesity_rate='obesity_rate')
for v,w in m.items(): d[v+'_raw']=c[w]
cross=pd.read_csv(next(h.glob('02*/KCHS*.csv')),dtype=str)
codes=dict(cross[cross._merge=='both'][['sigungu_cd','C1']].values)
for v,t in dict(diabetes_diagnosis_rate='DT_DIA_DOCTOR',chewing_discomfort_rate_65plus='DT_H_OR_INCONV',toothbrushing_after_lunch_rate='DT_H_OR_BRUSH',seatbelt_wearing_rate='DT_H_BELT',current_smoking_rate='DT_H_SM',walking_practice_rate='DT_H_EX_WALK').items():
 a=pd.read_csv(h/f'A_KCHS/{t}.csv',dtype=str)
 a=a[a.ITM_ID.eq('SR')]
 sr=pd.to_numeric(a.set_index(['C1','PRD_DE']).DT,errors='coerce')
 z=codes.copy();z.update({'29010':a.loc[a.C1_NM.eq('세종시'),'C1'].iloc[0],'33010':'01013','39010':'01600A','39020':'01600'})
 x=[]
 for row in c.itertuples():
  code=str(row.sigungu_cd);y=str(row.year)
  if code=='37310':value=sr.get(('01405',y),np.nan);value=sr.get(('00309',y),np.nan) if pd.isna(value) else value
  else:value=sr.get((z[code],y),np.nan)
  x.append(value)
 x=pd.Series(x)
 print(v,z['29010'],x[ok].isna().sum(),x[ok].isna().groupby(c.year).sum().tolist())
 if v in ('current_smoking_rate','walking_practice_rate'):assert np.allclose(x[ok],d.loc[ok,v+'_raw'])
 else:d[v+'_raw']=x
print(c[c.key.str.contains('제주')].sigungu_cd.unique())
d.loc[~ok].to_csv('excluded.csv',index=False)
audit=[]
for v in [i[:-4] for i in d if i.endswith('_raw')]:
 u=v+'_raw';x=d[u].where(ok)
 x=x.groupby(d.key).transform(lambda a:a.interpolate(limit_area='inside')).fillna(x.groupby(d.key).transform('mean'))
 assert x[ok].notna().all(),v
 audit.append(d.loc[ok,k].assign(variable=v,old=o.loc[ok,u],new=x[ok],filled=d.loc[ok,u].isna()))
 d[u]=x;d[v]=(x-x.mean())/x.std(ddof=0)
t=pd.concat(audit);t['changed']=~np.isclose(t.old,t.new,rtol=0,atol=1e-6)
print(t.groupby('variable')[['changed','filled']].sum())
t.to_csv('cells.csv',index=False)
t[t.key.str.contains('제주|세종|청주시')].to_csv('target.csv',index=False,encoding='utf-8-sig')
print(d.loc[ok,['cases','E','population']].sum())
d[ok].to_csv('panel.csv',index=False)
