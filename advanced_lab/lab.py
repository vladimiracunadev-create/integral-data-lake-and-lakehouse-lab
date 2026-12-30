"""Pipelines ejecutables. REAL = tecnología local real con datos sintéticos de
escala mayor; puntos de conexión a infraestructura externa están en optional/.
No se atribuyen a una simulación garantías de un sistema distribuido.
"""
from __future__ import annotations
import csv, gzip, hashlib, hmac, io, json, math, sqlite3, statistics, threading, time, zipfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

import pyarrow as pa
import pyarrow.parquet as pq
from openpyxl import Workbook
from pypdf import PdfReader
from lake_lab import pipeline as base

ROOT=Path(__file__).resolve().parents[1]
CASES={f'{i:02d}':name for i,name in enumerate([
'Archivo CSV','API REST','SQL y CDC','Eventos','Excel','Integración SQL',
'ERP / CRM','Formatos y archivos','API y webhook','SQL incremental','IoT y mensajería',
'Object storage, particiones y compactación','Lakehouse y versiones','Gobierno, seguridad y calidad',
'Orquestación y recuperación','Data Warehouse y BI','Machine Learning','Documentos no estructurados',
'Recuperación RAG','Geodatos','Serving y reverse ETL','Logs y observabilidad','Caso integrador'],1)}

def json_bytes(v): return (json.dumps(v,ensure_ascii=False,sort_keys=True,default=str)+'\n').encode()
def json_read(path): return json.loads(path.read_text())
def write(path,b): base.atomic_write(path,b)
def jwrite(path,v): write(path,json_bytes(v))
def rows(path): return pq.read_table(path).to_pylist()
def source(path,b): write(path,b);return path
def csv_bytes(records):
    b=io.StringIO(); w=csv.DictWriter(b,fieldnames=list(records[0]));w.writeheader();w.writerows(records);return b.getvalue().encode()
def sqlquery(db,q): 
    c=db.execute(q);return [dict(zip([d[0] for d in c.description],r)) for r in c.fetchall()]
def path_table(root,case):return root/'silver'/case/'part.parquet'
def rawcapture(root,case,name,blob):
    return base.raw(root,case,name,blob)
def publish(root,case,records,schema,bronze,rejected,metrics):
    """Publicar Parquet tipado + auditoría; Bronze conserva ubicación y hash."""
    base.jsonl_out(root/'bronze'/case/'records.jsonl',bronze)
    base.jsonl_out(root/'quarantine'/case/'records.jsonl',rejected)
    p=path_table(root,case);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix('.tmp');pq.write_table(pa.Table.from_pylist(records,schema=schema),tmp);tmp.replace(p)
    report={'case':case,'bronze':len(bronze),'silver':len(records),'rejected':len(rejected),**metrics}
    jwrite(root/'audit'/f'{case}.json',report);print(json.dumps(report,ensure_ascii=False,default=str))
    return report
def env(r,n,o):return base.envelope(r,str(n),o)
def contract(fields):return pa.schema(fields)
def basic(root,case,raw_name,blob,original,normalized,schema,metrics=None,rejects=None):
    origin=rawcapture(root,case,raw_name,blob)
    bronze=[env(r,i+1,origin) for i,r in enumerate(original)]
    return publish(root,case,normalized,schema,bronze,rejects or [],metrics or {})

