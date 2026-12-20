"""Rebuild a synthetic retail customer study offline. Run python analysis.py."""
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import zipfile

rng = np.random.default_rng(42)
cities = ['Bengaluru','Mumbai','Delhi','Hyderabad','Pune','Chennai']
channels = ['Organic','Referral','Paid search','Social']
n = 1200
ids = np.arange(1,n+1)
channel = rng.choice(channels,n)
city = rng.choice(cities,n)
city[::23] = 'Bangalore'
raw = pd.DataFrame(dict(customer_id=ids,city=city,channel=channel))
raw.loc[::7,'city'] = ' '+raw.loc[::7,'city'].str.upper()+' '
raw.loc[::29,'city'] = None
raw = pd.concat([raw,raw.iloc[:16]],ignore_index=True)
orders = []
for i,ch in zip(ids,channel):
    first = int(rng.integers(0,365))
    repeat = rng.random() < [0.6,0.74,0.43,0.49][channels.index(ch)]
    days = [first]
    if repeat:
        for gap in rng.integers(12,95, size=int(rng.integers(1,8))):
            if days[-1]+gap >= 365: break
            days.append(days[-1]+gap)
    for day in days:
        orders.append([len(orders)+1,i,(pd.Timestamp('2025-01-01')+pd.Timedelta(days=int(day))).date().isoformat(),int(rng.lognormal(7.3,0.68))])
orders = pd.DataFrame(orders,columns=['order_id','customer_id','order_date','amount'])
orders.loc[::313,'amount'] *= 10
raw.to_csv('customers_raw.csv',index=False)
orders.to_csv('orders.csv',index=False)
sql = """WITH unique_customers AS (
  SELECT DISTINCT customer_id, city, channel FROM customers
)
SELECT c.customer_id, c.city, c.channel, o.order_id, o.order_date, o.amount
FROM unique_customers c JOIN orders o ON o.customer_id = c.customer_id
ORDER BY c.customer_id, o.order_date, o.order_id"""
Path('extract.sql').write_text(sql+';\n')
with sqlite3.connect(':memory:') as db:
    raw.to_sql('customers',db,index=False)
    orders.to_sql('orders',db,index=False)
    df = pd.read_sql_query(sql,db,parse_dates=['order_date'])
assert df.order_id.is_unique and len(df)==len(orders)
df.city = df.city.str.strip().str.title().replace({'Bangalore':'Bengaluru'}).fillna('Unknown')
q1,q3 = np.percentile(df.amount,[25,75])
limit = q3 + 1.5*(q3-q1)
df['flag'] = df.amount > limit
df.loc[df.flag].to_csv('review_orders.csv',index=False)
customers = df.groupby(['customer_id','city','channel'],as_index=False).agg(
    first=('order_date','min'),last=('order_date','max'),orders=('order_id','size'),
    spend=('amount','sum'),flags=('flag','sum'))
customers['repeat'] = customers.orders > 1
customers['days_since_last'] = (pd.Timestamp('2025-12-31')-customers['last']).dt.days
assert len(customers)==n and customers.spend.sum()==orders.amount.sum()
customers.to_csv('customers_clean.csv',index=False)
summary = customers.groupby('channel').agg(customers=('customer_id','size'),repeat_rate=('repeat','mean'),revenue=('spend','sum'))
summary.to_csv('channels.csv')
print(summary,limit,df.flag.sum(),len(df),customers.repeat.mean(),customers.spend.sum(),customers.spend.median())
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'font.size':10})
fig,axes=plt.subplots(1,2,figsize=(11,3.8),layout='constrained')
axes[0].hist(customers.spend,bins=np.geomspace(customers.spend.min(),customers.spend.max()+1,26),color='#087b70',edgecolor='white')
axes[0].set(xscale='log',title='Annual spend per customer',xlabel='INR (log scale)',ylabel='Customers')
rates=summary.repeat_rate.sort_values()*100
axes[1].barh(rates.index,rates,color='#5045a6')
axes[1].set(title='Repeat purchase rate',xlabel='Customers with 2+ orders (%)',xlim=(0,100))
for j,v in enumerate(rates): axes[1].text(v+1,j,f'{v:.1f}%',va='center')
fig.savefig('findings.png',dpi=140)
with zipfile.ZipFile('customer-analysis.zip','w',8) as z:
    for f in ['analysis.py','extract.sql','customers_raw.csv','orders.csv','customers_clean.csv','channels.csv','review_orders.csv','findings.png']:
        z.write(f)
