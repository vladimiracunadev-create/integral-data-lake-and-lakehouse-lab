"""ETL educativo: Raw conserva bytes, Bronze conserva registros + procedencia,
Silver normaliza a Parquet con contrato explícito, Gold agrega con SQL.
El procesamiento es local, sin servicios cloud ni datos personales reales.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urljoin, urlparse

import pyarrow as pa
import pyarrow.parquet as pq
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = {
    'fare_payments': pa.schema([('payment_id',pa.string()),('card_id',pa.string()),('route_id',pa.string()),('paid_at',pa.timestamp('us',tz='UTC')),('amount_clp',pa.int64())]),
    'observations': pa.schema([('observation_id',pa.string()),('route_id',pa.string()),('observed_at',pa.timestamp('us',tz='UTC')),('occupancy',pa.int64())]),
    'cards': pa.schema([('card_id',pa.string()),('status',pa.string()),('last_seq',pa.int64())]),
    'boardings': pa.schema([('event_id',pa.string()),('route_id',pa.string()),('event_time',pa.timestamp('us',tz='UTC')),('event_type',pa.string())]),
    'routes': pa.schema([('route_id',pa.string()),('route_name',pa.string()),('operator_id',pa.string()),('active',pa.bool_())]),
}


def compact(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def atomic_write(path: Path, data: bytes):
    """El renombrado evita publicar archivos a medio escribir (un solo escritor)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_bytes(data)
    tmp.replace(path)


def json_out(path, value):
    atomic_write(path, (json.dumps(value, ensure_ascii=False, indent=2, default=str)+'\n').encode())


def jsonl_out(path, rows):
    atomic_write(path, ''.join(compact(r)+'\n' for r in rows).encode())


def raw(lake, source, name, data):
    """Identificador por contenido: repetir exactamente una captura no duplica Raw."""
    sha = hashlib.sha256(data).hexdigest()
    path = lake/'raw'/source/('sha256='+sha)/name
    if path.exists():
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(f'Corrupción en Raw: {path}')
    else:
        atomic_write(path, data)
    return {'source': source, 'raw_path': str(path.relative_to(lake)), 'sha256': sha}


def envelope(record, loc, origin):
    return {**origin, 'location': loc, 'record': record}


def utc(s):
    d = datetime.fromisoformat(str(s).replace('Z','+00:00'))
    if d.tzinfo is None:
        raise ValueError('timestamp sin zona horaria')
    return d.astimezone(timezone.utc)


def required(v):
    if v is None or not str(v).strip():
        raise ValueError('identificador/campo obligatorio vacío')
    return str(v).strip()


def nonnegative(v):
    if isinstance(v, bool) or not str(v).strip().isdigit():
        raise ValueError('se esperaba entero no negativo')
    return int(v)


def reject(e, reason):
    return {**e, 'reason':reason}


def persist(lake, source, table, bronze, silver, rejects, **extra):
    """Bronze es un snapshot parseado de la ejecución; Raw guarda cada captura."""
    jsonl_out(lake/'bronze'/source/'records.jsonl', bronze)
    jsonl_out(lake/'quarantine'/source/'records.jsonl', rejects)
    path=lake/'silver'/table/'data.parquet'
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp=path.with_suffix('.parquet.tmp')
    pq.write_table(pa.Table.from_pylist(silver, schema=SCHEMAS[table]), tmp, compression='snappy')
    tmp.replace(path)
    report={'source':source,'table':table,'bronze_records':len(bronze),'silver_records':len(silver), 'rejected_records':len(rejects), **extra}
    json_out(lake/'audit'/f'{source}.json', report)
    print(compact(report))
    return report


def validate_unique(bronze, convert, key):
    good, bad, seen = [], [], set()
    for e in bronze:
        try:
            r=convert(e['record']); k=r[key]
            if k in seen:
                raise ValueError('clave duplicada en el lote')
            seen.add(k); good.append(r)
        except (ValueError, TypeError, KeyError, OverflowError) as exc:
            bad.append(reject(e, str(exc)))
    return good, bad