def synthetic_base(root,profile):
    """La segunda instancia ejecuta los casos base con más datos y una API HTTP real local."""
    if profile=='demo':return ROOT/'data'
    d=root/'sources'/'original';d.mkdir(parents=True,exist_ok=True)
    payments=[{'payment_id':f'P{i:04}','card_id':['A','C','B'][i%3],'route_id':f'R{1+i%5:02}','paid_at':f'2026-12-{1+i%28:02}T10:00:00Z','amount_clp':700+50*(i%4)} for i in range(1,301)]
    payments += [payments[0],{**payments[1],'payment_id':'BAD','amount_clp':'invalid'}]
    source(d/'fare_payments.csv',csv_bytes(payments))
    for page in range(1,11):
        items=[{'observation_id':f'O{i:04}','route_id':f'R{1+i%5:02}','observed_at':f'2026-12-{1+i%28:02}T10:00:00Z','occupancy':10+i%40} for i in range((page-1)*20+1,page*20+1)]
        jwrite(d/'api'/f'page-{page}.json',{'items':items,'next':f'page-{page+1}.json' if page<10 else None})
    events=[{'event_id':f'E{i:04}','route_id':f'R{1+i%5:02}','event_time':(datetime(2026,12,1,tzinfo=timezone.utc)+timedelta(minutes=i)).isoformat(),'event_type':'boarding'} for i in range(250)]
    events+=[events[-1],{**events[0],'event_id':'LATE'}]
    base.jsonl_out(d/'boarding_events.jsonl',events)
    w=Workbook();s=w.active;s.title='v1';s.append(['route_id','name','operator'])
    for i in range(1,6):s.append([f'R{i:02}',f'Recorrido {i}',f'OP{1+i%2}'])
    s=w.create_sheet('v2');s.append(['route_code','route_name','operator_id','active','note']);s.append(['R02','Recorrido 2 actualizado','OP1',True,'actualización'])
    w.save(d/'routes.xlsx')
    return d
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def local_get_server(directory,fn):
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(directory)))
    t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
    try:return fn(f'http://127.0.0.1:{server.server_port}/')
    finally:server.shutdown();server.server_close();t.join()
def original(root,profile,case):
    path=root/'base';d=synthetic_base(root,profile)
    choices={'01':'csv','02':'api','03':'cdc','04':'stream','05':'excel','06':'gold'}
    if case=='02' and profile=='real':
        return local_get_server(d/'api',lambda url:base.run_case('api',d,path,url))
    if case=='03' and profile=='real':
        db=path/'source_simulation'/'cards.sqlite';base.prepare_source_db(db)
        with sqlite3.connect(db) as c:
            c.executemany("INSERT OR IGNORE INTO cards VALUES (?,'active')",[(f'X{i:03}',) for i in range(100)])
    return base.run_case(choices[case],d,path)
def records_count(profile,demo=4,real=240):return demo if profile=='demo' else real

def erp_crm(root,profile):
    """Obtener ERP relacional + exportación CRM JSON anidada; grano pedido."""
    n=records_count(profile,6,360); db=root/'sources'/'erp.sqlite';db.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(db) as c:
        c.executescript('DROP TABLE IF EXISTS orders; CREATE TABLE orders(id TEXT PRIMARY KEY,customer_id TEXT,amount INTEGER);')
        c.executemany('INSERT INTO orders VALUES (?,?,?)',[(f'OR{i:04}',f'C{i%6}',1000+100*(i%9)) for i in range(n)])
        orders=sqlquery(c,'SELECT * FROM orders ORDER BY id')
    customers=[{'id':f'C{i}','profile':{'segment':['empresa','persona'][i%2]}} for i in range(6)]
    oo=rawcapture(root,'07','erp-export.json',json_bytes(orders));co=rawcapture(root,'07','crm.json',json_bytes(customers))
    lookup={r['id']:r['profile']['segment'] for r in customers}
    b=[env(r,i,oo) for i,r in enumerate(orders)]+[env(r,i,co) for i,r in enumerate(customers)]
    normalized=[{'order_id':r['id'],'segment':lookup[r['customer_id']],'amount_clp':r['amount']} for r in orders]
    totals=defaultdict(int)
    for r in normalized:totals[r['segment']]+=r['amount_clp']
    jwrite(root/'gold'/'07-sales-by-segment.json',dict(totals))
    return publish(root,'07',normalized,contract([('order_id',pa.string()),('segment',pa.string()),('amount_clp',pa.int64())]),b,[],{'total_clp':sum(totals.values()),'source_systems':2})

