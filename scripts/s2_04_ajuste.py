"""Ajuste de hiperparámetros del modelo candidato (S2-04).

Responsable: Filiberto.
Issue: S2-04 (#50).

Uso, desde la raíz del repositorio y después de correr
s2_01_baselines.py, s2_02_lineales.py y s2_03_arboles.py:

    python scripts/s2_04_ajuste.py

Pasos:
1. Carga train y valid con prepararDatos(incluirPrueba=False) (D-024).
2. Regla de selección de S2-04 (ajuste.aplicarReglaSeleccion) sobre
   06a, 06b y 06c, con error estándar por bootstrap pareado para todos
   los candidatos. Como 06c todavía no publica predicciones de
   validación, el script reajusta RF y HGB con config.PARAMS_BASE en
   train y comprueba que reproducen el RMSE de 06c antes de usarlas.
   Además del error estándar por juego (la regla), se reporta el de un
   bootstrap por desarrollador (grupos_desarrollador.parquet, S2-00)
   como prueba de robustez: columnas ee_delta_dev y ee_mejora_dev.
3. Búsqueda aleatoria (ajuste.buscarHiperparametros) con
   config.N_ITER_BUSQUEDA combinaciones y CV temporal solo en train; si
   dos familias empatan (ajuste.modelosPorAjustar), cada una recibe
   config.N_ITER_BUSQUEDA // 2.
4. Confirmación en validación (ajuste.compararAjuste): el ajuste se usa
   solo si mejora al modelo base por más de 1 error estándar.
5. Curva de validación del hiperparámetro principal
   (config.CURVA_VALIDACION) con los demás parámetros fijos.
6. Imprime el valor de config.PARAMS_CANDIDATO para el PR de congelación.

Archivos generados:
    reports/metrics/07_seleccion.csv
    reports/metrics/07_bitacora_busqueda.csv
    reports/metrics/07_candidato.csv
    reports/metrics/07_curva_validacion.csv
    reports/metrics/07_predicciones_valid.csv
    reports/figures/07_curva_validacion.png
"""

import json
import time

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from steam_exito import config
from steam_exito.ajuste import (
    COLUMNAS_REGRESION,
    CONSTRUCTORES_CANDIDATO,
    aplicarReglaSeleccion,
    buscarHiperparametros,
    compararAjuste,
    construirCandidato,
    curvaValidacion,
    errorEstandarDiferencia,
    marcarSuperaBaselines,
    modelosPorAjustar,
    nombreCanonico,
    tablaValidacion
)
from steam_exito.datos_modelo import prepararDatos
from steam_exito.metricas import metricasRegresion


ARCHIVOS_RESULTADOS = (
    "06a_baselines.csv",
    "06b_lineales_validacion.csv",
    "06c_arboles_validacion.csv"
)
TOLERANCIA_REPRODUCCION = 1e-9   # diferencia máxima de RMSE contra 06c al reajustar los árboles


def leerResultados(rutaMetricas):
    """Lee 06a, 06b y 06c (todos obligatorios) con las columnas del contrato."""

    tablas = []

    for nombreArchivo in ARCHIVOS_RESULTADOS:

        ruta = rutaMetricas / nombreArchivo

        if not ruta.exists():
            raise FileNotFoundError(f"No existe {ruta.name}; corre el script que lo genera")

        tabla = pd.read_csv(ruta).dropna(subset=["rmse"])
        tablas.append(tabla)

    resultados = pd.concat(tablas, ignore_index=True)
    resultados["modelo"] = resultados["modelo"].map(nombreCanonico)

    return resultados


def leerPredicciones(rutaMetricas):
    """Lee las predicciones de validación publicadas (06*_predicciones_valid.csv)."""

    predicciones = {}

    for ruta in sorted(rutaMetricas.glob("06*_predicciones_valid.csv")):

        tabla = pd.read_csv(ruta)
        tabla["modelo"] = tabla["modelo"].map(nombreCanonico)

        for modelo, grupo in tabla.groupby("modelo"):
            if modelo in predicciones:
                raise ValueError(f"Predicciones repetidas de {modelo} en {ruta.name}")
            predicciones[modelo] = grupo.set_index("app_id")["prediccion"]

    return predicciones