def case_csv(data, lake):
    blob=(data/'fare_payments.csv').read_bytes()
    origin=raw(lake,'csv','fare_payments.csv',blob)
    reader=csv.DictReader(io.StringIO(blob.decode('utf-8-sig')))
    bronze=[envelope(r, f'fila CSV {i}', origin) for i,r in enumerate(reader,2)]
    def normalize(r):
        return {'payment_id':required(r['payment_id']),'card_id':required(r['card_id']),'route_id':required(r['route_id']), 'paid_at':utc(r['paid_at']), 'amount_clp':nonnegative(r['amount_clp'])}
    good,bad=validate_unique(bronze,normalize,'payment_id')
    return persist(lake,'csv','fare_payments',bronze,good,bad)


def case_api(data,lake,api_base=None):
    next_page='page-1.json'; bronze=[]; visited=set()
    # Cada página es una unidad de extracción y se preserva con checksum.
    while next_page:
        if not isinstance(next_page,str) or not next_page.startswith('page-') or '/' in next_page or '\\' in next_page or not next_page.endswith('.json'):
            raise ValueError('cursor/página fuera del contrato del ejercicio')
        if next_page in visited or len(visited)>=100:
            raise ValueError('ciclo o exceso de páginas')
        visited.add(next_page)
        if api_base:
            u=urlparse(api_base)
            if u.scheme not in ('http','https') or u.hostname not in ('localhost','127.0.0.1','::1'):
                raise ValueError('este laboratorio solo consulta API HTTP local')
            with urlopen(urljoin(api_base.rstrip('/')+'/',next_page),timeout=5) as response:
                blob=response.read()
        else:
            blob=(data/'api'/next_page).read_bytes()
        origin=raw(lake,'api',next_page,blob)
        page=json.loads(blob)
        for i,r in enumerate(page['items'],1):
            bronze.append(envelope(r, f'{next_page} item {i}',origin))
        next_page=page['next']
    def normalize(r):
        return {'observation_id':required(r['observation_id']),'route_id':required(r['route_id']),'observed_at':utc(r['observed_at']),'occupancy':nonnegative(r['occupancy'])}
    good,bad=validate_unique(bronze,normalize,'observation_id')
    return persist(lake,'api','observations',bronze,good,bad,pages=len(visited))


def prepare_source_db(path):
    """SQLite con triggers: un registro de cambios ilustrativo (no CDC de log real)."""
    if path.exists():
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp')
    if tmp.exists(): tmp.unlink()
    with sqlite3.connect(tmp) as db:
        db.executescript('''
        CREATE TABLE cards(card_id TEXT PRIMARY KEY,status TEXT NOT NULL);
        CREATE TABLE changes(seq INTEGER PRIMARY KEY AUTOINCREMENT,op TEXT NOT NULL,card_id TEXT NOT NULL,status TEXT);
        CREATE TRIGGER c_ins AFTER INSERT ON cards BEGIN INSERT INTO changes(op,card_id,status) VALUES ('I',NEW.card_id,NEW.status); END;
        CREATE TRIGGER c_upd AFTER UPDATE ON cards BEGIN INSERT INTO changes(op,card_id,status) VALUES ('U',NEW.card_id,NEW.status); END;
        CREATE TRIGGER c_del AFTER DELETE ON cards BEGIN INSERT INTO changes(op,card_id,status) VALUES ('D',OLD.card_id,NULL); END;
        INSERT INTO cards VALUES('A','pending'); INSERT INTO cards VALUES('B','active');
        UPDATE cards SET status='active' WHERE card_id='A'; DELETE FROM cards WHERE card_id='B';
        INSERT INTO cards VALUES('C','active');
        ''')
    tmp.replace(path)


