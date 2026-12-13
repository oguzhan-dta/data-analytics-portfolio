from pathlib import Path
from datetime import date,timedelta,datetime,timezone
from collections import defaultdict
from calendar import monthrange
from statistics import median
import random,json,csv,sqlite3,math,argparse

ROOT=Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser()
parser.add_argument('--output-dir',type=Path,default=ROOT/'outputs'/'hr-kaynaklari')
args=parser.parse_args()
DATA=args.output_dir.resolve();DATA.mkdir(parents=True,exist_ok=True)
R=random.Random(51827);CUT=date(2025,12,31);START=date(2025,1,1)
DEPTS=['Mühendislik','Ürün','Satış','Müşteri Başarısı','Operasyon','Kurumsal']
BANDS={1:(1600,2100,2600),2:(2400,3000,3600),3:(3500,4350,5200),4:(5100,6250,7400),5:(7200,8800,10400)}
E=[];EM=[];REQ=[];CAND=[];TRAIN=[];PERF=[]
def choose(seq,weights=None):return R.choices(seq,weights=weights,k=1)[0]
def iso(d):return d.isoformat() if d else None
def alive(e,d):return e['hire_date']<=iso(d) and (not e['exit_date'] or e['exit_date']>iso(d))
def add_emp(hire,dep=None):
 dep=dep or choose(DEPTS,[.30,.12,.22,.15,.15,.06]);level=choose([1,2,3,4,5],[.15,.30,.33,.17,.05]);mid=BANDS[level][1]
 factor={'Mühendislik':1.06,'Ürün':1.01,'Satış':.99,'Müşteri Başarısı':.97,'Operasyon':.93,'Kurumsal':1.0}[dep]
 salary=round(mid*factor*max(.75,min(1.26,R.gauss(1,.105))),2)
 promote=hire<date(2024,7,1) and level<5 and R.random()<.12
 e={'employee_id':f'E{len(E)+1:04d}','department':dep,'hire_date':iso(hire),'exit_date':None,'exit_type':None,'level_initial':f'L{level}',
    'fte':choose([1,.8],[.91,.09]),'base_salary_eur':salary,'promotion_date':'2025-10-01' if promote else None,'level_after':f'L{level+1}' if promote else f'L{level}'}
 E.append(e);return e

for i in range(420):add_emp(date(2021,1,1)+timedelta(days=R.randrange(1461)),choose(DEPTS,[.34,.10,.18,.16,.14,.08]))
for m in range(1,13):
 for _ in range([10,12,14,12,15,16,17,16,15,14,13,14][m-1]):add_emp(date(2025,m,R.randint(1,monthrange(2025,m)[1])))
# Exit events remain person-level and effective from the first inactive date.
for m in range(1,13):
 for _ in range([6,7,8,7,8,9,10,9,8,8,7,7][m-1]):
  d=date(2025,m,R.randint(1,monthrange(2025,m)[1]));pool=[e for e in E if alive(e,d) and date.fromisoformat(e['hire_date'])<d-timedelta(days=14)]
  weights=[{'Mühendislik':1,'Ürün':.8,'Satış':1.8,'Müşteri Başarısı':1.2,'Operasyon':1.6,'Kurumsal':.8}[e['department']]*(1.7 if (d-date.fromisoformat(e['hire_date'])).days<180 else 1) for e in pool]
  e=choose(pool,weights);e['exit_date']=iso(d);e['exit_type']=choose(['Gönüllü','İşveren kaynaklı','Diğer'],[.75,.19,.06])