def paramsLineales(resultados, nombreModelo):
    """Hiperparámetros elegidos en S2-02 para un modelo lineal (columna de 06b)."""

    fila = resultados.loc[
        resultados["modelo"].eq(nombreModelo) & resultados["conjunto"].eq("valid")
    ]

    return json.loads(fila["hiperparametros"].iloc[0])


def leerGruposDesarrollador(indice):
    """Lee grupo_dev de data/processed/grupos_desarrollador.parquet alineado con indice."""

    ruta = config.DATA_DIR / "processed" / f"{config.NOMBRE_GRUPOS_DEV}.parquet"

    if not ruta.exists():
        raise FileNotFoundError(f"No existe {ruta.name}; corre python -m steam_exito.pipeline")

    grupos = pd.read_parquet(ruta).set_index("app_id")["grupo_dev"].reindex(indice)

    if grupos.isna().any():
        raise ValueError("Hay juegos de validación sin grupo de desarrollador")

    return grupos


def ajustarYPredecir(nombreModelo, params, train, valid):
    """Ajusta un candidato en train y devuelve el modelo y sus predicciones."""

    modelo = construirCandidato(nombreModelo, **params)

    inicio = time.perf_counter()
    modelo.fit(train.X, train.y)
    tiempo = time.perf_counter() - inicio

    prediccionTrain = pd.Series(modelo.predict(train.X), index=train.y.index)
    prediccionValid = pd.Series(modelo.predict(valid.X), index=valid.y.index)

    return prediccionTrain, prediccionValid, tiempo


def completarPrediccionesArboles(predicciones, resultados, train, valid):
    """Reajusta RF y HGB base si 06c no trae sus predicciones y verifica 06c."""

    for nombreModelo in CONSTRUCTORES_CANDIDATO:

        if nombreModelo in predicciones:
            continue

        _, prediccionValid, _ = ajustarYPredecir(nombreModelo, {}, train, valid)

        rmseReajuste = metricasRegresion(valid.y, prediccionValid)["rmse"]
        rmse06c = resultados.loc[
            resultados["modelo"].eq(nombreModelo) & resultados["conjunto"].eq("valid"),
            "rmse"
        ].iloc[0]

        if abs(rmseReajuste - rmse06c) > TOLERANCIA_REPRODUCCION:
            raise ValueError(
                f"{nombreModelo}: el reajuste da RMSE {rmseReajuste:.6f} y 06c dice {rmse06c:.6f}"
            )

        print(f"{nombreModelo}: predicciones base reajustadas; RMSE valid {rmseReajuste:.6f} = 06c")
        predicciones[nombreModelo] = prediccionValid

    return predicciones


