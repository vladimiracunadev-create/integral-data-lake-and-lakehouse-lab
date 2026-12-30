import argparse
from pathlib import Path
from .lab import execute, CASES
p=argparse.ArgumentParser(description='Laboratorio integral de Data Lake/Lakehouse')
p.add_argument('case',choices=['all',*CASES])
p.add_argument('--profile',choices=['demo','real'],default='demo')
p.add_argument('--output',type=Path,default=Path('runs'))
a=p.parse_args()
execute(a.case,a.profile,a.output)
