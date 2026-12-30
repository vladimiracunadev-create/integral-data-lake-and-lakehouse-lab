"""Regenera todo el material didáctico de los 23 casos.

    uv run --with python-pptx --with reportlab python scripts/build_all.py

Las fichas y las simulaciones no necesitan dependencias externas; el PPT
requiere python-pptx y el PDF requiere reportlab. Si faltan, esos dos pasos
se omiten con aviso en lugar de fallar.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import build_fichas          # noqa: E402
import build_simulacion      # noqa: E402


def main():
    build_fichas.main()
    build_simulacion.main()

    try:
        import build_ppt
        build_ppt.main()
    except ImportError:
        print("· PPT omitido: falta python-pptx (uv run --with python-pptx …)")

    try:
        import build_pdf
        build_pdf.main()
    except ImportError:
        print("· PDF omitido: falta reportlab (uv run --with reportlab …)")


if __name__ == "__main__":
    main()