def guardarCurva(curva, valorElegido, nombreModelo, rutaFigura):
    """Grafica la curva de validación (train y CV temporal) del hiperparámetro principal."""

    parametro = curva["parametro"].iloc[0]

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.errorbar(
        curva["valor"], curva["rmse_train_media"], yerr=curva["rmse_train_de"],
        marker="o", capsize=3, label="Train (folds de la CV)"
    )
    ax.errorbar(
        curva["valor"], curva["rmse_cv_media"], yerr=curva["rmse_cv_de"],
        marker="s", capsize=3, label="Validación de la CV temporal"
    )
    ax.axvline(valorElegido, color="gray", linestyle="--", label=f"Congelado: {valorElegido}")

    ax.set_xscale("log")
    ax.set_xlabel(f"{parametro} (escala logarítmica)")
    ax.set_ylabel("RMSE medio de los folds")
    ax.set_title(f"Curva de validación de {nombreModelo.upper()}: {parametro}")
    ax.legend()
    ax.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(rutaFigura, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    """Corre S2-04 de punta a punta y guarda los resultados."""

    inicio = time.perf_counter()

    rutaMetricas = config.REPORTS_DIR / "metrics"
    rutaFiguras = config.REPORTS_DIR / "figures"
    rutaFiguras.mkdir(parents=True, exist_ok=True)

    datos = prepararDatos(incluirPrueba=False)

    if datos.conjunto.eq("test").any():
        raise ValueError("No se permite usar el conjunto de prueba")

    train = datos.subconjunto("train")
    valid = datos.subconjunto("valid")

    # 1. regla de selección con error estándar para todos los candidatos
    resultados = leerResultados(rutaMetricas)
    predicciones = leerPredicciones(rutaMetricas)
    predicciones = completarPrediccionesArboles(predicciones, resultados, train, valid)

    faltantes = [
        modelo for modelo in config.MODELOS_CANDIDATOS
        if modelo in set(resultados["modelo"]) and modelo not in predicciones
    ]

    if faltantes:
        raise ValueError(f"Candidatos sin predicciones de validación: {faltantes}")

    tabla = marcarSuperaBaselines(tablaValidacion(resultados[list(COLUMNAS_REGRESION)]))
    seleccion = aplicarReglaSeleccion(tabla, valid.y, predicciones)
    seleccion = seleccion.sort_values("rmse", kind="stable").reset_index(drop=True)

    # robustez: el mismo contraste con bootstrap por desarrollador
    gruposValid = leerGruposDesarrollador(valid.y.index)
    mejor = seleccion.loc[seleccion["candidato"]].iloc[0]["modelo"]
    seleccion["ee_delta_dev"] = np.nan

    for posicion, fila in seleccion.loc[seleccion["candidato"]].iterrows():
        if fila["modelo"] == mejor:
            seleccion.loc[posicion, "ee_delta_dev"] = 0.0
            continue
        _, errorEstandar = errorEstandarDiferencia(
            valid.y,
            predicciones[fila["modelo"]].reindex(valid.y.index),
            predicciones[mejor].reindex(valid.y.index),
            grupos=gruposValid
        )
        seleccion.loc[posicion, "ee_delta_dev"] = errorEstandar

    seleccion["dentro_1ee_dev"] = seleccion["candidato"] & seleccion["delta_rmse"].le(seleccion["ee_delta_dev"])

    porAjustar = modelosPorAjustar(seleccion)
    nIter = config.N_ITER_BUSQUEDA // len(porAjustar)

    print(seleccion[["modelo", "rmse", "supera_baselines", "delta_rmse", "ee_delta",
                     "dentro_1ee", "seleccionado"]].to_string(index=False))
    print(f"\nModelos por ajustar: {porAjustar} ({nIter} iteraciones cada uno)")

    # 2. búsqueda y confirmación en validación
    bitacoras = []
    candidatos = []
    tablasPrediccion = []

    for nombreModelo in porAjustar:

        if nombreModelo in config.ESPACIO_BUSQUEDA:
            mejores, bitacora = buscarHiperparametros(nombreModelo, train, nIter=nIter)
            bitacoras.append(bitacora)
            paramsBase = {}
            rmseCvAjustado = bitacora["rmse_media"].min()
        else:
            # los lineales ya eligieron su regularización con la rejilla completa de S2-02
            mejores = paramsLineales(resultados, nombreModelo)
            paramsBase = mejores
            rmseCvAjustado = np.nan

        _, prediccionBase, _ = ajustarYPredecir(nombreModelo, paramsBase, train, valid)
        prediccionTrain, prediccionAjustada, tiempo = ajustarYPredecir(
            nombreModelo, mejores, train, valid
        )

        decision = compararAjuste(valid.y, prediccionBase, prediccionAjustada)
        _, decision["ee_mejora_dev"] = errorEstandarDiferencia(
            valid.y, prediccionAjustada, prediccionBase, grupos=gruposValid
        )
        paramsFinales = mejores if decision["usar_ajuste"] else paramsBase

        candidatos.append({
            "modelo": nombreModelo,
            "params_busqueda": json.dumps(mejores, sort_keys=True),
            "rmse_cv_busqueda": rmseCvAjustado,
            "rmse_train_ajustado": metricasRegresion(train.y, prediccionTrain)["rmse"],
            **decision,
            "params_finales": json.dumps(paramsFinales, sort_keys=True),
            "origen_params": "busqueda" if decision["usar_ajuste"] else "base",
            "rmse_valid_final": decision["rmse_ajustado"] if decision["usar_ajuste"] else decision["rmse_base"],
            "n_iter": nIter if nombreModelo in config.ESPACIO_BUSQUEDA else 0,
            "semilla": config.SEMILLA,
            "tiempo_ajuste_seg": tiempo
        })

        for etiqueta, serie in (("base", prediccionBase), ("busqueda", prediccionAjustada)):
            tablasPrediccion.append(pd.DataFrame({
                "app_id": serie.index,
                "modelo": nombreModelo,
                "params": etiqueta,
                "prediccion": serie.to_numpy()
            }))

        print(f"{nombreModelo}: búsqueda {mejores}")
        print(f"  {decision}")

    candidatos = pd.DataFrame(candidatos).sort_values("rmse_valid_final", kind="stable")
    ganador = candidatos.iloc[0]
    paramsCandidato = json.loads(ganador["params_finales"])

    # comparación del candidato final con los baselines
    referencia = seleccion.loc[
        seleccion["modelo"].isin(("B1_media_train", "B2_cohorte_previa")), "rmse"
    ].min()
    candidatos["supera_baselines"] = candidatos["rmse_valid_final"].lt(referencia)
    candidatos["congelado"] = candidatos["modelo"].eq(ganador["modelo"])

    # 3. curva de validación del hiperparámetro principal
    parametro, valores = config.CURVA_VALIDACION[ganador["modelo"]]
    # con los parámetros que se congelan; el valor congelado está en la rejilla de la curva,
    # así que su fila da también el RMSE de CV temporal del candidato
    paramsCurva = {**config.PARAMS_BASE[ganador["modelo"]], **paramsCandidato}
    curva = curvaValidacion(ganador["modelo"], train, parametro, valores, params=paramsCurva)
    curva["modelo"] = ganador["modelo"]
    curva["congelado"] = curva["valor"].eq(paramsCurva[parametro])

    if curva["congelado"].any():
        filaCongelada = curva.loc[curva["congelado"]].iloc[0]
        candidatos.loc[candidatos["congelado"], "rmse_cv_final"] = filaCongelada["rmse_cv_media"]
        candidatos.loc[candidatos["congelado"], "rmse_cv_final_de"] = filaCongelada["rmse_cv_de"]

    duracion = time.perf_counter() - inicio

    bitacora = pd.concat(bitacoras, ignore_index=True) if bitacoras else pd.DataFrame()

    archivos = {
        "07_seleccion.csv": seleccion,
        "07_bitacora_busqueda.csv": bitacora,
        "07_candidato.csv": candidatos,
        "07_curva_validacion.csv": curva,
        "07_predicciones_valid.csv": pd.concat(tablasPrediccion, ignore_index=True)
    }

    for nombreArchivo, tablaSalida in archivos.items():
        tablaSalida.to_csv(rutaMetricas / nombreArchivo, index=False)

    guardarCurva(
        curva, paramsCurva[parametro], ganador["modelo"], rutaFiguras / "07_curva_validacion.png"
    )

    print(candidatos.drop(columns=["params_busqueda"]).to_string(index=False))
    print("\nPARAMS_CANDIDATO = " + repr({"modelo": ganador["modelo"], "params": paramsCandidato}))
    print(f"Duración: {duracion:.0f} s")


if __name__ == "__main__":
    main()
