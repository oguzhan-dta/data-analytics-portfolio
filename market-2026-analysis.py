from pathlib import Path
from datetime import datetime,date
import json,math,csv,sqlite3,hashlib,argparse
import numpy as np
import pandas as pd

parser=argparse.ArgumentParser(description='Reproduce the 2026 Turkey gold / FX analysis from archived source observations.')
parser.add_argument('--input-dir',type=Path,default=Path(__file__).resolve().parent/'market2026')
parser.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parent/'market2026'/'analysis')
a=parser.parse_args();D=a.input_dir;O=a.output_dir;O.mkdir(parents=True,exist_ok=True)
TROY=31.1034768
gold=json.loads((D/'raw/kitco-daily.json').read_text(encoding='utf-8'))
fx=json.loads((D/'fx-fetch.json').read_text(encoding='utf-8'))
assert not fx['failures'],fx['failures']
g=pd.DataFrame(gold['data']);f=pd.DataFrame(fx['rows'])
assert not g.date.duplicated().any() and not f.date.duplicated().any()
assert ((g.low<=g.close)&(g.close<=g.high)&(g.low>0)).all()
assert (f.usdtry_sell>=f.usdtry_buy).all() and (f.usdtry_buy>0).all()
g=g.rename(columns={'close':'gold_usd_oz','high':'gold_usd_high','low':'gold_usd_low'})
d=g.merge(f,on='date',how='inner',validate='one_to_one').sort_values('date').reset_index(drop=True)
assert d.iloc[0].date=='2025-12-31' and d.iloc[-1].date=='2026-12-11'
assert (d.date<='2026-12-11').all()
d['gold_try_g']=d.gold_usd_oz*d.usdtry_sell/TROY
d['quarter']=pd.to_datetime(d.date).dt.to_period('Q').astype(str)
d['month']=d.date.str[:7]
keys=['gold_try_g','usdtry_sell','gold_usd_oz']
for k in keys:
 d[k+'_ret']=d[k].pct_change()
 d[k+'_logret']=np.log(d[k]/d[k].shift())
 d[k+'_index']=100*d[k]/d.iloc[0][k]
 d[k+'_dd']=d[k]/d[k].cummax()-1
 d[k+'_vol20']=d[k+'_ret'].rolling(20,min_periods=20).std(ddof=1)
d['correlation40']=d.gold_usd_oz_ret.rolling(40,min_periods=40).corr(d.usdtry_sell_ret)
d['days_since_previous']=pd.to_datetime(d.date).diff().dt.days
def finite(v):
 if isinstance(v,(np.floating,float)):return None if not math.isfinite(v) else float(v)
 if isinstance(v,np.integer):return int(v)
 if isinstance(v,dict):return {str(k):finite(w) for k,w in v.items()}
 if isinstance(v,list):return [finite(w) for w in v]
 return v