def case_cdc(data,lake,limit=None):
    dbpath=lake/'source_simulation'/'cards.sqlite'
    prepare_source_db(dbpath)
    checkpoint=lake/'control'/'cdc_checkpoint.json'
    old=json.loads(checkpoint.read_text())['last_seq'] if checkpoint.exists() else 0
    with sqlite3.connect(dbpath) as db:
        db.row_factory=sqlite3.Row
        # Una sola consulta consistente; en producción coordinar snapshot y offset del log.
        if limit is None:
            changes=[dict(r) for r in db.execute('SELECT * FROM changes WHERE seq>? ORDER BY seq',(old,))]
        else:
            changes=[dict(r) for r in db.execute('SELECT * FROM changes WHERE seq>? AND seq<=? ORDER BY seq',(old,limit))]
    high=changes[-1]['seq'] if changes else old
    if changes:
        raw(lake,'cdc',f'changes-{changes[0]["seq"]:06d}-{high:06d}.json',compact(changes).encode())
    # Reconstruir hasta high a partir de cambios ya capturados: replay seguro por seq.
    events={}
    for f in sorted((lake/'raw'/'cdc').glob('sha256=*/changes-*.json')):
        blob=f.read_bytes(); digest=hashlib.sha256(blob).hexdigest()
        if f.parent.name!='sha256='+digest: raise ValueError(f'Corrupción: {f}')
        origin={'source':'cdc','raw_path':str(f.relative_to(lake)),'sha256':digest}
        for r in json.loads(blob):
            if r['seq']<=high:
                if r['seq'] in events and events[r['seq']]['record']!=r:
                    raise ValueError('conflicto de cambios con igual seq')
                events[r['seq']]=envelope(r,f'seq {r["seq"]}',origin)
    state={}; bronze=[events[k] for k in sorted(events)]
    for e in bronze:
        r=e['record']; k=required(r['card_id'])
        if r['op']=='D': state.pop(k,None)
        elif r['op'] in ('I','U'):
            state[k]={'card_id':k,'status':required(r['status']),'last_seq':r['seq']}
        else: raise ValueError('operación CDC desconocida; no se avanza checkpoint')
    report=persist(lake,'cdc','cards',bronze,[state[k] for k in sorted(state)],[],extracted_changes=len(changes),previous_checkpoint=old,new_checkpoint=high)
    json_out(checkpoint,{'last_seq':high})  # avanzar solo cuando la publicación Silver terminó
    return report


def case_stream(data,lake):
    blob=(data/'boarding_events.jsonl').read_bytes(); origin=raw(lake,'stream','boarding_events.jsonl',blob)
    bronze=[]; good=[]; bad=[]; late=[]; seen=set(); max_time=None
    for i,line in enumerate(blob.decode().splitlines(),1):
        try:
            r=json.loads(line); e=envelope(r,f'linea {i}',origin)
        except json.JSONDecodeError:
            e=envelope({'original_line':line},f'linea {i}',origin); bronze.append(e);bad.append(reject(e,'JSON inválido'));continue
        bronze.append(e)
        try:
            event={'event_id':required(r['event_id']),'route_id':required(r['route_id']),'event_time':utc(r['event_time']),'event_type':required(r['event_type'])}
            if event['event_type']!='boarding': raise ValueError('tipo de evento inesperado')
            if event['event_id'] in seen: raise ValueError('evento duplicado')
            seen.add(event['event_id']); t=event['event_time']
            if max_time is not None and t < max_time-timedelta(minutes=5):
                late.append(reject(e,'evento tardío; revisar/reprocesar'));continue
            max_time=t if max_time is None else max(max_time,t)
            good.append(event)
        except (ValueError,TypeError,KeyError,OverflowError) as exc:
            bad.append(reject(e,str(exc)))
    jsonl_out(lake/'late'/'stream'/'records.jsonl',late)
    return persist(lake,'stream','boardings',bronze,good,bad,late_records=len(late),watermark=str(max_time-timedelta(minutes=5)) if max_time else None)


