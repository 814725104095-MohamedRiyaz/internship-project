from pathlib import Path
import sys, subprocess, hashlib, csv
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt

def save(name,header,rows):
    with open(name+'.csv','w',encoding='utf8',newline='') as f:
        w=csv.writer(f)
        w.writerow(header.split('|'))
        w.writerows(rows)

def generate():
    return subprocess.check_output([sys.executable,'-I','original/data/generate_data.py']).replace(b'\r\n',b'\n')
a=generate()
assert a==generate()
Path('bike_demand.csv').write_bytes(a)
digest=hashlib.sha256(a).hexdigest()
d=pd.read_csv('bike_demand.csv',nrows=150)
assert list(d.day)==list(range(1,151))
t=d.iloc[:120]
v=d.iloc[120:].copy()
t.describe().to_csv('profile.csv')
fig,axes=plt.subplots(1,3,figsize=(12,3.6),layout='constrained')
for ax,key in zip(axes,['demand','temp','rain']):
    ax.hist(t[key],bins=[-.5,.5,1.5] if key=='rain' else 12,color='#107d78',edgecolor='white')
    ax.set_title(key)
    if key=='rain': ax.set_xticks([0,1])
axes[0].set_ylabel('Days')
fig.suptitle('Training distributions  /  days 1–120')
fig.savefig('training.png')
for key,group in [('rain',t.rain),('workday',t.weekday<5)]:
    print(t.groupby(group).demand.agg(['mean','size']))
    t.groupby(group).demand.agg(['mean','size']).to_csv(key+'.csv')

def features(days,season):
    x=np.asarray(days)
    if x.dtype.kind not in 'iu' or x.ndim!=1 or not len(x) or (x<1).any() or (x>180).any():
        raise ValueError('Expected whole day numbers 1 to 180')
    cols=[(x%7<5).astype(float)]
    if season: cols.append(np.sin(x/28))
    return np.column_stack(cols)
def forecast(model,days,season):
    return model.predict(features(days,season))
models=[]
v['mean']=t.demand.mean()
v['previous']=d.demand.shift(1).iloc[120:]
for i in [0,1]:
    m=LinearRegression().fit(features(t.day,i),t.demand)
    models.append(m)
    v['M'+str(i)]=forecast(m,v.day,i)
errors=v[['mean','previous','M0','M1']].sub(v.demand,axis=0).abs()
scores=errors.mean()
print(scores)
v.join(errors.add_suffix('_error')).to_csv('validation.csv',index=False)
save('baseline','baseline|description|validation MAE',[['A','Training mean',scores['mean']],['B','Yesterday actual',scores.previous]])
save('worksheet-03','Run ID|Train fitted steps|Model|Validation MAE|Baseline MAE|Decision',
     [[k,'OLS with intercept, days 1-120',label,scores[k],scores.iloc[:2].min(),'Beats both' if scores[k]<scores.iloc[:2].min() else 'Baseline wins'] for k,label in [('M0','Workday'),('M1','Workday + seasonal sine')]])
rows=[]
for label,mask in [('Rain',v.rain==1),('Dry',v.rain==0),('Workday',v.weekday<5),('Weekend',v.weekday>=5),('Below 55',v.demand<55),('55 or more',v.demand>=55),('Yesterday beats M0',errors.previous<errors.M0),('Yesterday beats M1',errors.previous<errors.M1)]:
    s=errors[mask]
    j=s.M0.idxmax() if len(s) else None
    rows.append([label,len(s),f'M0 {s.M0.mean():.3f}, M1 {s.M1.mean():.3f}' if len(s) else 'No observations',f'Day {j+1}, M0 absolute error {s.M0[j]:.2f}' if len(s) else 'None','Validation only'])
for bad in [0,181,2.5,None,'7',True]:
    try: forecast(models[1],[bad],1)
    except ValueError: rows.append([repr(bad),1,'Rejected','ValueError','Single input'])
    else: raise AssertionError
save('worksheet-04','Slice or invalid input|Count|MAE or behaviour|Example error|Limit',rows)
print(digest,forecast(models[1],[121],1))
print(models[1].intercept_,models[1].coef_)
# Fixed decision before opening the holdout. No refit or tuning.
assert scores.M1 < min(scores.iloc[:3])
if '--final' in sys.argv:
    if Path('test.csv').exists():
        sys.exit('Already scored. Use the archived test.csv.')
    test=pd.read_csv('bike_demand.csv').iloc[150:].copy()
    assert list(test.day)==list(range(151,181))
    test['prediction']=forecast(models[1],test.day,1)
    test['absolute_error']=(test.prediction-test.demand).abs()
    test[['day','demand','prediction','absolute_error']].to_csv('test.csv',index=False)
    print('Final MAE',test.absolute_error.mean())
