"""Ejecuta los cuadernos del curso en modo simulado y avisa si alguno falla.

Uso:
    python herramientas/comprobar.py                 todas las clases
    python herramientas/comprobar.py 01              solo la clase 01
    python herramientas/comprobar.py 01 --proveedor gemini   con un modelo real (la clave, en el entorno)

Necesita: pip install -r requirements.txt
"""
import argparse
import re
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

RAIZ = Path(__file__).resolve().parent.parent
CLAVES = re.compile(r"sk-[A-Za-z0-9_-]{20,}|AIza[A-Za-z0-9_-]{30,}|r8_[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,}")


def revisar(ruta, proveedor):
    texto = ruta.read_text(encoding="utf-8")
    if CLAVES.search(texto):
        raise RuntimeError("parece que hay una clave de API escrita dentro")
    cuaderno = nbformat.reads(texto, as_version=4)
    for celda in cuaderno.cells:
        if celda.cell_type == "code":
            if celda.source.startswith("%pip"):
                celda.source = "pass"  # las librerías ya están en requirements.txt
            celda.source = re.sub(r'^PROVEEDOR = "\w+"', f'PROVEEDOR = "{proveedor}"', celda.source)
    NotebookClient(cuaderno, timeout=1200, resources={"metadata": {"path": str(ruta.parent)}}).execute()
    return cuaderno


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clase", nargs="?", default="", help="número de la clase, por ejemplo 01")
    p.add_argument("--proveedor", default="simulado")
    p.add_argument("--ver", action="store_true", help="enseña lo que imprime cada celda")
    a = p.parse_args()
    rutas = sorted(RAIZ.glob(f"clases/{a.clase}*/*.ipynb"))
    if not rutas:
        sys.exit(f"No hay cuadernos para la clase {a.clase!r}")
    mal = 0
    for ruta in rutas:
        nombre = ruta.relative_to(RAIZ)
        try:
            cuaderno = revisar(ruta, a.proveedor)
            print("BIEN ", nombre)
            if a.ver:
                for celda in cuaderno.cells:
                    for s in celda.get("outputs", []):
                        print(s.get("text", ""), end="")
        except Exception as error:
            mal += 1
            print("FALLA", nombre, "\n", str(error)[-900:])
    sys.exit(1 if mal else 0)
