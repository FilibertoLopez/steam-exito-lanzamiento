"""Modelos lineales regularizados para regresión y clasificación.

Responsable: Filiberto.
Issue: S2-02.

Cada función construye un Pipeline sin ajustar con el mismo
preprocesamiento que el baseline OLS de S2-01:

    SimpleImputer(median, add_indicator=True) -> StandardScaler -> modelo

La imputación y la estandarización viven dentro del Pipeline para
que sus parámetros se aprendan solo con los datos de ajuste (sin
fuga entre train y validación). Los parámetros base salen de
config.PARAMS_BASE y la aleatoriedad, de config.SEMILLA.
"""

import json
from itertools import product

import numpy as np
import pandas as pd

from sklearn.impute import SimpleImputer
from sklearn.linear_model import ElasticNet, Lasso, LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from steam_exito import config
from steam_exito.datos_modelo import cvTemporal
from steam_exito.metricas import rmse


def _combinarParametros(nombreModelo, params):
    """Combina los parámetros base del modelo con los recibidos.

    Entradas:
        nombreModelo: clave del modelo en config.PARAMS_BASE.
        params: diccionario con los parámetros que se sobrescriben.

    Salida:
        Diccionario nuevo con los parámetros base actualizados y
        random_state=config.SEMILLA si no se especificó otro.

    Reglas:
        Los parámetros recibidos tienen prioridad sobre los base.
        No modifica config.PARAMS_BASE.
    """

    if nombreModelo not in config.PARAMS_BASE:
        raise ValueError(f"Modelo sin parámetros base: {nombreModelo}")

    # copiar para no alterar la configuración compartida
    parametros = dict(config.PARAMS_BASE[nombreModelo])
    parametros.update(params)

    # fijar la semilla del proyecto salvo que se pida otra
    parametros.setdefault("random_state", config.SEMILLA)

    return parametros


def _construirPipeline(modelo):
    """Envuelve un estimador con imputación y estandarización.

    Entradas:
        modelo: estimador de scikit-learn sin ajustar.

    Salida:
        Pipeline sin ajustar con los pasos "imputacion", "escalado"
        y "modelo", con los mismos nombres que baselineOLS().

    Reglas:
        La imputación usa la mediana y agrega indicadores de
        ausencia; la estandarización se aplica después, también a
        los indicadores.
    """

    return Pipeline([
        (
            "imputacion",
            SimpleImputer(
                strategy="median",
                add_indicator=True
            )
        ),
        (
            "escalado",
            StandardScaler()
        ),
        (
            "modelo",
            modelo
        )
    ])


def construirRidge(**params):
    """Construye una regresión Ridge (penalización L2) sin ajustar.

    Entradas:
        **params: parámetros de sklearn.linear_model.Ridge que
            sustituyen a config.PARAMS_BASE["ridge"] (p. ej. alpha).

    Salida:
        Pipeline sin ajustar: imputación -> escalado -> Ridge.

    Reglas:
        El alpha se elige con cvTemporal dentro de train usando
        config.ALPHAS_RIDGE; esta función no ajusta ni evalúa.
    """

    parametros = _combinarParametros("ridge", params)

    return _construirPipeline(Ridge(**parametros))


def construirLasso(**params):
    """Construye una regresión Lasso (penalización L1) sin ajustar.

    Entradas:
        **params: parámetros de sklearn.linear_model.Lasso que
            sustituyen a config.PARAMS_BASE["lasso"] (p. ej. alpha).

    Salida:
        Pipeline sin ajustar: imputación -> escalado -> Lasso.

    Reglas:
        El alpha se elige con cvTemporal dentro de train usando
        config.ALPHAS_LASSO. Los coeficientes iguales a cero indican
        variables descartadas por el modelo.
    """

    parametros = _combinarParametros("lasso", params)

    return _construirPipeline(Lasso(**parametros))


def construirElasticNet(**params):
    """Construye una regresión ElasticNet (L1 + L2) sin ajustar.

    Entradas:
        **params: parámetros de sklearn.linear_model.ElasticNet que
            sustituyen a config.PARAMS_BASE["elasticnet"]
            (p. ej. alpha y l1_ratio).

    Salida:
        Pipeline sin ajustar: imputación -> escalado -> ElasticNet.

    Reglas:
        alpha y l1_ratio se eligen con cvTemporal dentro de train
        usando config.ALPHAS_LASSO y config.L1_RATIOS.
    """

    parametros = _combinarParametros("elasticnet", params)

    return _construirPipeline(ElasticNet(**parametros))


