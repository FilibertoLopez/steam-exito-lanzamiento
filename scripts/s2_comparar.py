"""Comparación conjunta de modelos en validación (S2-02 y S2-04).

Responsable: Filiberto.
Issues: S2-02 (#48) y S2-04 (#50).

Uso, desde la raíz del repositorio y después de correr
s2_01_baselines.py, s2_02_lineales.py y s2_03_arboles.py:

    python scripts/s2_comparar.py
    python scripts/s2_comparar.py --provisional

Junta reports/metrics/06a_baselines.csv, 06b_lineales_validacion.csv y
06c_arboles_validacion.csv y aplica la regla de selección de S2-04
(ver steam_exito.ajuste.aplicarReglaSeleccion). El error estándar de la
diferencia contra el mejor modelo se estima con bootstrap pareado de
los juegos de validación, por lo que necesita las predicciones de
validación de cada candidato en
reports/metrics/06*_predicciones_valid.csv (columnas app_id, modelo,
prediccion).

Como S2-04 congela candidato-v1 con esta salida, por omisión el script
falla si falta alguno de los tres archivos de resultados o si algún
candidato no tiene predicciones de validación. Con --provisional se
omiten los archivos que falten, los candidatos sin predicciones se
comparan solo por RMSE y la tabla se marca como provisional (columna
provisional = True); una tabla provisional no sirve para congelar el
candidato.

Archivo generado:
    reports/metrics/06_comparacion_validacion.csv
"""

import argparse

import pandas as pd

from steam_exito import config
from steam_exito.ajuste import (
    COLUMNAS_REGRESION,
    aplicarReglaSeleccion,
    nombreCanonico,
    marcarSuperaBaselines,
    tablaValidacion
)
from steam_exito.datos_modelo import prepararDatos


ARCHIVOS_RESULTADOS = (
    "06a_baselines.csv",
    "06b_lineales_validacion.csv",
    "06c_arboles_validacion.csv"
)


def leerResultados(rutaMetricas, provisional=False):
    """Lee las tablas de resultados con las columnas del contrato.

    Falla si falta alguno de ARCHIVOS_RESULTADOS, salvo con
    provisional=True, en cuyo caso el archivo se omite con un aviso.
    """

    tablas = []

    for nombreArchivo in ARCHIVOS_RESULTADOS:

        ruta = rutaMetricas / nombreArchivo

        if not ruta.exists():
            if not provisional:
                raise FileNotFoundError(
                    f"No existe {ruta.name}; corre el script que lo genera "
                    "o usa --provisional (la tabla no servirá para S2-04)"
                )
            print(f"Aviso: no existe {ruta.name}; se omite (provisional)")
            continue

        tabla = pd.read_csv(ruta)
        tabla = tabla.dropna(subset=["rmse"])
        tablas.append(tabla[list(COLUMNAS_REGRESION)].assign(fuente=nombreArchivo))

    if not tablas:
        raise FileNotFoundError("No hay resultados que comparar")

    return pd.concat(tablas, ignore_index=True)


def leerPredicciones(rutaMetricas):
    """Lee las predicciones de validación disponibles por modelo.

    Cada modelo debe aparecer en un solo archivo 06*_predicciones_valid.csv
    (por ejemplo, B3_OLS solo en 06b). Si dos archivos traen el mismo
    modelo se lanza ValueError para no elegir en silencio cuál usar; si
    otro script empieza a guardar B3_OLS, hay que quitarlo de uno de los
    dos archivos.
    """

    predicciones = {}

    for ruta in sorted(rutaMetricas.glob("06*_predicciones_valid.csv")):

        tabla = pd.read_csv(ruta)

        tabla["modelo"] = tabla["modelo"].map(nombreCanonico)

        for modelo, grupo in tabla.groupby("modelo"):
            if modelo in predicciones:
                raise ValueError(f"Predicciones repetidas de {modelo} en {ruta.name}")
            predicciones[modelo] = grupo.set_index("app_id")["prediccion"]

    return predicciones


def leerArgumentos():
    """Lee la bandera --provisional de la línea de comandos."""

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--provisional",
        action="store_true",
        help=(
            "permite comparar sin 06c o sin predicciones de algún candidato; "
            "la tabla queda marcada como provisional y no sirve para S2-04"
        )
    )

    return parser.parse_args()


def main():
    """Genera 06_comparacion_validacion.csv y muestra el modelo seleccionado."""

    argumentos = leerArgumentos()
    provisional = argumentos.provisional

    rutaMetricas = config.REPORTS_DIR / "metrics"

    resultados = leerResultados(rutaMetricas, provisional=provisional)
    resultados["modelo"] = resultados["modelo"].map(nombreCanonico)
    fuentes = resultados.drop_duplicates("modelo").set_index("modelo")["fuente"]

    tabla = marcarSuperaBaselines(
        tablaValidacion(resultados.drop(columns="fuente"))
    )

    # objetivo de validación para el bootstrap pareado (sin prueba, D-024)
    datos = prepararDatos(incluirPrueba=False)
    yValid = datos.subconjunto("valid").y

    predicciones = leerPredicciones(rutaMetricas)

    faltantes = [
        modelo for modelo in tabla["modelo"]
        if modelo in config.MODELOS_CANDIDATOS and modelo not in predicciones
    ]

    if faltantes and not provisional:
        raise ValueError(
            f"Candidatos sin predicciones de validación: {faltantes}; "
            "guarda sus 06*_predicciones_valid.csv o usa --provisional "
            "(la tabla no servirá para S2-04)"
        )

    if faltantes:
        print(f"Aviso: candidatos sin predicciones de validación: {faltantes} (provisional)")

    tabla = aplicarReglaSeleccion(tabla, yValid, predicciones)
    tabla["fuente"] = tabla["modelo"].map(fuentes)
    tabla["provisional"] = provisional

    tabla = tabla.sort_values("rmse", kind="stable")[[
        "modelo", "rmse", "mae", "sesgo", "rmse_train", "brecha",
        "supera_baselines", "candidato", "simplicidad", "delta_rmse",
        "ee_delta", "dentro_1ee", "seleccionado", "fuente", "provisional"
    ]]

    ruta = rutaMetricas / "06_comparacion_validacion.csv"
    tabla.to_csv(ruta, index=False)

    print(tabla.to_string(index=False))
    print(f"\nSeleccionado: {tabla.loc[tabla['seleccionado'], 'modelo'].iloc[0]}")

    if provisional:
        print("Tabla PROVISIONAL: no usarla para congelar candidato-v1")
    print(ruta)


if __name__ == "__main__":
    main()