for m in range(1,13):
 first=date(2025,m,1);last=date(2025,m,monthrange(2025,m)[1]);days=(last-first).days+1
 for e in E:
  hire=date.fromisoformat(e['hire_date']);exit=date.fromisoformat(e['exit_date']) if e['exit_date'] else date(9999,1,1)
  lo=max(first,hire);hi=min(last+timedelta(days=1),exit)
  active_days=max(0,(hi-lo).days)
  exit_event=e['exit_date'] is not None and first<=exit<=last
  if not active_days and not exit_event:continue
  workdays=sum((lo+timedelta(days=i)).weekday()<5 for i in range(active_days))
  level=int(e['level_after'][1:]) if e['promotion_date'] and e['promotion_date']<=iso(last) else int(e['level_initial'][1:])
  base=e['base_salary_eur']*(1.04 if m>=4 and hire<date(2025,4,1) else 1)
  if level>int(e['level_initial'][1:]):base=max(base*1.14,BANDS[level][0]*1.015)
  base=round(base,2);scheduled=round(workdays*8*e['fte'],2)
  leave=min(scheduled,choose([0,8,16,24],[.58,.23,.14,.05])*e['fte'])
  chance={'Mühendislik':.13,'Ürün':.10,'Satış':.18,'Müşteri Başarısı':.20,'Operasyon':.29,'Kurumsal':.13}[e['department']]
  absence=0
  if R.random()<chance:absence=min(scheduled-leave,choose([4,8,16,24],[.30,.43,.22,.05])*e['fte'])
  # A fictional operations capacity pattern creates inspectable differences, not causal claims.
  overtime=round(max(0,R.gauss(10 if e['department']=='Operasyon' and m in [7,8,9] else 4,3)),1)
  EM.append({'employee_id':e['employee_id'],'month':f'2025-{m:02d}','department':e['department'],'level':f'L{level}','fte':e['fte'],
   'active_days':active_days,'month_days':days,'end_active':int(alive(e,last)),'opening_active':int(alive(e,first-timedelta(days=1))),
   'hire_flag':int(first<=hire<=last),'exit_flag':int(e['exit_date'] is not None and first<=exit<=last),
   'voluntary_exit':int(e['exit_type']=='Gönüllü' and first<=exit<=last),'salary_fte_eur':base,'salary_midpoint_eur':BANDS[level][1],
   'payroll_eur':round(base*e['fte']*active_days/days,2),'scheduled_h':scheduled,'planned_leave_h':leave,'absence_h':absence,
   'worked_h':round(scheduled-leave-absence,2),'overtime_h':overtime})

# Recruitments link to hires, but funnel reporting uses requisition-open cohorts.
for e in [e for e in E if e['hire_date']>='2025-01-01']:
 hire=date.fromisoformat(e['hire_date']);accepted=hire-timedelta(days=R.randint(7,18));opened=accepted-timedelta(days=R.randint(22,72))
 req={'requisition_id':f'R{len(REQ)+1:04d}','department':e['department'],'level':e['level_initial'],'opened_date':iso(opened),'accepted_date':iso(accepted),'start_date':iso(hire),'employee_id':e['employee_id'],'status':'Doldu'}
 REQ.append(req)
for i in range(30):
 opened=date(2025,R.randint(1,12),R.randint(1,25));dep=choose(DEPTS)
 REQ.append({'requisition_id':f'R{len(REQ)+1:04d}','department':dep,'level':f'L{R.randint(1,4)}','opened_date':iso(opened),'accepted_date':None,'start_date':None,'employee_id':None,'status':'Açık'})
