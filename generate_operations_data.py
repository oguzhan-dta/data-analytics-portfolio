from pathlib import Path
from datetime import date, timedelta, datetime, timezone
import random, math, json, csv, sqlite3, hashlib, argparse

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'outputs'
parser = argparse.ArgumentParser()
parser.add_argument('--output-dir',type=Path,default=OUT / 'portfolyo-kaynaklari')
args = parser.parse_args()
DATA = args.output_dir.resolve()
DATA.mkdir(parents=True, exist_ok=True)
rng = random.Random(74125)
qrows, arows, prows, mrows = [], [], [], []
products = ['0–5 mm', '5–12 mm', '12–22 mm', '22–32 mm']
plants = [('K01', 'Kuzey Konkasör', 215), ('K02', 'Vadi Konkasör', 175)]
mixes = [('Binder', [.36,.33,.25], .05,.01), ('Aşınma', [.42,.30,.22], .05,.01)]
stocks = {(p, prod): 1900 for p,_,_ in plants for prod in products}
rawstocks = {'Bitüm': 300.0, 'Filler': 80.0}
round2 = lambda v: round(v, 2)

for n in range(365):
 d = date(2025,1,1) + timedelta(days=n)
 ds, month = d.isoformat(), d.strftime('%Y-%m')
 open_day = d.weekday() != 6
 season = 1 + .10*math.sin((n-60)/365*2*math.pi)
 # Asphalt is modeled first; its aggregate demand feeds internal quarry transfers.
 asphalt_needs = [0.,0.,0.]
 active = 10 if open_day else 0
 fault = 3.6 if d.month == 9 and 15 <= d.day <= 19 else (rng.uniform(.15,1.1) if open_day else 0)
 downtime = round2(min(active, fault))
 runtime = round2(active-downtime)
 aplanned = round2(108*active*season)
 aactual = round2(108*runtime*rng.uniform(.88,1.02)*season)
 for mix, recipe, binder, filler in mixes:
  share = .56 if mix == 'Binder' else .44
  actual, plan = round2(aactual*share), round2(aplanned*share)
  needs = [round2(actual*x) for x in recipe]
  asphalt_needs = [round2(x+y) for x,y in zip(asphalt_needs, needs)]
  arows.append(dict(date=ds,month=month,plant='P01',plant_name='Ufuk Asfalt Plenti',mix=mix,plan_t=plan,actual_t=actual,
                    aggregate_0_5_t=needs[0],aggregate_5_12_t=needs[1],aggregate_12_22_t=needs[2],bitumen_t=round2(actual*binder),filler_t=round2(actual*filler)))
 for pid, pname, capacity in plants:
  hours = 10 if open_day else 0
  loss = (4.1 if pid == 'K01' and d.month == 7 and 7 <= d.day <= 12 else rng.uniform(.2,1.4)) if open_day else 0
  dt = round2(min(hours,loss)); run = round2(hours-dt)
  planned = round2(capacity*hours*season)
  actual = round2(capacity*run*rng.uniform(.87,.99)*season)
  for i,(prod,share) in enumerate(zip(products,[.36,.27,.24,.13])):
   p, a = round2(planned*share),round2(actual*share)
   transfer = round2(asphalt_needs[i]*(.65 if pid=='K01' else .35)) if i<3 else 0
   order = round2(p*rng.uniform(.51,.78)) if open_day else 0
   # Temporary dispatch restriction is an explicit fictional scenario, not a real event.
   fulfilment = .63 if pid=='K02' and d.month==11 and 10 <= d.day <= 15 else rng.uniform(.90,1.0)
   opening = stocks[(pid,prod)]
   available = round2(opening+a-transfer)
   assert available >= 0
   shipped = round2(min(available, order*fulfilment))
   close = round2(available-shipped)
   stocks[(pid,prod)] = close
   qrows.append(dict(date=ds,month=month,plant=pid,plant_name=pname,product=prod,plan_t=p,actual_t=a,
                     dispatch_plan_t=order,dispatch_t=shipped,internal_transfer_t=transfer,opening_t=opening,closing_t=close))
  subset = [r for r in qrows[-4:]]
  prows.append(dict(date=ds,month=month,plant=pid,plant_name=pname,process='Agrega',plan_t=round2(sum(x['plan_t'] for x in subset)),
                   actual_t=round2(sum(x['actual_t'] for x in subset)),scheduled_h=hours,runtime_h=run,downtime_h=dt,
                   downtime_reason='Konveyör arızası' if loss>=4 else ('Operasyonel duruşlar' if dt else 'Planlı tatil')))
 prows.append(dict(date=ds,month=month,plant='P01',plant_name='Ufuk Asfalt Plenti',process='Asfalt',
                  plan_t=round2(sum(x['plan_t'] for x in arows[-2:])),actual_t=round2(sum(x['actual_t'] for x in arows[-2:])),
                  scheduled_h=active,runtime_h=runtime,downtime_h=downtime,
                  downtime_reason='Brülör arızası' if fault>=3 else ('Operasyonel duruşlar' if downtime else 'Planlı tatil')))
 for mat,field,receipt_qty in [('Bitüm','bitumen_t',360),('Filler','filler_t',80)]:
  consumed = round2(sum(r[field] for r in arows[-2:]))
  opening=rawstocks[mat]
  received = receipt_qty if d.weekday()==0 else 0
  close=round2(opening+received-consumed)
  assert close>=0
  rawstocks[mat]=close
  mrows.append(dict(date=ds,month=month,material=mat,opening_t=opening,receipts_t=received,consumption_t=consumed,closing_t=close))