def files_multi(root,profile):
    """Archivos XML, TSV, ancho fijo, ZIP y GZIP; lectura sin extraer rutas."""
    n=records_count(profile,4,100)
    a=[{'id':f'I{i:04}','severity':1+i%3} for i in range(n)]
    xml=('<incidents>'+''.join(f'<incident id="{r["id"]}" severity="{r["severity"]}"/>' for r in a)+'</incidents>').encode()
    tsv=('id\tseverity\n'+''.join(f"{r['id']}\t{r['severity']}\n" for r in a)).encode()
    fixed=''.join(f"{r['id']:<5}{r['severity']:02}\n" for r in a).encode()
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:z.writestr('incidents.tsv',tsv)
    deliveries=[('xml',xml),('zip',buf.getvalue()),('gzip',gzip.compress(fixed,mtime=0))]
    bronze=[]; seen={};bad=[]
    for fmt,blob in deliveries:
        o=rawcapture(root,'08',f'incidents.{fmt}',blob)
        if fmt=='xml': parsed=[{'id':r.attrib['id'],'severity':int(r.attrib['severity'])} for r in ET.fromstring(blob)]
        elif fmt=='zip':
            with zipfile.ZipFile(io.BytesIO(blob)) as z:parsed=[{'id':r['id'],'severity':int(r['severity'])} for r in csv.DictReader(io.StringIO(z.read('incidents.tsv').decode()),delimiter='\t')]
        else:parsed=[{'id':r[:5].strip(),'severity':int(r[5:7])} for r in gzip.decompress(blob).decode().splitlines()]
        for i,r in enumerate(parsed):
            e=env(r,i,o);bronze.append(e)
            if r['id'] in seen:
                if seen[r['id']]!=r:bad.append(base.reject(e,'conflicting duplicate'))
            else:seen[r['id']]=r
    jwrite(root/'gold'/'08-incidents-by-severity.json',dict(Counter(str(v['severity']) for v in seen.values())))
    return publish(root,'08',list(seen.values()),contract([('id',pa.string()),('severity',pa.int64())]),bronze,bad,{'formats':3,'duplicates_reconciled':len(bronze)-len(seen)})

def api_push(root,profile):
    """GraphQL/OData/SOAP respuestas de contrato + webhook HTTP de verdad local."""
    n=records_count(profile,3,48); secret=b'local-training-not-production'; events=[]
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def do_POST(self):
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=65536:self.send_error(400);return
            b=self.rfile.read(size);sig=hmac.new(secret,b,hashlib.sha256).hexdigest()
            if not hmac.compare_digest(sig,self.headers.get('X-Signature','')):self.send_error(403);return
            item=json.loads(b);o=rawcapture(root,'09','webhook.json',b)
            events.append(env(item,len(events),o));self.send_response(202);self.end_headers()
    s=ThreadingHTTPServer(('127.0.0.1',0),Handler);t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
    try:
        for i in range(n):
            b=json_bytes({'id':f'W{i:03}','route_id':'R01','type':'maintenance'})
            sig=hmac.new(secret,b,hashlib.sha256).hexdigest()
            with urlopen(Request(f'http://127.0.0.1:{s.server_port}/hook',data=b,headers={'X-Signature':sig,'Content-Type':'application/json'}),timeout=5) as res: assert res.status==202
    finally:s.shutdown();s.server_close();t.join()
    examples=[('graphql.json',json_bytes({'data':{'alerts':[{'id':'G1','route_id':'R02','type':'incident'}]}}),lambda b:json.loads(b)['data']['alerts']),
      ('odata.json',json_bytes({'value':[{'id':'O1','route_id':'R03','type':'inspection'}]}),lambda b:json.loads(b)['value']),
      ('soap.xml',b'<Envelope><Body><alert id="S1" route_id="R02" type="repair"/></Body></Envelope>',lambda b:[x.attrib for x in ET.fromstring(b).findall('.//alert')])]
    for name,b,parse in examples:
        o=rawcapture(root,'09',name,b);events += [env(r,i,o) for i,r in enumerate(parse(b))]
    normalized=list({e['record']['id']:e['record'] for e in events}.values())
    jwrite(root/'gold'/'09-alerts.json',dict(Counter(r['type'] for r in normalized)))
    return publish(root,'09',normalized,contract([('id',pa.string()),('route_id',pa.string()),('type',pa.string())]),events,[],{'webhook_posts':n,'protocol_fixtures':3,'http_real_local':True})