SOURCES=['Profesyonel ağ','Kariyer sitesi','Çalışan referansı','İş platformu','Ajans','Üniversite']
for req in REQ:
 opened=date.fromisoformat(req['opened_date']);accepted=date.fromisoformat(req['accepted_date']) if req['accepted_date'] else None
 mature= int(date(2025,1,1)<=opened<=date(2025,9,30))
 winner_source=choose(SOURCES,[.25,.13,.28,.18,.12,.04])
 for i in range(R.randint(12,29)):
  winner=i==0 and accepted is not None
  source=winner_source if winner else choose(SOURCES,[.34,.17,.08,.26,.09,.06])
  if winner:
   dates=[accepted-timedelta(days=19),accepted-timedelta(days=15),accepted-timedelta(days=8),accepted-timedelta(days=3),accepted,date.fromisoformat(req['start_date'])]
   maxstage=5
  else:
   until=min(CUT,accepted-timedelta(days=4) if accepted else opened+timedelta(days=35))
   applied=opened+timedelta(days=R.randint(0,max(0,min(16,(until-opened).days))))
   maxstage=choose([0,1,2,3],[.48,.29,.18,.05])
   dates=[applied]
   for j in range(1,6):dates.append(dates[-1]+timedelta(days=R.randint(3,8)))
  rec={'candidate_id':f'C{len(CAND)+1:05d}','requisition_id':req['requisition_id'],'department':req['department'],'source':source,'mature_cohort':mature,'employee_id':req['employee_id'] if winner else None}
  observed_limit=CUT if winner or accepted is None else min(CUT,accepted)
  for j,key in enumerate(['applied_date','screen_date','interview_date','offer_date','accepted_date','start_date']):rec[key]=iso(dates[j]) if j<=maxstage and dates[j]<=observed_limit else None
  rec['month']=rec['applied_date'][:7] if rec['applied_date'] else iso(opened)[:7]
  CAND.append(rec)

# Performance is a synthetic score, not a prediction or evaluation of actual people.
for e in E:
 if alive(e,CUT) and e['hire_date']<='2025-09-30':
  last=next(r for r in EM if r['employee_id']==e['employee_id'] and r['month']=='2025-12')
  rating=choose([1,2,3,4,5],[.04,.13,.49,.27,.07]);okr=round(max(.35,min(1.2,R.gauss(.68+rating*.055,.09))),3)
  PERF.append({'employee_id':e['employee_id'],'department':e['department'],'level':last['level'],'review_period':'2025','rating':rating,'okr_attainment':okr})
 for title,month,due_days,prob in [('Veri okuryazarlığı',3,60,.86),('İş birliği',7,45,.81),('Yönetici gelişimi',9,75,.76)]:
  enrolled=date(2025,month,10)
  if not alive(e,enrolled):continue
  if title=='Yönetici gelişimi' and int(e['level_initial'][1:])<4:continue
  due=enrolled+timedelta(days=due_days);completed=enrolled+timedelta(days=R.randint(10,due_days+25)) if R.random()<prob else None
  if completed and (completed>CUT or (e['exit_date'] and iso(completed)>=e['exit_date'])):completed=None
  TRAIN.append({'assignment_id':f'T{len(TRAIN)+1:04d}','employee_id':e['employee_id'],'department':e['department'],'course':title,'enrolled_date':iso(enrolled),'due_date':iso(due),'completed_date':iso(completed),'completed':int(completed is not None),'on_time':int(completed is not None and completed<=due),'eligible':int(due<=CUT)})

PLAN=[]
growth=[32,9,14,13,12,10]
for dep,g in zip(DEPTS,growth):
 base=sum(alive(e,date(2024,12,31)) and e['department']==dep for e in E)
 for m in range(1,13):PLAN.append({'month':f'2025-{m:02d}','department':dep,'headcount_plan':base+round(g*m/12)})