datasets={'crusher_daily':qrows,'asphalt_daily':arows,'plant_daily':prows,'raw_material_daily':mrows}
db=sqlite3.connect(DATA/'portfolio.sqlite')
for name,rows in datasets.items():
 with (DATA/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 db.execute(f'DROP TABLE IF EXISTS {name}')
 fields=','.join('"'+k+'" '+('REAL' if isinstance(v,(int,float)) else 'TEXT') for k,v in rows[0].items())
 db.execute(f'CREATE TABLE {name} ({fields})')
 db.executemany(f'INSERT INTO {name} VALUES ({",".join("?" for _ in rows[0])})',[tuple(r.values()) for r in rows])
db.commit()

sql='''-- SQLite 3. Kaynak: deterministik sentetik portfolyo kayıtları.
-- Bu sorgular portfolio.sqlite üzerinde çalıştırılmıştır.

-- 1. Konkasör üretim / sevkiyat: ay x tesis x ürün.
SELECT month,plant,product,SUM(plan_t) AS production_plan_t,SUM(actual_t) AS production_t,
 SUM(dispatch_plan_t) AS dispatch_plan_t,SUM(dispatch_t) AS dispatch_t,
 100.0*SUM(actual_t)/NULLIF(SUM(plan_t),0) AS production_attainment_pct,
 100.0*SUM(dispatch_t)/NULLIF(SUM(dispatch_plan_t),0) AS dispatch_attainment_pct
FROM crusher_daily GROUP BY month,plant,product;

-- 2. Genel tesisler: süreçler ayrı tutulur. Agrega + asfalt nihai çıktı olarak toplanmaz.
SELECT month,plant,process,SUM(plan_t) AS plan_t,SUM(actual_t) AS actual_t,
 SUM(scheduled_h) AS scheduled_h,SUM(runtime_h) AS runtime_h,SUM(downtime_h) AS downtime_h,
 100.0*SUM(runtime_h)/NULLIF(SUM(scheduled_h),0) AS runtime_share_pct
FROM plant_daily GROUP BY month,plant,process;

-- 3. Asfalt: reçete x ay. Tüketim senaryodaki sabit reçeteye dayanır. Kalite testi değildir.
SELECT month,mix,SUM(plan_t) AS plan_t,SUM(actual_t) AS actual_t,
 SUM(bitumen_t) AS bitumen_t,SUM(filler_t) AS filler_t,
 SUM(aggregate_0_5_t+aggregate_5_12_t+aggregate_12_22_t) AS aggregate_t
FROM asphalt_daily GROUP BY month,mix;

-- 4. Stok kapanışı bir akış değildir. Seçili dönemin son gününden alınır.
SELECT material,closing_t FROM raw_material_daily
WHERE date=(SELECT MAX(date) FROM raw_material_daily WHERE month='2025-12');
'''
(DATA/'analizler.sql').write_text(sql,encoding='utf-8')
for query in sql.split(';'):
 if query.strip(): db.execute(query).fetchall()

# Independent SQL reconciliation against Python-generated detail.
checks=[]
def check(label, good):
 checks.append({'check':label,'passed':bool(good)})
 assert good,label
check('Konkasör gün/tesis/ürün anahtarı benzersiz',len(qrows)==len({(r['date'],r['plant'],r['product']) for r in qrows}))
check('Stok hareket eşitliği',all(abs(r['opening_t']+r['actual_t']-r['dispatch_t']-r['internal_transfer_t']-r['closing_t'])<.011 for r in qrows))
check('Hammadde stok hareket eşitliği',all(abs(r['opening_t']+r['receipts_t']-r['consumption_t']-r['closing_t'])<.011 for r in mrows))
check('Planlı süre çalışma ve duruşa eşit',all(abs(r['scheduled_h']-r['runtime_h']-r['downtime_h'])<.011 for r in prows))
check('Negatif stok yok',all(r['closing_t']>=0 for r in qrows+mrows))
for d in sorted({r['date'] for r in arows}):
 aa=[r for r in arows if r['date']==d]
 qq=[r for r in qrows if r['date']==d]
 for product,field in zip(products[:3],['aggregate_0_5_t','aggregate_5_12_t','aggregate_12_22_t']):
  assert abs(sum(r['internal_transfer_t'] for r in qq if r['product']==product)-sum(r[field] for r in aa))<.011
check('İç transferler asfalt agrega tüketimine eşit',True)
for pid in ['K01','K02','P01']:
 actual=db.execute('SELECT SUM(actual_t) FROM plant_daily WHERE plant=?',(pid,)).fetchone()[0]
 detail=db.execute('SELECT SUM(actual_t) FROM '+('asphalt_daily' if pid=='P01' else 'crusher_daily')+' WHERE plant=?',(pid,)).fetchone()[0]
 check(pid+' detay / tesis toplamı eşit',abs(actual-detail)<.011)

queries={}
descriptions={'crusher_daily':'Konkasör üretim, dış sevkiyat ve iç transfer kayıtları','asphalt_daily':'Asfalt üretimi ve reçete bazlı tüketim kayıtları','plant_daily':'Tesis günlük üretim ve süre kayıtları','raw_material_daily':'Bitüm ve filler stok hareketleri'}
definitions={
 'crusher_daily':[{'label':'Üretim gerçekleşme','definition':'Seçili kapsamdaki toplam üretim / toplam üretim planı. Sıfır plan için oran hesaplanmaz.','formula':'SUM(actual_t) / SUM(plan_t)'},{'label':'Sevkiyat gerçekleşme','definition':'Dış sevkiyat / dış sevkiyat planı. Plente iç transferler bu orana dahil değildir.','formula':'SUM(dispatch_t) / SUM(dispatch_plan_t)'},{'label':'Dönem sonu stok','definition':'Seçili dönemin son günündeki tesis ve ürün stokları toplamı; günlük kapanışlar toplanmaz.'}],
 'asphalt_daily':[{'label':'Üretim gerçekleşme','definition':'Toplam asfalt üretimi / toplam asfalt üretim planı.','formula':'SUM(actual_t) / SUM(plan_t)'},{'label':'Bitüm ihtiyacı','definition':'Senaryoda her iki karışım için üretimin %5’i. Ticari veya mühendislik reçetesi değildir.'}],
 'plant_daily':[{'label':'Çalışma payı','definition':'Çalışma saati / planlı saat. OEE değildir; kalite ve ideal çevrim süresi ölçülmemiştir.','formula':'SUM(runtime_h) / SUM(scheduled_h)'},{'label':'Tesis üretimi','definition':'Agrega ve asfalt farklı üretim aşamalarıdır. Aynı malzemenin iki kez sayılmaması için nihai çıktı toplamı verilmez.'}],
 'raw_material_daily':[{'label':'Kapanış stoku','definition':'Son seçili günün açılış stoku + giriş − tüketim.'},{'label':'Stok kapsamı','definition':'Dönem sonu stok / seçili dönemin takvim günü başına ortalama tüketimi. Senaryo ortalamasıdır; talep tahmini değildir.'}]
}
for name,rows in datasets.items():
 queries[name]={'rows':rows,'source':{'label':descriptions[name], 'files':[name+'.csv'],
  'caveats':['Tamamen kurgusal işletme ve sentetik kayıtlar. Gerçek işveren verisi kullanılmadı. Dönem: 1 Ocak–31 Aralık 2025. Ölçü birimleri ton ve saattir. Pazar günleri planlı tatildir.'],
  'evidenceFlow':[{'title':'Üretim','detail':'generate_portfolio.py; Python random seed=74125; şirket verisi veya gerçek kayıt girdisi yok.'},{'title':'Doğrulama','detail':'SQLite sorguları çalıştırıldı; stok eşitlikleri, benzersiz anahtarlar, süreler ve tesis toplamları kontrol edildi.'}],
  'metricDefinitions':definitions[name]},
  'methods':[{'language':'text','code':'Dosya satırları günlük doğal ayrıntıda korunur. Ay, tesis ve ürün filtreleri uygulanır; oranlar toplam pay / toplam payda olarak yeniden hesaplanır. Stok için son seçili tarih alınır.'}]}
snapshot={'title':'Oğuzhan Şeker | Operations & Data Reporting','surface':'dashboard','status':'synthetic','buildStatus':'creating',
 'generatedAt':datetime.now(timezone.utc).isoformat(),'queries':queries,'filters':[]}
(DATA/'reviewed-snapshot.json').write_text(json.dumps(snapshot,ensure_ascii=False),encoding='utf-8')
(DATA/'dogrulama.json').write_text(json.dumps({'seed':74125,'period':['2025-01-01','2025-12-31'],'rows':{k:len(v) for k,v in datasets.items()},'checks':checks},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'rows':{k:len(v) for k,v in datasets.items()},'checks':checks},ensure_ascii=False,indent=2))
