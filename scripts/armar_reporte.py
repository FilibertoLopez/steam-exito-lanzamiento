"""Arma el reporte final (PDF y Word) a partir de los archivos de docs/ (S3-08).

Responsable: Alejandra. Issue #63. Acuerdo A-013.

Une las secciones en el orden de `steam_exito.reporte.ESTRUCTURA_REPORTE`
(15 secciones de los lineamientos §4.1.1), renumera tablas y figuras de forma
global, inserta las figuras que solo se mencionan por su .png, genera el
índice, los índices de tablas y figuras y las referencias en APA 7 desde
references/referencias.bib, y produce el PDF con Typst (sin LaTeX).

Requisitos (una sola vez, dentro del .venv):
    pip install -r requirements-reporte.txt

Uso (desde la raíz del repositorio):
    python scripts/armar_reporte.py                 # PDF + Word
    python scripts/armar_reporte.py --formato pdf
    python scripts/armar_reporte.py --estricto      # falla si queda algún pendiente

Genera:
    reports/conclusiones/reporte_final.pdf
    reports/conclusiones/reporte_final.docx
    reports/conclusiones/_build/reporte.md   (Markdown ensamblado, no se versiona)
    reports/conclusiones/_build/reporte.typ  (fuente Typst, no se versiona)
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from steam_exito.reporte import (  # noqa: E402
    ESTRUCTURA_REPORTE,
    MARCA_PENDIENTE,
    PROFUNDIDAD_INDICE,
    contarPendientesPorArchivo,
    ensamblarReporte,
)

DIR_SALIDA = "reports/conclusiones"
DIR_BUILD = f"{DIR_SALIDA}/_build"
NOMBRE = "reporte_final"
METADATOS = "docs/reporte/metadatos.yaml"
BIBLIOGRAFIA = "references/referencias.bib"
ESTILO_CITAS = "references/apa.csl"
PLANTILLA_WORD = "docs/reporte/plantilla.docx"  # opcional: estilos de Word


def rutaPandoc():
    """Ruta de pandoc: primero la de pypandoc_binary, luego la del PATH."""
    try:
        import pypandoc

        return pypandoc.get_pandoc_path()
    except (ImportError, OSError):
        ruta = shutil.which("pandoc")
        if ruta is None:
            sys.exit("No se encontró pandoc. Corre: pip install -r requirements-reporte.txt")
        return ruta


def argumentosPandoc(indice=True):
    """Opciones comunes de pandoc (rutas relativas a la carpeta _build).

    En Typst el índice lo inserta el propio Markdown ensamblado, en su página.
    """
    arriba = "../../.."
    return [
        "--from", "markdown",
        "--standalone",
        *(["--toc", f"--toc-depth={PROFUNDIDAD_INDICE}"] if indice else []),
        "--metadata-file", f"{arriba}/{METADATOS}",
        "--citeproc",
        "--bibliography", f"{arriba}/{BIBLIOGRAFIA}",
        "--csl", f"{arriba}/{ESTILO_CITAS}",
        "--resource-path", ".",
    ]


def generarWord(pandoc, build):
    """Convierte el Markdown ensamblado a .docx."""
    salida = RAIZ / DIR_SALIDA / f"{NOMBRE}.docx"
    args = [pandoc, "reporte.md", *argumentosPandoc(), "-o", str(salida)]
    if (RAIZ / PLANTILLA_WORD).exists():
        args += ["--reference-doc", f"../../../{PLANTILLA_WORD}"]
    subprocess.run(args, cwd=build, check=True)
    return salida


def generarPdf(pandoc, build):
    """Convierte a Typst con pandoc y compila el PDF con Typst."""
    typ = build / "reporte.typ"
    subprocess.run([pandoc, "reporte.md", *argumentosPandoc(indice=False), "-t", "typst", "-o", typ.name],
                   cwd=build, check=True)
    salida = RAIZ / DIR_SALIDA / f"{NOMBRE}.pdf"
    try:
        import typst

        typst.compile(str(typ), output=str(salida), root=str(RAIZ))
    except ImportError:
        cli = shutil.which("typst")
        if cli is None:
            sys.exit("No se encontró Typst. Corre: pip install -r requirements-reporte.txt")
        subprocess.run([cli, "compile", "--root", str(RAIZ), str(typ), str(salida)], check=True)
    return salida


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # consolas de Windows sin UTF-8
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--formato", choices=["pdf", "docx", "md", "todos"], default="todos")
    parser.add_argument("--estricto", action="store_true",
                        help="termina con error si queda algún pendiente o aviso")
    args = parser.parse_args()

    rutas = {f["archivo"] for s in ESTRUCTURA_REPORTE for f in s.get("fuentes", [])}
    textos = {r: (RAIZ / r).read_text(encoding="utf-8-sig") for r in sorted(rutas)
              if (RAIZ / r).exists()}

    resultado = ensamblarReporte(ESTRUCTURA_REPORTE, textos, DIR_BUILD)
    avisos = list(resultado["avisos"])
    for img in resultado["imagenes"]:
        if not (RAIZ / img).exists():
            avisos.append(f"no existe la imagen {img}")
    metadatos = (RAIZ / METADATOS).read_text(encoding="utf-8")
    if MARCA_PENDIENTE in metadatos:
        avisos.append(f"{METADATOS}: la portada tiene {metadatos.count(MARCA_PENDIENTE)} "
                      f"dato(s) {MARCA_PENDIENTE}]")

    build = RAIZ / DIR_BUILD
    build.mkdir(parents=True, exist_ok=True)
    (build / "reporte.md").write_text(resultado["markdown"], encoding="utf-8")

    generados = [build / "reporte.md"]
    pandoc = rutaPandoc() if args.formato != "md" else None
    if args.formato in ("docx", "todos"):
        generados.append(generarWord(pandoc, build))
    if args.formato in ("pdf", "todos"):
        generados.append(generarPdf(pandoc, build))

    tablas = sum(1 for t in resultado["titulos"] if t["tipo"] == "Tabla")
    figuras = len(resultado["titulos"]) - tablas
    print(f"Secciones: {len(ESTRUCTURA_REPORTE)} · tablas: {tablas} · figuras: {figuras}")
    for ruta in generados:
        print(f"  -> {ruta.relative_to(RAIZ).as_posix()}")
    pendientes = contarPendientesPorArchivo(textos)
    if pendientes:
        print("\nPendientes por archivo:")
        for ruta, n in pendientes.items():
            print(f"  {ruta}: {n}")
    if avisos:
        print(f"\nAvisos ({len(avisos)}):")
        for aviso in avisos:
            print(f"  - {aviso}")
        if args.estricto:
            sys.exit(1)
    else:
        print("\nSin avisos: el reporte está listo para el congelado.")


if __name__ == "__main__":
    main()
