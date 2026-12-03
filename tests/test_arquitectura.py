"""Pruebas de arquitectura para el protocolo de modelado.

Responsable: Luis.
Issue: S2-01.
"""

import ast
from pathlib import Path


def testAccesoRestringidoPrueba():
    """Verifica que solo los archivos autorizados soliciten test.

    Recorre los archivos Python de src y scripts mediante análisis
    estático y falla si encuentra incluirPrueba=True fuera de
    los archivos permitidos por el protocolo de modelado.
    """

    # localizar la raíz del repositorio
    raiz = Path(__file__).resolve().parents[1]

    # definir los archivos autorizados por s2-07 y s2-08
    autorizados = {
        "src/steam_exito/evaluacion_final.py",
        "src/steam_exito/interpretacion.py",
        "scripts/s2_07_evaluacion_final.py",
        "scripts/s2_08_interpretacion.py"
    }

    infracciones = []

    # recorrer los módulos y scripts del proyecto
    for carpeta in ("src", "scripts"):

        ruta = raiz / carpeta

        assert ruta.is_dir(), f"No existe la carpeta: {ruta}"

        for archivo in sorted(ruta.rglob("*.py")):

            rutaRelativa = archivo.relative_to(raiz).as_posix()

            if rutaRelativa in autorizados:
                continue

            # analizar el código sin ejecutarlo
            contenido = archivo.read_text(encoding="utf-8-sig")

            arbol = ast.parse(
                contenido,
                filename=str(archivo)
            )

            # buscar argumentos que soliciten el conjunto de prueba
            for nodo in ast.walk(arbol):

                if not isinstance(nodo, ast.Call):
                    continue

                for argumento in nodo.keywords:

                    if (
                        argumento.arg == "incluirPrueba"
                        and isinstance(argumento.value, ast.Constant)
                        and argumento.value.value is True
                    ):

                        infracciones.append(
                            f"{rutaRelativa}:{argumento.lineno}"
                        )

    # reportar todas las infracciones encontradas
    assert not infracciones, (
        "Acceso no autorizado al conjunto de prueba:\n"
        + "\n".join(infracciones)
    )