"""Clasificación secundaria de y_bueno (cuartil superior de la cohorte).

Responsable: Alejandra.
Tarea: S2-09 (issue #55). Acuerdos: D-003, D-024, D-025, D-028.

Reglas del módulo:
    - Funciones puras: no leen ni escriben archivos ni imprimen.
    - Todo parámetro sale de config.py; aleatoriedad con config.SEMILLA.
    - La partición de prueba no entra a ninguna función: el umbral, el
      error estándar y la búsqueda de hiperparámetros validan que los
      datos que reciben no contengan filas de "test".
    - La regresión logística se importa de modelos_lineales.py (S2-02,
      PR #79). Mientras ese módulo no esté en main, la logística queda
      fuera de la comparación y se avisa en el script.
"""

import numpy as np
import pandas as pd
from scipy.stats import loguniform, randint

from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    RandomForestClassifier,
)
from sklearn.impute import SimpleImputer
from sklearn.metrics import f1_score, roc_auc_score
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import Pipeline

from steam_exito import config
from steam_exito.datos_modelo import cvTemporal
from steam_exito.metricas import metricasClasificacion, umbralF1

try:
    # S2-02 (Filiberto): logística L2 con imputación y escalado en el Pipeline
    from steam_exito.modelos_lineales import construirLogistica
except ImportError:   # modelos_lineales.py aún no está en main
    construirLogistica = None


# Orden de simplicidad para la regla de 1 error estándar: de más simple a
# más complejo (lineal < bosque < boosting, como en S2-04).
ORDEN_SIMPLICIDAD = ("logistica", "rf", "hgb")

# Columnas del contrato de resultados de clasificación (sprint-2-tareas §5)
COLUMNAS_RESULTADOS = (
    "modelo", "conjunto", "auc", "precision", "recall", "umbral", "prevalencia",
)


def construirRandomForestClasif(**params):
    """Construye un RandomForestClassifier sin ajustar.

    Entradas:
        **params: parámetros que sustituyen a config.PARAMS_BASE["rf"].

    Salida:
        Pipeline sin ajustar: imputación por mediana con indicador ->
        RandomForestClassifier con random_state=config.SEMILLA.

    Reglas:
        Igual que el regresor de S2-03: la imputación vive dentro del
        Pipeline y no se escala (los árboles son invariantes a escala).
    """

    parametros = dict(config.PARAMS_BASE["rf"])
    parametros.update(params)
    parametros["random_state"] = config.SEMILLA

    return Pipeline([
        ("imputacion", SimpleImputer(strategy="median", add_indicator=True)),
        ("modelo", RandomForestClassifier(**parametros)),
    ])


def construirGradientBoostingClasif(**params):
    """Construye un HistGradientBoostingClassifier sin ajustar.

    Entradas:
        **params: parámetros que sustituyen a config.PARAMS_BASE["hgb"].

    Salida:
        Pipeline sin ajustar con un solo paso "modelo".

    Reglas:
        Maneja NaN de forma nativa, así que no se imputa ni se escala.
        early_stopping=False siempre, para que el ajuste sea
        reproducible y no separe una validación interna.
    """

    parametros = dict(config.PARAMS_BASE["hgb"])
    parametros.update(params)
    parametros["random_state"] = config.SEMILLA
    parametros["early_stopping"] = False

    return Pipeline([
        ("modelo", HistGradientBoostingClassifier(**parametros)),
    ])


def constructoresDisponibles():
    """Devuelve los constructores de clasificadores disponibles.

    Salida:
        Diccionario {nombre: constructor} en el orden de
        ORDEN_SIMPLICIDAD. "logistica" solo aparece si
        modelos_lineales.construirLogistica existe (PR #79 fusionado).
    """

    todos = {
        "logistica": construirLogistica,
        "rf": construirRandomForestClasif,
        "hgb": construirGradientBoostingClasif,
    }

    return {
        nombre: todos[nombre]
        for nombre in ORDEN_SIMPLICIDAD
        if todos[nombre] is not None
    }


