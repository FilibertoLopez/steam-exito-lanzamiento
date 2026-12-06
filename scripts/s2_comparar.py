"""Comparación conjunta de modelos en validación (S2-02 y S2-04).

Responsable: Filiberto.
Issues: S2-02 (#48) y S2-04 (#50).

Uso, desde la raíz del repositorio y después de correr
s2_01_baselines.py, s2_02_lineales.py y (cuando exista)
s2_03_arboles.py:

    python scripts/s2_comparar.py

Junta reports/metrics/06a_baselines.csv, 06b_lineales_validacion.csv y
06c_arboles_validacion.csv (si existe) y aplica la regla de selección
de S2-04 (ver steam_exito.ajuste.aplicarReglaSeleccion). El error
estándar de la diferencia contra el mejor modelo se estima con
bootstrap pareado de los juegos de validación, por lo que necesita las
predicciones de validación de cada candidato en
reports/metrics/06*_predicciones_valid.csv (columnas app_id, modelo,
prediccion). Un candidato sin predicciones se compara solo por RMSE.

Archivo generado:
    reports/metrics/06_comparacion_validacion.csv
"""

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


def leerResultados(rutaMetricas):
    """Lee las tablas de resultados disponibles con las columnas del contrato."""

    tablas = []

    for nombreArchivo in ARCHIVOS_RESULTADOS:

        ruta = rutaMetricas / nombreArchivo

        if not ruta.exists():
            print(f"Aviso: no existe {ruta.name}; se omite")
            continue

        tabla = pd.read_csv(ruta)
        tabla = tabla.dropna(subset=["rmse"])
        tablas.append(tabla[list(COLUMNAS_REGRESION)].assign(fuente=nombreArchivo))

    if not tablas:
        raise FileNotFoundError("No hay resultados que comparar")

    return pd.concat(tablas, ignore_index=True)


def leerPredicciones(rutaMetricas):
    """Lee las predicciones de validación disponibles por modelo."""

    predicciones = {}

    for ruta in sorted(rutaMetricas.glob("06*_predicciones_valid.csv")):

        tabla = pd.read_csv(ruta)

        tabla["modelo"] = tabla["modelo"].map(nombreCanonico)

        for modelo, grupo in tabla.groupby("modelo"):
            if modelo in predicciones:
                raise ValueError(f"Predicciones repetidas de {modelo} en {ruta.name}")
            predicciones[modelo] = grupo.set_index("app_id")["prediccion"]

    return predicciones


def main():
    """Genera 06_comparacion_validacion.csv y muestra el modelo seleccionado."""

    rutaMetricas = config.REPORTS_DIR / "metrics"

    resultados = leerResultados(rutaMetricas)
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

    if faltantes:
        print(f"Aviso: candidatos sin predicciones de validación: {faltantes}")

    tabla = aplicarReglaSeleccion(tabla, yValid, predicciones)
    tabla["fuente"] = tabla["modelo"].map(fuentes)

    tabla = tabla.sort_values("rmse", kind="stable")[[
        "modelo", "rmse", "mae", "sesgo", "rmse_train", "brecha",
        "supera_baselines", "candidato", "simplicidad", "delta_rmse",
        "ee_delta", "dentro_1ee", "seleccionado", "fuente"
    ]]

    ruta = rutaMetricas / "06_comparacion_validacion.csv"
    tabla.to_csv(ruta, index=False)

    print(tabla.to_string(index=False))
    print(f"\nSeleccionado: {tabla.loc[tabla['seleccionado'], 'modelo'].iloc[0]}")
    print(ruta)


if __name__ == "__main__":
    main()