def construirLogistica(**params):
    """Construye una regresión logística con penalización L2 sin ajustar.

    Entradas:
        **params: parámetros de sklearn.linear_model.LogisticRegression
            que sustituyen a config.PARAMS_BASE["logistica"]
            (p. ej. C y max_iter).

    Salida:
        Pipeline sin ajustar: imputación -> escalado -> logística.

    Reglas:
        Se usa para el objetivo binario y_bueno. C se elige con
        cvTemporal dentro de train usando config.CS_LOGISTICA y el
        criterio config.SCORING_LOGISTICA. La penalización L2
        es la predeterminada de scikit-learn, por lo que no se pasa
        `penalty` (evita avisos de obsolescencia en versiones
        recientes). C = 1/lambda: valores pequeños regularizan más.
        El umbral de decisión se elige después con umbralF1 en
        validación (D-028).
    """

    parametros = _combinarParametros("logistica", params)

    return _construirPipeline(LogisticRegression(**parametros))


# relación entre los nombres de config.PARAMS_BASE y sus constructores
CONSTRUCTORES = {
    "ridge": construirRidge,
    "lasso": construirLasso,
    "elasticnet": construirElasticNet,
    "logistica": construirLogistica
}


def construirModelo(nombreModelo, **params):
    """Construye un modelo lineal a partir de su nombre.

    Entradas:
        nombreModelo: "ridge", "lasso", "elasticnet" o "logistica".
        **params: parámetros que sustituyen a los base.

    Salida:
        Pipeline sin ajustar del constructor correspondiente.

    Reglas:
        Falla con ValueError si el nombre no es un modelo lineal.
    """

    if nombreModelo not in CONSTRUCTORES:
        raise ValueError(f"Modelo lineal desconocido: {nombreModelo}")

    return CONSTRUCTORES[nombreModelo](**params)


def rejillaHiperparametros(nombreModelo):
    """Devuelve la rejilla de regularización de un modelo lineal.

    Entradas:
        nombreModelo: "ridge", "lasso", "elasticnet" o "logistica".

    Salida:
        Lista de diccionarios; cada uno se pasa tal cual a
        construirModelo(nombreModelo, **params).

    Reglas:
        ridge: alpha en config.ALPHAS_RIDGE.
        lasso: alpha en config.ALPHAS_LASSO.
        elasticnet: producto de config.ALPHAS_LASSO y
            config.L1_RATIOS.
        logistica: C en config.CS_LOGISTICA.
        La rejilla se recorre con cvTemporal solo dentro de train
        (D-024); esta función no ajusta ni evalúa.
    """

    rejillas = {
        "ridge": [
            {"alpha": alpha} for alpha in config.ALPHAS_RIDGE
        ],
        "lasso": [
            {"alpha": alpha} for alpha in config.ALPHAS_LASSO
        ],
        "elasticnet": [
            {"alpha": alpha, "l1_ratio": l1Ratio}
            for alpha, l1Ratio
            in product(config.ALPHAS_LASSO, config.L1_RATIOS)
        ],
        "logistica": [
            {"C": c} for c in config.CS_LOGISTICA
        ]
    }

    if nombreModelo not in rejillas:
        raise ValueError(f"Modelo lineal desconocido: {nombreModelo}")

    return rejillas[nombreModelo]


def evaluarRejillaTemporal(nombreModelo, X, y, fechas, nSplits=None):
    """Evalúa la rejilla de un modelo lineal con CV temporal en train.

    Entradas:
        nombreModelo: "ridge", "lasso", "elasticnet" o "logistica".
        X: predictores del conjunto de entrenamiento.
        y: objetivo alineado con X (y_pct_pos para regresión,
            y_bueno para la logística).
        fechas: fechas de lanzamiento alineadas con X.
        nSplits: número de folds; por omisión
            config.CV_TEMPORAL_SPLITS.

    Salida:
        DataFrame con una fila por combinación de la rejilla y las
        columnas modelo, params (texto), un fold_k por fold, media,
        desviacion y error_estandar del criterio, criterio y una
        columna por hiperparámetro.

    Reglas:
        Los folds salen de cvTemporal(fechas): cada fold entrena con
        juegos anteriores y valida con los siguientes. Regresión usa
        RMSE (menor es mejor); la logística usa
        config.SCORING_LOGISTICA ("roc_auc", mayor es mejor). Cada
        fold ajusta un Pipeline nuevo, por lo que la imputación y el
        escalado se aprenden solo con la parte de ajuste del fold.
        Recibe solo datos de train (D-024); no lee ni escribe
        archivos.
    """

    if len(X) != len(y) or len(X) != len(fechas):
        raise ValueError("X, y y fechas deben tener la misma longitud")

    esClasificacion = nombreModelo == "logistica"

    if esClasificacion and config.SCORING_LOGISTICA != "roc_auc":
        raise ValueError(
            f"Criterio no soportado: {config.SCORING_LOGISTICA}"
        )

    criterio = "auc" if esClasificacion else "rmse"

    folds = cvTemporal(fechas, nSplits=nSplits)

    XArreglo = X.reset_index(drop=True)
    yArreglo = pd.Series(y).reset_index(drop=True)

    filas = []

    for params in rejillaHiperparametros(nombreModelo):

        valores = []

        for indiceAjuste, indiceEvaluacion in folds:

            modelo = construirModelo(nombreModelo, **params)

            modelo.fit(
                XArreglo.iloc[indiceAjuste],
                yArreglo.iloc[indiceAjuste]
            )

            XEvaluacion = XArreglo.iloc[indiceEvaluacion]
            yEvaluacion = yArreglo.iloc[indiceEvaluacion]

            if esClasificacion:
                probabilidad = modelo.predict_proba(XEvaluacion)[:, 1]
                valores.append(
                    float(roc_auc_score(yEvaluacion, probabilidad))
                )
            else:
                valores.append(
                    rmse(yEvaluacion, modelo.predict(XEvaluacion))
                )

        valores = np.asarray(valores, dtype=float)

        fila = {
            "modelo": nombreModelo,
            "params": json.dumps(params, sort_keys=True),
            **{
                f"fold_{numero}": valor
                for numero, valor in enumerate(valores, start=1)
            },
            "media": float(valores.mean()),
            "desviacion": float(valores.std(ddof=1)),
            "error_estandar": float(
                valores.std(ddof=1) / np.sqrt(len(valores))
            ),
            "criterio": criterio,
            **params
        }

        filas.append(fila)

    return pd.DataFrame(filas)