def construirClasificador(nombreModelo, **params):
    """Construye un clasificador a partir de su nombre canónico.

    Entradas:
        nombreModelo: "logistica", "rf" o "hgb".
        **params: parámetros que sustituyen a los base.

    Salida:
        Pipeline sin ajustar.

    Reglas:
        Falla con ValueError si el modelo no existe o no está disponible.
        Es la función que usará S2-07 con config.PARAMS_CLASIFICADOR.
    """

    constructores = constructoresDisponibles()

    if nombreModelo not in constructores:
        raise ValueError(f"Clasificador no disponible: {nombreModelo}")

    return constructores[nombreModelo](**params)


def _verificarSinPrueba(conjunto):
    """Falla si alguna etiqueta de conjunto es "test"."""

    etiquetas = pd.Series(conjunto).astype(str)

    if etiquetas.eq("test").any():
        raise ValueError("No se permite utilizar el conjunto de prueba")


def umbralValidacion(y, p, conjunto):
    """Elige el umbral que maximiza F1, solo con datos de validación.

    Entradas:
        y: objetivo binario (y_bueno) de validación.
        p: probabilidades predichas para esas mismas filas.
        conjunto: etiqueta del conjunto ("valid") o Serie con la
            etiqueta de cada fila (DatosModelo.conjunto).

    Salida:
        Umbral (float) de metricas.umbralF1.

    Reglas:
        D-028 y D-025: el umbral se elige en validación y no se vuelve a
        elegir. Falla con ValueError si alguna fila no es "valid"; en
        particular, nunca acepta filas de prueba.
    """

    if isinstance(conjunto, str):
        etiquetas = pd.Series([conjunto] * len(np.asarray(y)))
    else:
        etiquetas = pd.Series(conjunto).astype(str)

    if len(etiquetas) != len(np.asarray(y)):
        raise ValueError("conjunto debe tener una etiqueta por fila")

    _verificarSinPrueba(etiquetas)

    if not etiquetas.eq("valid").all():
        raise ValueError("El umbral solo se elige con validación")

    return umbralF1(y, p)


def probabilidadPositiva(modelo, X):
    """Devuelve la probabilidad predicha de la clase y_bueno = 1."""

    clases = list(modelo.classes_)

    return modelo.predict_proba(X)[:, clases.index(1)]


def metricasConF1(y, p, umbral):
    """Métricas de clasificación del contrato más F1.

    Entradas:
        y, p: objetivo binario y probabilidades.
        umbral: umbral elegido en validación.

    Salida:
        Diccionario con auc, precision, recall, umbral, prevalencia y f1.
    """

    metricas = metricasClasificacion(y, p, umbral)
    yhat = (np.asarray(p, dtype=float) >= umbral).astype(int)
    metricas["f1"] = float(
        f1_score(np.asarray(y, dtype=int), yhat, zero_division=0)
    )

    return metricas


def evaluarClasificador(nombre, modelo, train, valid):
    """Ajusta un clasificador en train y lo evalúa en train y validación.

    Entradas:
        nombre: nombre del modelo para la tabla.
        modelo: Pipeline sin ajustar.
        train, valid: DatosModelo de entrenamiento y validación.

    Salida:
        (filas, pValid): lista de dos diccionarios (train y valid) con
        las columnas del contrato más f1, y las probabilidades de
        validación (para curvas y errores estándar).

    Reglas:
        Ajusta solo con train. El umbral se elige con validación y se
        aplica igual a train. Falla si recibe filas de prueba.
    """

    _verificarSinPrueba(train.conjunto)
    _verificarSinPrueba(valid.conjunto)

    modelo.fit(train.X, train.yBueno)

    pTrain = probabilidadPositiva(modelo, train.X)
    pValid = probabilidadPositiva(modelo, valid.X)

    umbral = umbralValidacion(valid.yBueno, pValid, valid.conjunto)

    filas = [
        {"modelo": nombre, "conjunto": "train",
         **metricasConF1(train.yBueno, pTrain, umbral)},
        {"modelo": nombre, "conjunto": "valid",
         **metricasConF1(valid.yBueno, pValid, umbral)},
    ]

    return filas, pValid


