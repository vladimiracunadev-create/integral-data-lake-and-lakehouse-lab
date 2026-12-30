import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
import pyarrow.parquet as pq
from lake_lab.pipeline import run_case, SCHEMAS

DATA=Path(__file__).resolve().parents[1]/'data'

class TestLab(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.lake=Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def rows(self, table): return pq.read_table(self.lake/'silver'/table/'data.parquet').to_pylist()

    def test_csv(self):
        r=run_case('csv',DATA,self.lake)
        self.assertEqual((r['bronze_records'],r['silver_records'],r['rejected_records']),(5,3,2))
        self.assertEqual(sum(x['amount_clp'] for x in self.rows('fare_payments')),2350)
        run_case('csv',DATA,self.lake)
        self.assertEqual(len(list((self.lake/'raw'/'csv').glob('sha256=*/*.csv'))),1)
        self.assertEqual(len(self.rows('fare_payments')),3)

    def test_api(self):
        r=run_case('api',DATA,self.lake)
        self.assertEqual((r['pages'],r['silver_records'],r['rejected_records']),(2,3,1))
        run_case('api',DATA,self.lake)
        self.assertEqual(len(self.rows('observations')),3)

    def test_cdc_incremental(self):
        one=run_case('cdc',DATA,self.lake,cdc_limit=2)
        self.assertEqual(one['new_checkpoint'],2)
        self.assertEqual({r['card_id']:r['status'] for r in self.rows('cards')},{'A':'pending','B':'active'})
        two=run_case('cdc',DATA,self.lake)
        self.assertEqual(two['extracted_changes'],3)
        self.assertEqual(two['new_checkpoint'],5)
        self.assertEqual({r['card_id']:r['status'] for r in self.rows('cards')},{'A':'active','C':'active'})
        self.assertEqual(run_case('cdc',DATA,self.lake)['extracted_changes'],0)
        with sqlite3.connect(self.lake/'source_simulation'/'cards.sqlite') as db:
            db.execute("INSERT INTO cards VALUES ('D','active')")
        self.assertEqual(run_case('cdc',DATA,self.lake)['new_checkpoint'],6)
        self.assertEqual(len(self.rows('cards')),3)

    def test_stream(self):
        r=run_case('stream',DATA,self.lake)
        self.assertEqual((r['silver_records'],r['rejected_records'],r['late_records']),(3,2,1))
        self.assertEqual({x['event_id'] for x in self.rows('boardings')},{'E01','E02','E04'})
        self.assertEqual(json.loads((self.lake/'late'/'stream'/'records.jsonl').read_text())['record']['event_id'],'E03')

    def test_excel(self):
        r=run_case('excel',DATA,self.lake)
        self.assertEqual((r['silver_records'],r['rejected_records'],r['version_updates']),(3,1,1))
        self.assertEqual({x['route_id']:x['route_name'] for x in self.rows('routes')}['R02'],'Ruta Centro actualizada')

    def test_full_pipeline_and_contracts(self):
        r=run_case('all',DATA,self.lake)
        self.assertEqual(r['gold']['payments_without_current_card'],1)
        self.assertEqual(r['gold']['gold_rows'],2)
        self.assertEqual(sum(x['revenue_clp'] for x in r['gold']['rows']),2350)
        self.assertEqual(r['gold']['rows'][0]['avg_occupancy'],25)
        for k,v in SCHEMAS.items():
            self.assertTrue(pq.read_schema(self.lake/'silver'/k/'data.parquet').equals(v))
        r2=run_case('all',DATA,self.lake)
        self.assertEqual(r2['gold']['rows'],r['gold']['rows'])

if __name__=='__main__': unittest.main()
