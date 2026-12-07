"""Comparación de modelos en validación y regla de selección.

Responsable: Filiberto.
Issues: S2-02 (comparación) y S2-04 (ajuste del candidato).

Este módulo contiene las funciones puras que usa
scripts/s2_comparar.py para juntar los resultados de 06a, 06b y 06c y
aplicar la regla de selección de S2-04:

    mejor RMSE en validación entre los modelos de
    config.MODELOS_CANDIDATOS que superan a B1 y B2; si hay modelos a
    menos de 1 error estándar del mejor, gana el más simple según
    config.ORDEN_SIMPLICIDAD.

La parte de la regla de S2-04 que dice "si dos familias empatan, se
ajustan las dos con config.N_ITER_BUSQUEDA // 2 iteraciones" no se
decide aquí: aplicarReglaSeleccion() deja en dentro_1ee los candidatos
empatados con el mejor y scripts/s2_04_ajuste.py reparte la búsqueda.

El error estándar es el de la diferencia de RMSE contra el mejor
modelo, estimado con bootstrap pareado de los juegos de validación
(el mismo remuestreo para ambos modelos, como en D-026). Ninguna
función lee ni escribe archivos ni usa el conjunto de prueba.
"""

import numpy as np
import pandas as pd

from steam_exito import config


COLUMNAS_REGRESION = ("modelo", "conjunto", "rmse", "mae", "sesgo")


def nombreCanonico(modelo):
    """Traduce el nombre de un modelo a su nombre canónico de config.

    Entradas:
        modelo: nombre como aparece en un CSV de resultados.

    Salida:
        El nombre de config.ALIAS_MODELOS si es un alias (por ejemplo
        "RandomForest" -> "rf"); si no, el mismo nombre.
    """

    return config.ALIAS_MODELOS.get(modelo, modelo)


def tablaValidacion(resultados):
    """Junta resultados de regresión y calcula la brecha de generalización.

    Entradas:
        resultados: DataFrame (o lista de DataFrames) con al menos las
            columnas del contrato: modelo, conjunto, rmse, mae, sesgo.

    Salida:
        DataFrame con una fila por modelo: modelo, rmse, mae, sesgo
        (de validación), rmse_train y brecha = rmse_valid - rmse_train
        (NaN si el modelo no tiene métricas de train, como B2).

    Reglas:
        Los nombres se traducen con nombreCanonico(). Falla si falta
        alguna columna del contrato, si hay filas de prueba o si un
        modelo aparece repetido en un mismo conjunto.
    """

    if isinstance(resultados, (list, tuple)):
        resultados = pd.concat(resultados, ignore_index=True)

    faltantes = set(COLUMNAS_REGRESION) - set(resultados.columns)

    if faltantes:
        raise ValueError(f"Faltan columnas del contrato: {sorted(faltantes)}")

    resultados = resultados.assign(
        modelo=resultados["modelo"].map(nombreCanonico)
    )

    if resultados["conjunto"].eq("test").any():
        raise ValueError("No se permite comparar con el conjunto de prueba")

    if resultados.duplicated(["modelo", "conjunto"]).any():
        raise ValueError("Hay modelos repetidos en un mismo conjunto")

    valid = resultados.loc[
        resultados["conjunto"].eq("valid"),
        list(COLUMNAS_REGRESION)
    ].drop(columns="conjunto")

    train = resultados.loc[
        resultados["conjunto"].eq("train"),
        ["modelo", "rmse"]
    ].rename(columns={"rmse": "rmse_train"})

    tabla = valid.merge(train, on="modelo", how="left")
    tabla["brecha"] = tabla["rmse"] - tabla["rmse_train"]

    return tabla.reset_index(drop=True)


def marcarSuperaBaselines(tabla, baselines=("B1_media_train", "B2_cohorte_previa")):
    """Marca los modelos que superan a los baselines sin predictores.

    Entradas:
        tabla: salida de tablaValidacion().
        baselines: nombres de los modelos de referencia.

    Salida:
        Copia de la tabla con la columna booleana supera_baselines:
        True si el RMSE de validación es menor que el de todos los
        baselines indicados. Los baselines se marcan False.
    """

    faltantes = set(baselines) - set(tabla["modelo"])

    if faltantes:
        raise ValueError(f"Faltan baselines: {sorted(faltantes)}")

    referencia = tabla.loc[tabla["modelo"].isin(baselines), "rmse"].min()

    tabla = tabla.copy()
    tabla["supera_baselines"] = (
        tabla["rmse"].lt(referencia)
        & ~tabla["modelo"].isin(baselines)
    )

    return tabla