tables={'employees':E,'employee_month':EM,'requisitions':REQ,'candidates':CAND,'training':TRAIN,'performance':PERF,'headcount_plan':PLAN}
db=sqlite3.connect(DATA/'hr_portfolio.sqlite')
for name,rows in tables.items():
 with (DATA/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 db.execute('DROP TABLE IF EXISTS '+name)
 fields=','.join('"'+k+'" '+('REAL' if isinstance(v,(int,float)) else 'TEXT') for k,v in rows[0].items())
 db.execute('CREATE TABLE '+name+' ('+fields+')')
 db.executemany('INSERT INTO '+name+' VALUES ('+','.join('?' for k in rows[0])+')',[list(r.values()) for r in rows])
db.commit()
checks=[]
def check(name,ok):assert ok,name;checks.append({'check':name,'passed':bool(ok)})
check('Çalışan anahtarları benzersiz',len(E)==len({r['employee_id'] for r in E}))
check('Çalışan-ay anahtarları benzersiz',len(EM)==len({(r['employee_id'],r['month']) for r in EM}))
check('Süreler uzlaşıyor',all(abs(r['scheduled_h']-r['planned_leave_h']-r['absence_h']-r['worked_h'])<.011 for r in EM))
check('Negatif süre yok',all(r[k]>=0 for r in EM for k in ['scheduled_h','absence_h','worked_h','overtime_h']))
for dep in DEPTS:
 for m in range(1,13):
  first=date(2025,m,1);last=date(2025,m,monthrange(2025,m)[1]);baseline=sum(alive(e,first-timedelta(days=1)) and e['department']==dep for e in E)
  hired=sum(e['department']==dep and iso(first)<=e['hire_date']<=iso(last) for e in E)
  exited=sum(e['department']==dep and e['exit_date'] is not None and iso(first)<=e['exit_date']<=iso(last) for e in E)
  actual=sum(alive(e,last) and e['department']==dep for e in E)
  check(f'{dep} / {m:02d} kadro hareketi',baseline+hired-exited==actual)
stagekeys=['applied_date','screen_date','interview_date','offer_date','accepted_date','start_date']
check('Aday aşamaları sıralı ve iç içe',all(all(not r[k] or (r[stagekeys[i-1]] and r[k]>=r[stagekeys[i-1]]) for i,k in enumerate(stagekeys) if i) for r in CAND))
req_index={r['requisition_id']:r for r in REQ}
check('Aday aşamaları ilan açılışından sonra',all(r['applied_date']>=req_index[r['requisition_id']]['opened_date'] for r in CAND))
check('Kapanan ilanda diğer adaylar sonradan ilerlemez',all(not req_index[r['requisition_id']]['accepted_date'] or r['employee_id'] or all(not r[k] or r[k]<=req_index[r['requisition_id']]['accepted_date'] for k in stagekeys) for r in CAND))
check('İşe başlayan adaylar çalışan kayıtlarına bağlı',sum(bool(r['start_date']) for r in CAND)==sum(e['hire_date']>='2025-01-01' for e in E))
check('Ücret bantları pozitif',all(r['salary_fte_eur']>0 and r['salary_midpoint_eur']>0 for r in EM))

defs={
 'employees':[{'label':'Kadro','definition':'İlgili tarihte işe giriş tarihi gelmiş ve çıkış tarihi henüz gelmemiş çalışan sayısı. Çıkış tarihi ilk pasif gündür.'},{'label':'90 gün tutunma','definition':'Tam 90 günlük gözlem süresi dolan işe giriş kohortunda 90. günde aktif kalanların payı. Henüz olgunlaşmamış ay hücreleri boştur.'}],
 'employee_month':[{'label':'Çalışan devir oranı','definition':'Dönemdeki çıkış / dönemin günlük ortalama kadrosu. Ortalama kadro = aktif kişi-gün / kapsanan takvim günü. Kişi bazındadır, FTE değildir.'},{'label':'Plansız devamsızlık','definition':'Plansız devamsızlık saati / planlı çalışma saati. Planlı izin ayrı tutulur.'},{'label':'Brüt temel ücret','definition':'Aylık tam zamanlı temel ücret × FTE × ay içindeki aktif takvim günü / ayın takvim günü. Prim ve işveren ek maliyetleri hariç. Tüm tutarlar kurgusal EUR.'},{'label':'Compa-ratio','definition':'Tam zamanlı aylık temel ücret / ilgili seviye ücret bandının orta noktası.'}],
 'requisitions':[{'label':'Time to fill','definition':'İlan açılışından teklif kabulüne kadar takvim günü. Açık ilanlar medyana dahil edilmez; açık ilan yaşı ayrıca gösterilir.'}],
 'candidates':[{'label':'İşe alım hunisi','definition':'2025 Ocak-Eylül açılan ilanlara bağlı başvuruların 31 Aralık durumudur. Aşama sayıları iç içe kümülatif sayımlardır.'},{'label':'Teklif kabul oranı','definition':'Teklif kabul eden aday / teklif alan aday. Başvuru ve aşama tarihleri kayıtlıdır.'}],
 'training':[{'label':'Eğitim tamamlama','definition':'Son tarihi 31 Aralık veya önce olan atamalarda tamamlanan / atanan eğitim. Zamanında tamamlama, tamamlanma tarihinin son tarihini aşmamasını gerektirir.'}],
 'performance':[{'label':'Performans','definition':'31 Aralıkta aktif ve en geç 30 Eylülde işe girmiş kişilerin kurgusal 1-5 değerlendirme puanı. Gerçek kişi değerlendirmesi veya tahmini değildir.'},{'label':'OKR gerçekleşme','definition':'Kurgusal hedef gerçekleşme oranı. %100 üzeri değerler hedef aşımını gösterir.'}],
 'headcount_plan':[{'label':'Kadro planı','definition':'Departmanların başlangıç kadrosu üzerine aylık dağıtılmış kurgusal büyüme hedefi. Gerçek kurum planı değildir.'}]
}
queries={}
for name,rows in tables.items():
 sql='SELECT * FROM '+name
 check(name+' SQL satır sayısı',len(db.execute(sql).fetchall())==len(rows))
 queries[name]={'rows':rows,'source':{'label':'Asteron Digital / '+name,'tables':[name],'files':[name+'.csv'],'sql':sql,'caveats':['Tamamen sentetik şirket, kişi ve işlem kayıtları. Veri dönemi 2025. Gerçek çalışan verisi yoktur.'],
 'metricDefinitions':defs[name],'evidenceFlow':[{'title':'Sentetik veri üretimi','detail':'generate_hr_portfolio.py; seed=51827; şirket verisi girdisi yok.'},{'title':'Kontrol','detail':'Çalışan hareketleri, aday aşama sırası, kişi-ay anahtarları ve ücret/süre hesapları kontrol edildi.'}]},
 'methods':[{'language':'text','code':'Tarih sınırları dahil işe giriş ve ilk pasif gün olan çıkış tarihine göre aktiflik hesaplanır. Kadro stok, giriş/çıkış akıştır. Dönem oranları toplam pay ve doğru toplam paydadan yeniden hesaplanır.'}]}
snapshot={'title':'Oğuzhan Şeker / HR Analytics','surface':'dashboard','status':'synthetic','buildStatus':'creating','generatedAt':datetime.now(timezone.utc).isoformat(),'queries':queries,
 'filters':[{'id':'department','label':'Departman','field':'department','defaultValue':'all','queryIds':list(queries)},{'id':'month','label':'Dönem','field':'month','defaultValue':'all','queryIds':['employee_month','headcount_plan']}]}
(DATA/'reviewed-snapshot.json').write_text(json.dumps(snapshot,ensure_ascii=False),encoding='utf-8')
(DATA/'dogrulama.json').write_text(json.dumps({'seed':51827,'checks':checks,'rows':{k:len(v) for k,v in tables.items()}},ensure_ascii=False,indent=2),encoding='utf-8')
summary={'opening_hc':sum(alive(e,date(2024,12,31)) for e in E),'closing_hc':sum(alive(e,CUT) for e in E),'hires':sum(e['hire_date']>='2025-01-01' for e in E),'exits':sum(bool(e['exit_date']) for e in E),'rows':{k:len(v) for k,v in tables.items()},'checks':len(checks)}
(DATA/'ozet.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