def case_excel(data,lake):
    blob=(data/'routes.xlsx').read_bytes(); origin=raw(lake,'excel','routes.xlsx',blob)
    book=load_workbook(io.BytesIO(blob),read_only=True,data_only=True)
    bronze=[]; state={}; bad=[]; updates=0
    # La prioridad de versiones es explícita, no depende del orden casual de lectura.
    for sheet in ('v1','v2'):
        rows=book[sheet].values; headers=next(rows)
        for i,values in enumerate(rows,2):
            r=dict(zip(headers,values)); e=envelope(r,f'{sheet}!fila {i}',origin);bronze.append(e)
            try:
                if sheet=='v1':
                    normalized={'route_id':required(r['route_id']),'route_name':required(r['name']),'operator_id':required(r['operator']),'active':True}
                else:
                    if not isinstance(r['active'],bool): raise ValueError('active debe ser booleano')
                    normalized={'route_id':required(r['route_code']),'route_name':required(r['route_name']),'operator_id':required(r['operator_id']),'active':r['active']}
                k=normalized['route_id'];updates+=int(k in state);state[k]=normalized
            except (ValueError,TypeError,KeyError) as exc:
                bad.append(reject(e,str(exc)))
    book.close()
    return persist(lake,'excel','routes',bronze,[state[k] for k in sorted(state)],bad,version_updates=updates)


def case_gold(lake):
    """SQLite es un motor analítico didáctico; Silver sigue siendo Parquet."""
    tables={}
    for table,schema in SCHEMAS.items():
        path=lake/'silver'/table/'data.parquet'
        if not path.exists(): raise FileNotFoundError(f'Falta Silver: {table}; ejecute all o los casos de fuente')
        actual=pq.read_table(path)
        if not actual.schema.equals(schema): raise ValueError(f'Contrato incompatible: {table}')
        tables[table]=actual.to_pylist()
    out=lake/'gold'/'analytics.sqlite';out.parent.mkdir(parents=True,exist_ok=True)
    tmp=out.with_suffix('.tmp')
    if tmp.exists():tmp.unlink()
    with sqlite3.connect(tmp) as db:
        for table,rows in tables.items():
            schema=SCHEMAS[table]; cols=schema.names
            sqltypes=['INTEGER' if pa.types.is_integer(f.type) or pa.types.is_boolean(f.type) else 'TEXT' for f in schema]
            db.execute(f'CREATE TABLE {table} ({", ".join(f"{c} {t}" for c,t in zip(cols,sqltypes))})')
            db.executemany(f'INSERT INTO {table} VALUES ({",".join("?" for _ in cols)})',[[r[c].isoformat() if isinstance(r[c],datetime) else r[c] for c in cols] for r in rows])
        db.executescript((ROOT/'sql'/'gold.sql').read_text())
        c=db.execute('SELECT * FROM daily_route_metrics ORDER BY day,route_id')
        columns=[x[0] for x in c.description]; records=[dict(zip(columns,row)) for row in c]
        unmatched=db.execute('SELECT COUNT(*) FROM fare_payments p LEFT JOIN cards c ON p.card_id=c.card_id WHERE c.card_id IS NULL').fetchone()[0]
    tmp.replace(out)
    csv_buf=io.StringIO(); w=csv.DictWriter(csv_buf,fieldnames=columns);w.writeheader();w.writerows(records)
    atomic_write(lake/'gold'/'daily_route_metrics.csv',csv_buf.getvalue().encode())
    report={'gold_rows':len(records),'payments_without_current_card':unmatched,'rows':records}
    json_out(lake/'audit'/'gold.json',report); print(compact(report));return report


def run_case(case,data,lake,api_base=None,cdc_limit=None):
    cases={'csv':lambda:case_csv(data,lake),'api':lambda:case_api(data,lake,api_base),'cdc':lambda:case_cdc(data,lake,cdc_limit),'stream':lambda:case_stream(data,lake),'excel':lambda:case_excel(data,lake),'gold':lambda:case_gold(lake)}
    if case=='all': return {key:fn() for key,fn in cases.items()}
    return cases[case]()