def errorEstandarAuc(y, probabilidades, nRemuestras, semilla=config.SEMILLA):
    """Errores estándar de AUC por bootstrap, con las mismas remuestras.

    Entradas:
        y: objetivo binario de validación.
        probabilidades: diccionario {modelo: probabilidades de validación}.
        nRemuestras: número de remuestras bootstrap.
        semilla: semilla del generador.

    Salida:
        DataFrame indexado por modelo con auc, ee_auc (error estándar del
        AUC), dif_mejor (AUC del mejor − AUC del modelo) y ee_dif (error
        estándar de esa diferencia pareada).

    Reglas:
        Todos los modelos usan las mismas remuestras (diferencia pareada,
        como en D-026). Remuestrea juegos; las remuestras sin ambas clases
        se descartan.
    """

    y = np.asarray(y, dtype=int)

    if not probabilidades:
        raise ValueError("Se requiere al menos un modelo")

    nombres = list(probabilidades)
    matriz = np.column_stack(
        [np.asarray(probabilidades[n], dtype=float) for n in nombres]
    )

    if matriz.shape[0] != y.size:
        raise ValueError("Las probabilidades no coinciden con y")

    aucs = np.array([roc_auc_score(y, matriz[:, j]) for j in range(len(nombres))])
    mejor = int(np.argmax(aucs))

    rng = np.random.default_rng(semilla)
    remuestras = []

    for _ in range(nRemuestras):
        indices = rng.integers(0, y.size, y.size)
        if np.unique(y[indices]).size < 2:
            continue
        remuestras.append([
            roc_auc_score(y[indices], matriz[indices, j])
            for j in range(len(nombres))
        ])

    if len(remuestras) < 2:
        raise ValueError("No hay remuestras suficientes con ambas clases")

    remuestras = np.asarray(remuestras)
    diferencias = remuestras[:, [mejor]] - remuestras

    return pd.DataFrame(
        {
            "auc": aucs,
            "ee_auc": remuestras.std(axis=0, ddof=1),
            "dif_mejor": aucs[mejor] - aucs,
            "ee_dif": diferencias.std(axis=0, ddof=1),
        },
        index=pd.Index(nombres, name="modelo"),
    )


def elegirClasificador(tablaAuc, aucBaselines):
    """Aplica la regla de selección del clasificador (S2-09).

    Entradas:
        tablaAuc: salida de errorEstandarAuc (solo modelos candidatos).
        aucBaselines: iterable con el AUC de validación de los baselines
            (prevalencia constante y cohorte previa).

    Salida:
        Nombre del modelo elegido.

    Reglas:
        1. Solo compiten los modelos que superan el AUC de todos los
           baselines en validación.
        2. Gana el mayor AUC; si otros quedan a ≤ 1 error estándar de la
           diferencia pareada, gana el más simple según ORDEN_SIMPLICIDAD.
        Falla con ValueError si ningún modelo supera los baselines.
    """

    referencia = max(float(a) for a in aucBaselines)
    candidatos = tablaAuc.loc[tablaAuc["auc"] > referencia]

    if candidatos.empty:
        raise ValueError("Ningún clasificador supera los baselines")

    mejorAuc = candidatos["auc"].max()
    empatados = candidatos.loc[
        mejorAuc - candidatos["auc"] <= candidatos["ee_dif"]
    ].index

    orden = {nombre: i for i, nombre in enumerate(ORDEN_SIMPLICIDAD)}

    return min(empatados, key=lambda n: orden.get(n, len(orden)))


def _distribucion(especificacion):
    """Convierte una entrada de config.ESPACIO_BUSQUEDA a scikit-learn.

    Lista o tupla de valores -> categórico; ("log", a, b) -> log-uniforme;
    ("int", a, b) -> entero uniforme en [a, b].
    """

    if (
        isinstance(especificacion, tuple)
        and len(especificacion) == 3
        and especificacion[0] in ("log", "int")
    ):
        tipo, inferior, superior = especificacion
        if tipo == "log":
            return loguniform(inferior, superior)
        return randint(inferior, superior + 1)

    return list(especificacion)