def incremental(root,profile):
    """Cursor compuesto SELECT incremental, dos microlotes y replay."""
    n=records_count(profile,6,180);p=root/'sources'/'assets.sqlite';p.parent.mkdir(parents=True,exist_ok=True)
    b=[];records=[];last=('','')
    with sqlite3.connect(p) as db:
        db.executescript('DROP TABLE IF EXISTS assets; CREATE TABLE assets(id TEXT PRIMARY KEY,updated_at TEXT,status TEXT);')
        db.executemany('INSERT INTO assets VALUES (?,?,?)',[(f'A{i:03}',f'2026-12-{1+i//3%28:02}T00:00:00Z','active') for i in range(n)])
        while True:
            c=db.execute('SELECT id,updated_at,status FROM assets WHERE (updated_at,id)>(?,?) ORDER BY updated_at,id LIMIT ?',(*last, max(2,n//2)))
            batch=[dict(zip(['id','updated_at','status'],r)) for r in c.fetchall()]
            if not batch:break
            o=rawcapture(root,'10','batch.json',json_bytes(batch))
            b += [env(r,i,o) for i,r in enumerate(batch)];records+=batch
            last=(batch[-1]['updated_at'],batch[-1]['id'])
    rep=publish(root,'10',records,contract([('id',pa.string()),('updated_at',pa.string()),('status',pa.string())]),b,[],{'checkpoint':list(last),'extracted':len(records)})
    jwrite(root/'control'/'10-checkpoint.json',{'cursor':list(last)});jwrite(root/'gold'/'10-assets.json',dict(Counter(r['status'] for r in records)));return rep

def iot(root,profile):
    """Eventos de telemetría y un consumidor de cola durable SQLite (no Kafka)."""
    n=records_count(profile,6,400);db=root/'sources'/'telemetry-queue.sqlite';db.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(db) as c:
        c.execute('CREATE TABLE IF NOT EXISTS queue (offset INTEGER PRIMARY KEY,payload TEXT)')
        c.executemany('INSERT OR IGNORE INTO queue VALUES (?,?)',[(i,json.dumps({'event_id':f'T{i:04}','device_id':f'BUS{i%10:02}','temperature_c':20+i%12,'event_time':(datetime(2026,12,1,tzinfo=timezone.utc)+timedelta(minutes=i*(30 if profile=='real' else 1))).isoformat()})) for i in range(n)])
        events=sqlquery(c,'SELECT * FROM queue ORDER BY offset')
    b=[];r=[];blob=json_bytes(events);o=rawcapture(root,'11','queue.json',blob)
    for e in events:
        x=json.loads(e['payload']);r.append(x);b.append(env(x,e['offset'],o))
    jwrite(root/'gold'/'11-temperature-by-device.json',{k:statistics.mean(x['temperature_c'] for x in r if x['device_id']==k) for k in sorted({x['device_id'] for x in r})})
    rep=publish(root,'11',r,contract([('event_id',pa.string()),('device_id',pa.string()),('temperature_c',pa.int64()),('event_time',pa.string())]),b,[],{'last_offset':events[-1]['offset'],'transport':'SQLite durable queue (local)'})
    jwrite(root/'control'/'11-offset.json',{'offset':events[-1]['offset']});return rep

def objects(root,profile):
    """Almacenamiento por claves de objeto en FS, particiones y compactación real Parquet."""
    r=rows(path_table(root,'11'));schema=pq.read_schema(path_table(root,'11'));manifest=[]
    for day in sorted({x['event_time'][:10] for x in r}):
        subset=[x for x in r if x['event_time'].startswith(day)];p=root/'objects'/'silver'/'telemetry'/f'event_date={day}'/'part-000.parquet';p.parent.mkdir(parents=True,exist_ok=True)
        pq.write_table(pa.Table.from_pylist(subset,schema=schema),p,compression='zstd')
        manifest.append({'key':str(p.relative_to(root)),'rows':len(subset),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
    o=rawcapture(root,'12','manifest.json',json_bytes(manifest))
    jwrite(root/'gold'/'12-object-manifest.json',manifest)
    return publish(root,'12',manifest,contract([('key',pa.string()),('rows',pa.int64()),('sha256',pa.string()),('bytes',pa.int64())]),[env(x,i,o) for i,x in enumerate(manifest)],[],{'total_rows':sum(r['rows'] for r in manifest),'compression':'zstd'})

def lakehouse(root,profile):
    """Snapshots inmutables y puntero atómico monoescritor. No es Delta/Iceberg."""
    data=rows(path_table(root,'07'));vdir=root/'versions'/'orders'
    versions=[]
    for v,subset in [(0,data),(1,[*data,{'order_id':'CORRECTION','segment':'empresa','amount_clp':2500}])]:
        p=vdir/f'v{v}.parquet';p.parent.mkdir(parents=True,exist_ok=True);pq.write_table(pa.Table.from_pylist(subset,schema=pq.read_schema(path_table(root,'07'))),p)
        versions.append({'version':v,'rows':len(subset),'total_clp':sum(x['amount_clp'] for x in subset),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    jwrite(vdir/'current.json',{'version':1});jwrite(root/'gold'/'13-versions.json',versions)
    o=rawcapture(root,'13','manifest.json',json_bytes(versions))
    return publish(root,'13',versions,contract([('version',pa.int64()),('rows',pa.int64()),('total_clp',pa.int64()),('sha256',pa.string())]),[env(x,i,o) for i,x in enumerate(versions)],[],{'current_version':1,'transaction_scope':'single-file pointer, single writer'})

def governance(root,profile):
    """Calidad, catálogo, linaje y HMAC pseudonimización (no anonimización)."""
    payments=rows(root/'base'/'silver'/'fare_payments'/'data.parquet')
    # Clave fija exclusivamente para datos ficticios de enseñanza; producción usa secretos separados.
    secret=b'educational-key';normalized=[]
    for p in payments:
        normalized.append({'payment_id':p['payment_id'],'card_token':hmac.new(secret,p['card_id'].encode(),hashlib.sha256).hexdigest(),'amount_clp':p['amount_clp']})
    origin=rawcapture(root,'14','upstream-provenance.json',json_bytes({'input':'base/silver/fare_payments/data.parquet','sha256':hashlib.sha256((root/'base'/'silver'/'fare_payments'/'data.parquet').read_bytes()).hexdigest()}))
    b=[env(r,i,origin) for i,r in enumerate(normalized)]
    catalog={'asset':'silver/14/part.parquet','owner':'gestión de datos ficticia','classification':'pseudonymized','grain':'payment_id','upstream':'base/silver/fare_payments/data.parquet','retention_days_demo':90,'quality':{'unique_payment_id':len({r['payment_id'] for r in normalized})==len(normalized),'nonnegative':all(r['amount_clp']>=0 for r in normalized)}}
    assert all(catalog['quality'].values());jwrite(root/'catalog'/'14-payments.json',catalog)
    jwrite(root/'gold'/'14-quality.json',catalog['quality'])
    roles={'data_engineer':{'read_raw','write_silver'},'analyst':{'read_gold','read_pseudonymized'}}
    policy=[{'role':role,'action':action,'allowed':action in roles.get(role,set())} for role,action in [('analyst','read_raw'),('analyst','read_gold'),('data_engineer','write_silver'),('unknown','read_gold')]]
    jwrite(root/'catalog'/'14-access-policy-simulation.json',policy)
    return publish(root,'14',normalized,contract([('payment_id',pa.string()),('card_token',pa.string()),('amount_clp',pa.int64())]),b,[],{'catalog_entry':True,'lineage':'base/silver/fare_payments → silver/14'})

def orchestration(root,profile):
    """DAG local ejecuta acciones reales y reintenta la validación."""
    trace=[];done=set();stage=root/'orchestration'/'orders.json';src=path_table(root,'07')
    def extract():
        data=rows(src);jwrite(stage,data)
    def validate():
        data=json_read(stage);assert len({r['order_id'] for r in data})==len(data)
        assert all(r['amount_clp']>=0 for r in data)
    def commit():
        data=json_read(stage);jwrite(root/'gold'/'15-orchestrated-sales.json',{'rows':len(data),'total_clp':sum(r['amount_clp'] for r in data)})
    for task,deps,action in [('extract',[],extract),('validate',['extract'],validate),('publish',['validate'],commit)]:
        assert set(deps)<=done
        for attempt in range(1,3):
            try:
                if task=='validate' and attempt==1:raise OSError('transient failure injected')
                action()
            except OSError:
                trace.append({'task':task,'attempt':attempt,'status':'retryable_error'})
                if attempt==2:raise
            else:
                trace.append({'task':task,'attempt':attempt,'status':'success'});done.add(task);break
    jwrite(root/'control'/'15-run.json',{'status':'success','tasks':trace})
    return basic(root,'15','run-trace.json',json_bytes(trace),trace,trace,contract([('task',pa.string()),('attempt',pa.int64()),('status',pa.string())]),{'retries':1,'status':'success'})

def warehouse(root,profile):
    """DWH estrella: cargar Parquet y dimensiones en SQLite, exportar BI."""
    fact=rows(root/'base'/'silver'/'fare_payments'/'data.parquet')
    dim=rows(root/'base'/'silver'/'routes'/'data.parquet')
    p=root/'gold'/'16-warehouse.sqlite';p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix('.tmp');tmp.unlink(missing_ok=True)
    with sqlite3.connect(tmp) as c:
        c.executescript('CREATE TABLE dim_route(route_id TEXT PRIMARY KEY,route_name TEXT,operator_id TEXT); CREATE TABLE dim_date(day TEXT PRIMARY KEY,year INT,month INT); CREATE TABLE fact_payment(payment_id TEXT PRIMARY KEY,route_id TEXT,day TEXT,amount_clp INT);')
        c.executemany('INSERT INTO dim_route VALUES (?,?,?)',[(r['route_id'],r['route_name'],r['operator_id']) for r in dim])
        dates=sorted({r['paid_at'].date().isoformat() for r in fact});c.executemany('INSERT INTO dim_date VALUES (?,?,?)',[(d,int(d[:4]),int(d[5:7])) for d in dates])
        c.executemany('INSERT INTO fact_payment VALUES (?,?,?,?)',[(r['payment_id'],r['route_id'],r['paid_at'].date().isoformat(),r['amount_clp']) for r in fact])
        result=sqlquery(c,'SELECT f.route_id,COALESCE(d.route_name,"Desconocido") route_name,COUNT(*) payments,SUM(amount_clp) revenue_clp FROM fact_payment f LEFT JOIN dim_route d ON d.route_id=f.route_id GROUP BY f.route_id,d.route_name ORDER BY f.route_id')
    tmp.replace(p)
    write(root/'gold'/'16-powerbi-fact.csv',csv_bytes([{'payment_id':r['payment_id'],'route_id':r['route_id'],'day':r['paid_at'].date().isoformat(),'amount_clp':r['amount_clp']} for r in fact]))
    write(root/'gold'/'16-powerbi-dim-route.csv',csv_bytes(dim));write(root/'gold'/'16-kpis.csv',csv_bytes(result))
    return basic(root,'16','aggregate.json',json_bytes(result),result,result,contract([('route_id',pa.string()),('route_name',pa.string()),('payments',pa.int64()),('revenue_clp',pa.int64())]),{'revenue_clp':sum(x['revenue_clp'] for x in result),'fact_rows':len(fact),'power_bi_import_ready':True})

def ml(root,profile):
    """Real OLS from initial train segment; fixed temporal holdout and naive baseline."""
    n=records_count(profile,12,90);hist=[{'day':(datetime(2026,1,1)+timedelta(days=i)).date().isoformat(),'demand':100+2*i+5*(i%7)} for i in range(n)]
    split=int(n*.75);xs=list(range(split));ys=[h['demand'] for h in hist[:split]]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    slope=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/sum((x-mx)**2 for x in xs)
    intercept=my-slope*mx;pred=[]
    for i,x in enumerate(hist[split:],split):
        estimate=round(intercept+slope*i,2)
        pred.append({'day':x['day'],'actual':x['demand'],'prediction':estimate,'absolute_error':round(abs(x['demand']-estimate),2)})
    mae=statistics.mean(r['absolute_error'] for r in pred)
    baseline=statistics.mean(abs(x['demand']-ys[-1]) for x in hist[split:])
    jwrite(root/'gold'/'17-evaluation.json',{'mae':mae,'baseline_last_train_mae':baseline,'split_day':hist[split]['day'],'model':'OLS trend','parameters':{'intercept':intercept,'slope':slope},'evaluation':'fixed temporal holdout; no testing data used for fit'})
    return basic(root,'17','history.json',json_bytes(hist),hist,pred,contract([('day',pa.string()),('actual',pa.int64()),('prediction',pa.float64()),('absolute_error',pa.float64())]),{'train_rows':split,'test_rows':len(pred),'mae':mae})

def documents(root,profile):
    """Extracción PDF con páginas, texto y metadatos; original no se destruye."""
    files=[ROOT/'advanced_data'/'docs'/'maintenance.pdf',ROOT/'advanced_data'/'docs'/'routes.txt']
    if profile=='real':files += [ROOT/'advanced_data'/'docs'/'operations.pdf']
    b=[];r=[]
    for f in files:
        blob=f.read_bytes();o=rawcapture(root,'18',f.name,blob)
        texts=[p.extract_text() or '' for p in PdfReader(io.BytesIO(blob)).pages] if f.suffix=='.pdf' else [blob.decode()]
        for i,x in enumerate(texts,1):
            y={'doc_id':f.stem,'page':i,'text':x.strip(),'raw_path':o['raw_path']};r.append(y);b.append(env(y,i,o))
    jwrite(root/'gold'/'18-document-inventory.json',{'documents':len(files),'pages':len(r)})
    return publish(root,'18',r,contract([('doc_id',pa.string()),('page',pa.int64()),('text',pa.string()),('raw_path',pa.string())]),b,[],{'documents':len(files),'ocr':'not performed; scanned images need OCR'})

def rag(root,profile):
    """Recuperación lexical auditable con vector de frecuencia; no LLM inventado."""
    import re
    docs=rows(path_table(root,'18'));q='mantenimiento bus seguridad'
    def tok(s):return Counter(re.findall(r'\w+',s.lower()))
    def cosine(a,b):
        return sum(a[k]*b.get(k,0) for k in a)/(math.sqrt(sum(x*x for x in a.values()))*math.sqrt(sum(x*x for x in b.values())) or 1)
    scored=[{'doc_id':x['doc_id'],'page':x['page'],'score':cosine(tok(q),tok(x['text'])),'excerpt':x['text'][:280],'raw_path':x['raw_path']} for x in docs]
    scored=sorted(scored,key=lambda x:(-x['score'],x['doc_id'],x['page']))[:3]
    jwrite(root/'gold'/'19-retrieval.json',{'query':q,'passages':scored,'extractive_answer':{'text':scored[0]['excerpt'],'source':f"{scored[0]['doc_id']} page {scored[0]['page']}"} if scored and scored[0]['score']>0 else None,'generation':'extractive only; optional local LLM with source citations'})
    return basic(root,'19','query.json',json_bytes({'query':q}),[{'query':q}],scored,contract([('doc_id',pa.string()),('page',pa.int64()),('score',pa.float64()),('excerpt',pa.string()),('raw_path',pa.string())]),{'retrieved':len(scored),'method':'cosine term-frequency'})

def geo(root,profile):
    n=records_count(profile,4,100);geo={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'stop_id':f'S{i:03}','route_id':f'R{1+i%5:02}'},'geometry':{'type':'Point','coordinates':[-70.65+i*.0001,-33.45+i*.0001]}} for i in range(n)]}
    normal=[{'stop_id':f['properties']['stop_id'],'route_id':f['properties']['route_id'],'lon':f['geometry']['coordinates'][0],'lat':f['geometry']['coordinates'][1]} for f in geo['features']]
    assert all(-180<=r['lon']<=180 and -90<=r['lat']<=90 for r in normal)
    jwrite(root/'gold'/'20-stops-by-route.json',dict(Counter(x['route_id'] for x in normal)))
    return basic(root,'20','stops.geojson',json_bytes(geo),geo['features'],normal,contract([('stop_id',pa.string()),('route_id',pa.string()),('lon',pa.float64()),('lat',pa.float64())]),{'crs':'WGS84 lon/lat','synthetic_points':True})

def serving(root,profile):
    """Reverse ETL local: una tabla destino de CRM, UPSERT idempotente por clave."""
    data=rows(path_table(root,'16'));db=root/'serving'/'crm.sqlite';db.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(db) as c:
        c.execute('CREATE TABLE IF NOT EXISTS route_kpis (route_id TEXT PRIMARY KEY,revenue_clp INT NOT NULL,payments INT NOT NULL)')
        c.executemany('INSERT INTO route_kpis VALUES (?,?,?) ON CONFLICT(route_id) DO UPDATE SET revenue_clp=excluded.revenue_clp,payments=excluded.payments',[(r['route_id'],r['revenue_clp'],r['payments']) for r in data])
        result=sqlquery(c,'SELECT * FROM route_kpis ORDER BY route_id')
    jwrite(root/'gold'/'21-data-product.json',{'grain':'route_id','records':result})
    # Publicación HTTP auténtica y lectura autorizada solo en loopback.
    local_get_server(root/'gold',lambda url:json.loads(urlopen(url+'21-data-product.json',timeout=5).read()))
    return basic(root,'21','outgoing-kpis.json',json_bytes(data),data,result,contract([('route_id',pa.string()),('revenue_clp',pa.int64()),('payments',pa.int64())]),{'rows_written':len(result),'serving_http_local':True})

def logs(root,profile):
    n=records_count(profile,8,240);events=[{'request_id':f'REQ{i:04}','status':500 if i%7==0 else 200,'latency_ms':20+i%80} for i in range(n)]
    blob=b''.join(json_bytes(r) for r in events)
    latency=sorted(x['latency_ms'] for x in events);p95=latency[math.ceil(.95*len(latency))-1];err=sum(x['status']>=500 for x in events)
    jwrite(root/'gold'/'22-sli.json',{'requests':n,'error_rate':err/n,'latency_p95_ms_nearest_rank':p95})
    return basic(root,'22','access.jsonl',blob,events,events,contract([('request_id',pa.string()),('status',pa.int64()),('latency_ms',pa.int64())]),{'errors':err,'p95_ms':p95})

def capstone(root,profile):
    """Unir por grano ruta, no por evento; reconciliar con Gold original."""
    kpis=rows(path_table(root,'16'));stops=rows(path_table(root,'20'));alerts=rows(path_table(root,'09'))
    ns=Counter(x['route_id'] for x in stops);na=Counter(x['route_id'] for x in alerts)
    result=[{**x,'stops':ns[x['route_id']],'open_alerts':na[x['route_id']]} for x in kpis]
    base_a=json_read(root/'base'/'audit'/'gold.json');assert sum(x['revenue_clp'] for x in result)==sum(x['revenue_clp'] for x in base_a['rows'])
    write(root/'gold'/'23-control-tower.csv',csv_bytes(result));jwrite(root/'gold'/'23-reconciliation.json',{'revenue_matches_base_gold':True,'routes':len(result),'independent_grain':'route_id'})
    return basic(root,'23','upstream-kpis.json',json_bytes(kpis),kpis,result,contract([('route_id',pa.string()),('route_name',pa.string()),('payments',pa.int64()),('revenue_clp',pa.int64()),('stops',pa.int64()),('open_alerts',pa.int64())]),{'reconciled':True,'routes':len(result)})

FUNCTIONS=dict(zip([f'{i:02d}' for i in range(7,24)],[erp_crm,files_multi,api_push,incremental,iot,objects,lakehouse,governance,orchestration,warehouse,ml,documents,rag,geo,serving,logs,capstone]))
DEPS={'06':['01','02','03','04','05'],'12':['11'],'13':['07'],'14':['01'],'15':['07'],'16':['01','05'],'19':['18'],'21':['16'],'23':['06','09','16','20']}
def execute(case,profile,output):
    root=output.resolve()/profile;done={};root.mkdir(parents=True,exist_ok=True)
    def run(k):
        if k in done:return
        for dependency in DEPS.get(k,[]):run(dependency)
        if int(k)<=6:report=original(root,profile,k)
        else:report=FUNCTIONS[k](root,profile)
        done[k]=report
    for k in CASES if case=='all' else [case]:run(k)
    jwrite(root/'run-summary.json',{'profile':profile,'cases':list(done),'status':'success'})
    return done