def period(start,end,name):
 ids=d.index[(d.date>=start)&(d.date<=end)].tolist()
 assert ids and ids[0]>0,(start,end)
 base=d.loc[ids[0]-1];p=d.loc[ids];path=d.loc[[ids[0]-1]+ids]
 out={'name':name,'start':start,'end':str(p.iloc[-1].date),'base_date':str(base.date),'n':len(p),'metrics':{}}
 for k in keys:
  values=path[k];r=p[k+'_ret'];ratio=p.iloc[-1][k]/base[k]-1
  dd=values/values.cummax()-1;trough=int(dd.idxmin());peak=int(values.loc[:trough].idxmax())
  out['metrics'][k]={'base':float(base[k]),'close':float(p.iloc[-1][k]),'return':float(ratio),'change':float(p.iloc[-1][k]-base[k]),'mean':float(p[k].mean()),'minimum':float(p[k].min()),'minimum_date':str(p.loc[p[k].idxmin()].date),'maximum':float(p[k].max()),'maximum_date':str(p.loc[p[k].idxmax()].date),'std_return':float(r.std(ddof=1)),'positive':int((r>0).sum()),'negative':int((r<0).sum()),'flat':int((r==0).sum()),'best_return':float(r.max()),'best_date':str(p.loc[r.idxmax()].date),'worst_return':float(r.min()),'worst_date':str(p.loc[r.idxmin()].date),'mdd':float(dd.min()),'peak_date':str(d.loc[peak].date),'trough_date':str(d.loc[trough].date),'p05':float(r.quantile(.05)),'median_return':float(r.median()),'p95':float(r.quantile(.95))}
  assert math.isclose(float(np.prod(1+r)-1),ratio,abs_tol=1e-10)
  assert int((r>0).sum()+(r<0).sum()+(r==0).sum())==len(p)
 ru=out['metrics']['gold_usd_oz']['return'];rf=out['metrics']['usdtry_sell']['return'];rt=out['metrics']['gold_try_g']['return']
 out['decomposition']={'gold_usd':ru,'fx':rf,'interaction':ru*rf,'gold_try':rt}
 assert math.isclose(ru+rf+ru*rf,rt,abs_tol=1e-10)
 out['return_difference_pp']=100*(rt-rf)
 out['relative_to_usd']=((1+rt)/(1+rf)-1)
 assert math.isclose(out['relative_to_usd'],ru,abs_tol=1e-10)
 out['return_correlation']=float(p.gold_usd_oz_ret.corr(p.usdtry_sell_ret))
 return out
quarters=[]
for q in range(1,5):
 start=f'2026-{1+(q-1)*3:02d}-01';end=['2026-03-31','2026-06-30','2026-09-30','2026-12-11'][q-1]
 quarters.append(period(start,end,f'Q{q}'))
months=[]
for m in range(1,13):
 start=f'2026-{m:02d}-01';ids=d.index[(d.month==start[:7])].tolist()
 if ids:months.append(period(start,str(d.loc[ids[-1]].date),start[:7]))
year=period('2026-01-01','2026-12-11','2026 YTD')
for k in keys:
 chain=np.prod([1+q['metrics'][k]['return'] for q in quarters])-1
 assert math.isclose(chain,year['metrics'][k]['return'],abs_tol=1e-10)
