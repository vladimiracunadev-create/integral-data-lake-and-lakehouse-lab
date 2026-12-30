import json,sqlite3,tempfile,unittest
from pathlib import Path
import pyarrow.parquet as pq
from advanced_lab.lab import execute,CASES,path_table
class TestIntegral(unittest.TestCase):
    def test_two_complete_instances(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for profile,expected in [('demo',2350),('real',232500)]:
                reports=execute('all',profile,root)
                p=root/profile
                self.assertEqual(set(reports),set(CASES))
                self.assertEqual(json.loads((p/'run-summary.json').read_text())['status'],'success')
                for k in list(CASES)[6:]:
                    self.assertTrue(path_table(p,k).is_file(),k)
                    self.assertTrue((p/'audit'/f'{k}.json').is_file(),k)
                    self.assertTrue((p/'bronze'/k/'records.jsonl').is_file(),k)
                self.assertEqual(sum(r['revenue_clp'] for r in pq.read_table(path_table(p,'23')).to_pylist()),expected)
                self.assertTrue(reports['23']['reconciled'])
                self.assertEqual(reports['08']['duplicates_reconciled'],2*reports['08']['silver'])
                self.assertTrue(reports['09']['http_real_local'])
                self.assertEqual(reports['13']['current_version'],1)
                self.assertEqual(reports['15']['retries'],1)
                self.assertGreater(reports['17']['test_rows'],0)
                self.assertGreater(reports['18']['documents'],1)
                self.assertEqual(reports['19']['retrieved'],3)
                self.assertTrue(reports['21']['serving_http_local'])
                self.assertEqual(reports['22']['bronze'],8 if profile=='demo' else 240)
                self.assertEqual(reports['06']['payments_without_current_card']>0,True)
                self.assertEqual(reports['12']['total_rows'],6 if profile=='demo' else 400)
                for _ in range(2):
                    execute('21',profile,root)
                with sqlite3.connect(p/'serving'/'crm.sqlite') as c:
                    self.assertEqual(c.execute('select count(*) from route_kpis').fetchone()[0],reports['21']['rows_written'])

    def test_documentation(self):
        root=Path(__file__).resolve().parents[1]
        for k in CASES:
            for name in ('README.md','demo.md','real.md'):
                self.assertTrue((root/'advanced_docs'/'cases'/k/name).is_file())
            self.assertTrue((root/'advanced_docs'/'diagrams'/f'{k}.svg').is_file())
if __name__=='__main__':unittest.main()