def elegirHiperparametros(tablaRejilla):
    """Elige la mejor combinación de una rejilla evaluada.

    Entradas:
        tablaRejilla: salida de evaluarRejillaTemporal().

    Salida:
        Diccionario de hiperparámetros listo para construirModelo().

    Reglas:
        Si el criterio es "rmse" gana la media más baja; si es
        "auc", la más alta. Ante empates exactos gana la primera
        combinación de la rejilla según el orden de config: como
        ALPHAS_RIDGE y ALPHAS_LASSO van en orden ascendente, en Ridge,
        Lasso y ElasticNet gana la menos regularizada (alfa menor); como
        CS_LOGISTICA también es ascendente y C = 1/lambda, en la
        logística gana la más regularizada (C menor).
    """

    if tablaRejilla.empty:
        raise ValueError("La rejilla está vacía")

    criterios = tablaRejilla["criterio"].unique()

    if len(criterios) != 1:
        raise ValueError("La rejilla mezcla criterios")

    if criterios[0] == "rmse":
        posicion = int(np.argmin(tablaRejilla["media"].to_numpy()))
    else:
        posicion = int(np.argmax(tablaRejilla["media"].to_numpy()))

    return json.loads(tablaRejilla["params"].iloc[posicion])


def grupoDeVariable(nombreVariable):
    """Devuelve el grupo de config.GRUPOS_VARIABLES de una variable.

    Entradas:
        nombreVariable: nombre de columna; acepta los indicadores de
            ausencia del imputador ("missingindicator_<columna>").

    Salida:
        Nombre del grupo, o "otro" si ningún prefijo coincide.
    """

    base = nombreVariable.removeprefix("missingindicator_")

    for grupo, prefijos in config.GRUPOS_VARIABLES.items():
        if base.startswith(prefijos):
            return grupo

    return "otro"


def coeficientesLineales(modelo, columnas):
    """Extrae los coeficientes estandarizados de un Pipeline ajustado.

    Entradas:
        modelo: Pipeline ajustado de construirRidge/Lasso/ElasticNet
            (o la logística).
        columnas: nombres de las columnas de X con las que se ajustó.

    Salida:
        DataFrame con variable, grupo, es_indicador, coeficiente y
        sobrevive (coeficiente distinto de cero), en el orden de
        salida del imputador.

    Reglas:
        Los nombres incluyen los indicadores de ausencia que agrega
        SimpleImputer(add_indicator=True). Los coeficientes están en
        la escala estandarizada del StandardScaler.
    """

    imputador = modelo.named_steps["imputacion"]
    estimador = modelo.named_steps["modelo"]

    nombres = list(imputador.get_feature_names_out(list(columnas)))
    coeficientes = np.ravel(estimador.coef_)

    if len(nombres) != len(coeficientes):
        raise ValueError("Los nombres no coinciden con los coeficientes")

    return pd.DataFrame({
        "variable": nombres,
        "grupo": [grupoDeVariable(nombre) for nombre in nombres],
        "es_indicador": [
            nombre.startswith("missingindicator_") for nombre in nombres
        ],
        "coeficiente": coeficientes,
        "sobrevive": coeficientes != 0
    })
