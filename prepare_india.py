import sys, json
import pandas as pd
from pathlib import Path
x=pd.read_csv(sys.argv[1])
print(x.Crop_Year.min(),x.Crop_Year.max())
x=x[x.Area.gt(0)&x.Production.gt(0)].copy()
x['crop']=x.Crop.str.strip().str.lower().replace({'moong(green gram)':'mungbean','urad':'blackgram','arhar/tur':'pigeonpeas','cotton(lint)':'cotton','gram':'chickpea','masoor':'lentil','pome granet':'pomegranate'})
df=pd.read_csv('data/raw/Crop_recommendation.csv')
x=x[x.crop.isin(df.label)]
d={}
for (st,dt),g in x.groupby(['State_Name','District_Name']):
 dt={'24 PARAGANAS NORTH':'North 24 Parganas','24 PARAGANAS SOUTH':'South 24 Parganas'}.get(dt,dt)
 d[st.strip().lower()+'|'+dt.strip().lower()]=g.groupby('crop').Crop_Year.nunique().to_dict()
print(len(x),len(d))
Path('data/raw/india_history.json').write_text(json.dumps(d,ensure_ascii=False,sort_keys=True)+'\n')
Path('frontend/src/bounds.json').write_text(json.dumps({k:[round(float(df[k].min()),2),round(float(df[k].max()),2)] for k in df.columns[:-1]},indent=2)+'\n')