records=json.loads(d.to_json(orient='records'));clean=finite(records)
summary=finite({'cutoff':'2026-12-11','as_of':'2026-12-13','base_date':'2025-12-31','troy_grams':TROY,'quarters':quarters,'months':months,'year':year,'coverage':{'gold_rows_total':len(g),'fx_rows_total':len(f),'common_rows_including_base':len(d),'common_2026':len(d)-1,'gold_unmatched_dates':g[~g.date.isin(f.date)].date.tolist(),'fx_unmatched_dates':f[~f.date.isin(g.date)].date.tolist(),'common_returns_longer_than_3_calendar_days':d[(d.days_since_previous>3)&(d.date>='2026-01-01')][['date','days_since_previous']].to_dict('records')},'series_labels':{'gold_try_g':'Referans gram altın (TL/g)','usdtry_sell':'TCMB USD/TRY döviz satış','gold_usd_oz':'Kitco ons altın (USD/ons)'},'calculation_notes':['Gram altın = Kitco NY günlük kapanışı × aynı tarihli TCMB döviz satış / 31.1034768; doğrudan işlem yapılabilir kuyumcu kotasyonu değildir.','İki kaynak aynı takvim tarihine göre eşleşir; TCMB 15:30 ve Kitco NY kapanışı eşzamanlı değildir.','Tatil veya eksik fiyat ileri doldurulmaz. Getiriler ardışık ortak gözlemler arasındadır; bazı aralıklar birden çok işlem günü kapsar.','Oynaklık: eşleşen gözlem aralığı basit getirilerinin örnek standart sapması, ddof=1. Yıllıklandırılmaz.','Zirveden düşüş, dönem öncesi baz tarihini içeren eşleşmiş kapanış patikasından hesaplanır; gün içi maksimum kayıp değildir.','Getiriler nominaldir; faiz, TÜFE, komisyon, vergi, kuyumcu primi ve işlem makası dahil değildir.','Q4 11 Aralık 2026 ile sınırlıdır. Tam çeyrek veya yıl sonu sonucu değildir.']})
(O/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
(O/'daily.json').write_text(json.dumps(clean,ensure_ascii=False,allow_nan=False),encoding='utf-8')
d.to_csv(O/'daily_prices_and_returns.csv',index=False,encoding='utf-8-sig')
f.to_csv(O/'tcmb_usdtry.csv',index=False,encoding='utf-8-sig');g.to_csv(O/'kitco_gold_usd.csv',index=False,encoding='utf-8-sig')
with sqlite3.connect(O/'market_2026.sqlite') as db:
 d.to_sql('daily',db,index=False,if_exists='replace')
 flat=[]
 for p in quarters+months+[year]:
  for k,v in p['metrics'].items():flat.append({'period':p['name'],'base_date':p['base_date'],'end_date':p['end'],'observations':p['n'],'series':k,**v})
 pd.DataFrame(flat).to_sql('period_metrics',db,index=False,if_exists='replace')
 db.execute('CREATE UNIQUE INDEX IF NOT EXISTS daily_date ON daily(date)')
 db.execute('CREATE UNIQUE INDEX IF NOT EXISTS period_series ON period_metrics(period,series)')
 assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
query='''-- Historical observations, not a forecast. Prices are nominal.
-- The derived gram reference combines asynchronous same-date observations.
SELECT period,series,base_date,end_date,observations,base,close,
  100.0*return AS return_pct,100.0*mdd AS max_drawdown_pct,
  100.0*std_return AS interval_volatility_pct
FROM period_metrics WHERE period IN ('Q1','Q2','Q3','Q4','2026 YTD');

-- Exact arithmetic bridge. Components are percentage-point contributions.
WITH r AS (
 SELECT period,
 MAX(CASE WHEN series='gold_try_g' THEN return END) AS gram_return,
 MAX(CASE WHEN series='gold_usd_oz' THEN return END) AS ounce_return,
 MAX(CASE WHEN series='usdtry_sell' THEN return END) AS fx_return
 FROM period_metrics GROUP BY period)
SELECT period,100*ounce_return AS ounce_pp,100*fx_return AS fx_pp,
 100*ounce_return*fx_return AS interaction_pp,100*gram_return AS gram_pct,
 gram_return-(ounce_return+fx_return+ounce_return*fx_return) AS residual
FROM r;

-- No forward fill: one row for each shared observation date.
SELECT month,COUNT(*) AS observations,
 AVG(gold_try_g) AS average_reference_gram_try,
 AVG(usdtry_sell) AS average_usdtry,
 SUM(CASE WHEN gold_try_g_ret>0 THEN 1 ELSE 0 END) AS gram_up_intervals
FROM daily WHERE date>='2026-01-01' GROUP BY month;
'''
(O/'analysis.sql').write_text(query,encoding='utf-8')
with sqlite3.connect(O/'market_2026.sqlite') as db:
 for stmt in query.split(';'):
  if any(x.strip() and not x.lstrip().startswith('--') for x in stmt.splitlines()):db.execute(stmt).fetchall()
verification={'checks':['unique dates and one-to-one join','positive prices and valid daily ranges','strict 2026 cutoff','compounded returns reconcile to endpoints','quarter chain reconciles to YTD','gram decomposition residual below 1e-10','relative gram/USD return equals ounce return','positive + negative + flat intervals reconcile','SQLite integrity and SQL queries'],'counts':summary['coverage'],'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in O.iterdir() if p.is_file()}}
(O/'validation.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'coverage':summary['coverage'],'quarter_returns':[{p['name']:{k:round(p['metrics'][k]['return']*100,3) for k in keys}} for p in quarters],'year_returns':{k:round(year['metrics'][k]['return']*100,3) for k in keys},'year_mdd':{k:round(year['metrics'][k]['mdd']*100,3) for k in keys}},ensure_ascii=False,indent=2))
