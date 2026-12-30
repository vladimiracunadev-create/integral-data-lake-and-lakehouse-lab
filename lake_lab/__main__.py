import argparse
from pathlib import Path
from .pipeline import run_case

p = argparse.ArgumentParser(description="Laboratorio reproducible de adquisición de datos")
p.add_argument('case', choices=['all','csv','api','cdc','stream','excel','gold'])
p.add_argument('--output', type=Path, default=Path('lake'))
p.add_argument('--data', type=Path, default=Path(__file__).resolve().parents[1] / 'data')
p.add_argument('--api-base', help='Opcional: URL del servidor local de páginas REST (por defecto se leen fixtures)')
p.add_argument('--cdc-limit', type=int, help='Secuencia máxima inclusiva (para estudiar dos lotes CDC)')
a = p.parse_args()
if a.cdc_limit is not None and a.cdc_limit < 0:
    p.error('--cdc-limit debe ser no negativo')
run_case(a.case, a.data.resolve(), a.output.resolve(), a.api_base, a.cdc_limit)