def errorEstandarDiferencia(y, prediccionA, prediccionB, nBootstrap=None, semilla=None):
    """Estima la diferencia de RMSE entre dos modelos y su error estándar.

    Entradas:
        y: objetivo de validación.
        prediccionA, prediccionB: predicciones alineadas con y.
        nBootstrap: número de remuestras; por omisión
            config.N_BOOTSTRAP_ABLACION.
        semilla: por omisión config.SEMILLA.

    Salida:
        Tupla (diferencia, errorEstandar) con
        diferencia = RMSE(A) - RMSE(B) en la muestra completa y
        errorEstandar = desviación estándar de esa diferencia en las
        remuestras.

    Reglas:
        Bootstrap pareado: cada remuestra toma los mismos juegos para
        ambos modelos, por lo que el error estándar refleja solo la
        variación de la diferencia (no la de cada RMSE por separado).
    """

    if nBootstrap is None:
        nBootstrap = config.N_BOOTSTRAP_ABLACION

    if semilla is None:
        semilla = config.SEMILLA

    y = np.asarray(y, dtype=float)
    prediccionA = np.asarray(prediccionA, dtype=float)
    prediccionB = np.asarray(prediccionB, dtype=float)

    if not (len(y) == len(prediccionA) == len(prediccionB)):
        raise ValueError("y y las predicciones deben tener la misma longitud")

    if len(y) == 0:
        raise ValueError("No hay observaciones")

    errorA = (y - prediccionA) ** 2
    errorB = (y - prediccionB) ** 2

    diferencia = float(np.sqrt(errorA.mean()) - np.sqrt(errorB.mean()))

    generador = np.random.default_rng(semilla)
    indices = generador.integers(0, len(y), size=(nBootstrap, len(y)))

    remuestras = (
        np.sqrt(errorA[indices].mean(axis=1))
        - np.sqrt(errorB[indices].mean(axis=1))
    )

    return diferencia, float(remuestras.std(ddof=1))


def aplicarReglaSeleccion(tabla, y, predicciones, nBootstrap=None, semilla=None):
    """Aplica la regla de selección de S2-04 a los modelos candidatos.

    Entradas:
        tabla: salida de tablaValidacion() o marcarSuperaBaselines().
        y: objetivo de validación (Serie indexada por app_id).
        predicciones: diccionario modelo -> Serie de predicciones de
            validación indexada por app_id. Puede faltar algún
            candidato; entonces no se le calcula error estándar.
        nBootstrap, semilla: ver errorEstandarDiferencia().

    Salida:
        Copia de la tabla con las columnas candidato, simplicidad,
        delta_rmse (contra el mejor candidato), ee_delta, dentro_1ee y
        seleccionado.

    Reglas:
        1. Candidatos: config.MODELOS_CANDIDATOS presentes en la tabla
           que superan a B1 y B2 (columna supera_baselines de
           marcarSuperaBaselines(); si la tabla no la trae, no se
           filtra). Si ningún candidato supera a los baselines, falla.
        2. El mejor es el de menor RMSE de validación.
        3. Un candidato está dentro de 1 error estándar si
           delta_rmse <= ee_delta; el mejor siempre lo está. Si un
           candidato no tiene predicciones, solo cuenta si es el mejor.
        4. Entre los que están dentro, gana el de menor
           config.ORDEN_SIMPLICIDAD; si empatan en simplicidad (Lasso y
           ElasticNet), el de menor RMSE.
    """

    tabla = tabla.copy()
    tabla["candidato"] = tabla["modelo"].isin(config.MODELOS_CANDIDATOS)
    tabla["simplicidad"] = tabla["modelo"].map(config.ORDEN_SIMPLICIDAD)

    if not tabla["candidato"].any():
        raise ValueError("No hay modelos candidatos en la tabla")

    # todo candidato debe superar a B1 y B2 (regla del equipo)
    if "supera_baselines" in tabla.columns:
        tabla["candidato"] &= tabla["supera_baselines"].astype(bool)

    candidatos = tabla.loc[tabla["candidato"]]

    if candidatos.empty:
        raise ValueError("Ningún candidato supera a B1 y B2")

    mejor = candidatos.sort_values("rmse", kind="stable")["modelo"].iloc[0]

    for columna in ("delta_rmse", "ee_delta"):
        tabla[columna] = np.nan

    tabla["dentro_1ee"] = False

    yAlineada = pd.Series(y)

    for posicion, fila in candidatos.iterrows():

        modelo = fila["modelo"]

        if modelo == mejor:
            tabla.loc[posicion, ["delta_rmse", "ee_delta"]] = 0.0
            tabla.loc[posicion, "dentro_1ee"] = True
            continue

        if modelo not in predicciones or mejor not in predicciones:
            continue

        prediccionModelo = pd.Series(predicciones[modelo]).reindex(yAlineada.index)
        prediccionMejor = pd.Series(predicciones[mejor]).reindex(yAlineada.index)

        if prediccionModelo.isna().any() or prediccionMejor.isna().any():
            raise ValueError(f"Predicciones incompletas para {modelo} o {mejor}")

        diferencia, errorEstandar = errorEstandarDiferencia(
            yAlineada,
            prediccionModelo,
            prediccionMejor,
            nBootstrap=nBootstrap,
            semilla=semilla
        )

        tabla.loc[posicion, "delta_rmse"] = diferencia
        tabla.loc[posicion, "ee_delta"] = errorEstandar
        tabla.loc[posicion, "dentro_1ee"] = diferencia <= errorEstandar

    elegibles = tabla.loc[tabla["candidato"] & tabla["dentro_1ee"]]

    ganador = elegibles.sort_values(
        ["simplicidad", "rmse"],
        kind="stable"
    )["modelo"].iloc[0]

    tabla["seleccionado"] = tabla["modelo"].eq(ganador)

    return tabla