def espacioBusquedaClasif(nombreModelo):
    """Espacio de búsqueda del clasificador, con prefijo de Pipeline.

    Entradas:
        nombreModelo: "logistica", "rf" o "hgb".

    Salida:
        Diccionario {"modelo__param": distribución} para RandomizedSearchCV.

    Reglas:
        rf y hgb usan config.ESPACIO_BUSQUEDA (el mismo que S2-04);
        logistica usa config.CS_LOGISTICA (S2-02). Falla si no hay espacio.
    """

    if nombreModelo in config.ESPACIO_BUSQUEDA:
        espacio = config.ESPACIO_BUSQUEDA[nombreModelo]
    elif nombreModelo == "logistica" and hasattr(config, "CS_LOGISTICA"):
        espacio = {"C": list(config.CS_LOGISTICA)}
    else:
        raise ValueError(f"Sin espacio de búsqueda para: {nombreModelo}")

    return {
        f"modelo__{parametro}": _distribucion(valores)
        for parametro, valores in espacio.items()
    }


def buscarHiperparametrosClasif(nombreModelo, train, nIter, semilla=config.SEMILLA):
    """Búsqueda aleatoria reducida del clasificador con CV temporal en train.

    Entradas:
        nombreModelo: clasificador elegido ("logistica", "rf" o "hgb").
        train: DatosModelo solo de entrenamiento.
        nIter: iteraciones (config.N_ITER_BUSQUEDA_CLASIF).
        semilla: semilla de la búsqueda.

    Salida:
        (mejoresParams, bitacora): parámetros sin el prefijo "modelo__" y
        DataFrame con todas las combinaciones probadas (parámetros, AUC
        medio, desviación entre folds y tiempo de ajuste).

    Reglas:
        D-024: solo train, con cvTemporal (validación hacia adelante) y
        scoring AUC (D-028). Falla si train trae filas que no sean
        "train", en particular de prueba.
    """

    _verificarSinPrueba(train.conjunto)

    if not train.conjunto.eq("train").all():
        raise ValueError("La búsqueda solo usa el conjunto de entrenamiento")

    busqueda = RandomizedSearchCV(
        construirClasificador(nombreModelo),
        param_distributions=espacioBusquedaClasif(nombreModelo),
        n_iter=nIter,
        scoring="roc_auc",
        cv=cvTemporal(train.fechas),
        random_state=semilla,
        refit=False,
    )
    busqueda.fit(train.X, train.yBueno)

    resultados = pd.DataFrame(busqueda.cv_results_)
    columnasParams = [c for c in resultados.columns if c.startswith("param_")]

    bitacora = resultados[
        columnasParams
        + ["mean_test_score", "std_test_score", "mean_fit_time", "rank_test_score"]
    ].rename(columns={
        "mean_test_score": "auc_cv_media",
        "std_test_score": "auc_cv_desv",
        "mean_fit_time": "tiempo_ajuste_seg",
        "rank_test_score": "rango",
    })
    bitacora.columns = [
        c.replace("param_modelo__", "") for c in bitacora.columns
    ]
    bitacora.insert(0, "modelo", nombreModelo)

    mejores = {
        clave.replace("modelo__", ""): _valorNativo(valor)
        for clave, valor in busqueda.best_params_.items()
    }

    return mejores, bitacora.sort_values("rango").reset_index(drop=True)


def _valorNativo(valor):
    """Convierte escalares de numpy a tipos de Python (para config.py)."""

    if isinstance(valor, np.generic):
        return valor.item()

    return valor


def confirmarAjuste(aucBase, aucAjustado, eeDif):
    """Decide si los parámetros ajustados reemplazan a los base.

    Entradas:
        aucBase, aucAjustado: AUC de validación de cada versión.
        eeDif: error estándar de la diferencia pareada de AUC.

    Salida:
        True si el ajuste mejora al base por más de 1 error estándar.

    Reglas:
        Misma regla que S2-04: si no mejora por más de 1 EE, se quedan
        los parámetros base (evita sobreajustar a la CV).
    """

    return (aucAjustado - aucBase) > eeDif
