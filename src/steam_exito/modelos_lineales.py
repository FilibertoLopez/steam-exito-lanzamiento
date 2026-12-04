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

from sklearn.impute import SimpleImputer
from sklearn.linear_model import ElasticNet, Lasso, LogisticRegression, Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from steam_exito import config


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
        Se usa para el objetivo binario y_bueno. La penalización L2
        es la predeterminada de scikit-learn, por lo que no se pasa
        `penalty` (evita avisos de obsolescencia en versiones
        recientes). C = 1/lambda: valores pequeños regularizan más.
        El umbral de decisión se elige después con umbralF1 en
        validación (D-028).
    """

    parametros = _combinarParametros("logistica", params)

    return _construirPipeline(LogisticRegression(**parametros))
