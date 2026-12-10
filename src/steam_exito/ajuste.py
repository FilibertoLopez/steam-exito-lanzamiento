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

S2-04 agrega la búsqueda de hiperparámetros del modelo seleccionado
(buscarHiperparametros, con RandomizedSearchCV y validación cruzada
temporal solo sobre train), la confirmación del ajuste en validación
(compararAjuste) y la curva de validación (curvaValidacion).
"""

import json

import numpy as np
import pandas as pd
from scipy.stats import loguniform, randint
from sklearn.model_selection import RandomizedSearchCV, validation_curve

from steam_exito import config
from steam_exito import modelos_lineales
from steam_exito.datos_modelo import cvTemporal
from steam_exito.modelos_arboles import construirGradientBoosting, construirRandomForest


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


def errorEstandarDiferencia(y, prediccionA, prediccionB, nBootstrap=None, semilla=None, grupos=None):
    """Estima la diferencia de RMSE entre dos modelos y su error estándar.

    Entradas:
        y: objetivo de validación.
        prediccionA, prediccionB: predicciones alineadas con y.
        nBootstrap: número de remuestras; por omisión
            config.N_BOOTSTRAP_ABLACION.
        semilla: por omisión config.SEMILLA.
        grupos: opcional, grupo de cada observación (por ejemplo
            grupo_dev de grupos_desarrollador.parquet), alineado con y.

    Salida:
        Tupla (diferencia, errorEstandar) con
        diferencia = RMSE(A) - RMSE(B) en la muestra completa y
        errorEstandar = desviación estándar de esa diferencia en las
        remuestras.

    Reglas:
        Bootstrap pareado: cada remuestra toma los mismos juegos para
        ambos modelos, por lo que el error estándar refleja solo la
        variación de la diferencia (no la de cada RMSE por separado).
        Con grupos, el bootstrap remuestrea grupos completos (todos los
        juegos de un desarrollador entran o salen juntos), lo que toma en
        cuenta la correlación dentro de cada desarrollador. Sin grupos, el
        resultado no cambia respecto a la versión por juego.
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

    if grupos is None:
        indices = generador.integers(0, len(y), size=(nBootstrap, len(y)))

        remuestras = (
            np.sqrt(errorA[indices].mean(axis=1))
            - np.sqrt(errorB[indices].mean(axis=1))
        )

        return diferencia, float(remuestras.std(ddof=1))

    codigos, unicos = pd.factorize(np.asarray(grupos))

    if len(codigos) != len(y) or (codigos < 0).any():
        raise ValueError("grupos debe tener un valor no nulo por observación")

    nGrupos = len(unicos)
    remuestras = np.empty(nBootstrap)

    for posicion in range(nBootstrap):
        # peso de cada juego = veces que su grupo sale en la remuestra
        pesos = np.bincount(generador.integers(0, nGrupos, nGrupos), minlength=nGrupos)[codigos]
        total = pesos.sum()
        remuestras[posicion] = (
            np.sqrt((pesos * errorA).sum() / total)
            - np.sqrt((pesos * errorB).sum() / total)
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


# ===================== S2-04: ajuste de hiperparámetros =====================

CONSTRUCTORES_CANDIDATO = {
    "rf": construirRandomForest,
    "hgb": construirGradientBoosting
}

PASO_MODELO = "modelo"   # nombre del paso final en los Pipeline de S2-02 y S2-03
SCORING_REGRESION = "neg_root_mean_squared_error"


def construirCandidato(nombreModelo, **params):
    """Construye un candidato de regresión a partir de su nombre canónico.

    Entradas:
        nombreModelo: "rf", "hgb", "ridge", "lasso" o "elasticnet".
        **params: parámetros que sustituyen a config.PARAMS_BASE.

    Salida:
        Pipeline sin ajustar (constructores de modelos_arboles y
        modelos_lineales), con config.SEMILLA.

    Reglas:
        Falla con ValueError si el modelo no es un candidato de regresión.
    """

    if nombreModelo in CONSTRUCTORES_CANDIDATO:
        return CONSTRUCTORES_CANDIDATO[nombreModelo](**params)

    if nombreModelo in ("ridge", "lasso", "elasticnet"):
        return modelos_lineales.construirModelo(nombreModelo, **params)

    raise ValueError(f"Modelo candidato desconocido: {nombreModelo}")


def espacioBusqueda(nombreModelo):
    """Traduce config.ESPACIO_BUSQUEDA a distribuciones de RandomizedSearchCV.

    Entradas:
        nombreModelo: clave de config.ESPACIO_BUSQUEDA ("rf" o "hgb").

    Salida:
        Diccionario "modelo__<parámetro>" -> lista o distribución de scipy.

    Reglas:
        Una lista es categórica; ("log", a, b) es log-uniforme en [a, b];
        ("int", a, b) es entero uniforme en [a, b] (ambos incluidos).
        Falla si el modelo no tiene espacio (los lineales se ajustan con
        la rejilla completa de S2-02) o si el tipo es desconocido.
    """

    if nombreModelo not in config.ESPACIO_BUSQUEDA:
        raise ValueError(f"{nombreModelo} no tiene espacio de búsqueda en config")

    espacio = {}

    for parametro, valores in config.ESPACIO_BUSQUEDA[nombreModelo].items():

        if isinstance(valores, tuple):
            tipo, minimo, maximo = valores
            if tipo == "log":
                distribucion = loguniform(minimo, maximo)
            elif tipo == "int":
                distribucion = randint(minimo, maximo + 1)
            else:
                raise ValueError(f"Tipo de espacio desconocido: {tipo}")
        else:
            distribucion = list(valores)

        espacio[f"{PASO_MODELO}__{parametro}"] = distribucion

    return espacio


def _aNativo(valor):
    """Convierte escalares de numpy a tipos de Python (para JSON)."""

    if isinstance(valor, np.integer):
        return int(valor)
    if isinstance(valor, np.floating):
        return float(valor)
    if isinstance(valor, np.bool_):
        return bool(valor)
    return valor


def _sinPrefijo(params):
    """Quita el prefijo "modelo__" y convierte los valores a tipos nativos."""

    return {
        clave.removeprefix(f"{PASO_MODELO}__"): _aNativo(valor)
        for clave, valor in params.items()
    }


def _verificarSoloTrain(datos, funcion):
    """Falla si datos trae filas que no son de train."""

    if not datos.conjunto.eq("train").all():
        raise ValueError(f"{funcion} solo acepta filas de train (D-024)")


def buscarHiperparametros(nombreModelo, datos, nIter=None, semilla=None):
    """Búsqueda aleatoria de hiperparámetros con validación temporal en train.

    Entradas:
        nombreModelo: clave de config.ESPACIO_BUSQUEDA.
        datos: DatosModelo SOLO con filas de train (datos.subconjunto("train")).
        nIter: combinaciones a probar; por omisión config.N_ITER_BUSQUEDA.
        semilla: por omisión config.SEMILLA.

    Salida:
        Tupla (mejoresParams, bitacora):
        - mejoresParams: diccionario sin prefijo, listo para
          construirCandidato(nombreModelo, **mejoresParams).
        - bitacora: una fila por combinación probada (todas, no solo la
          ganadora) con iteracion, modelo, params (JSON), una columna por
          hiperparámetro, rmse_media, rmse_de (desviación entre folds),
          rmse_fold_1 ... rmse_fold_k, rmse_train_media, tiempo_ajuste_seg
          (suma de los folds) y rango.

    Reglas:
        RandomizedSearchCV con cv=cvTemporal(datos.fechas) (folds hacia
        adelante dentro de train), scoring RMSE y random_state=semilla,
        sin reajuste final (refit=False). Falla si datos trae filas de
        validación o de prueba. Ante empates de RMSE medio gana la
        primera combinación probada.
    """

    _verificarSoloTrain(datos, "buscarHiperparametros")

    if nIter is None:
        nIter = config.N_ITER_BUSQUEDA

    if semilla is None:
        semilla = config.SEMILLA

    folds = cvTemporal(datos.fechas)

    busqueda = RandomizedSearchCV(
        construirCandidato(nombreModelo),
        espacioBusqueda(nombreModelo),
        n_iter=nIter,
        scoring=SCORING_REGRESION,
        cv=folds,
        random_state=semilla,
        refit=False,
        return_train_score=True,
        error_score="raise",
        n_jobs=1
    )

    busqueda.fit(datos.X, datos.y)

    resultados = busqueda.cv_results_
    nFolds = len(folds)

    filas = []

    for posicion, params in enumerate(resultados["params"]):

        params = _sinPrefijo(params)

        fila = {
            "iteracion": posicion + 1,
            "modelo": nombreModelo,
            "params": json.dumps(params, sort_keys=True),
            **{f"param_{clave}": valor for clave, valor in params.items()},
            "rmse_media": -float(resultados["mean_test_score"][posicion]),
            "rmse_de": float(resultados["std_test_score"][posicion])
        }

        for fold in range(nFolds):
            fila[f"rmse_fold_{fold + 1}"] = -float(resultados[f"split{fold}_test_score"][posicion])

        fila["rmse_train_media"] = -float(resultados["mean_train_score"][posicion])
        fila["tiempo_ajuste_seg"] = float(resultados["mean_fit_time"][posicion]) * nFolds

        filas.append(fila)

    bitacora = pd.DataFrame(filas)
    bitacora["rango"] = bitacora["rmse_media"].rank(method="first").astype(int)

    mejor = int(np.argmin(bitacora["rmse_media"].to_numpy()))
    mejoresParams = json.loads(bitacora["params"].iloc[mejor])

    return mejoresParams, bitacora


def compararAjuste(y, prediccionBase, prediccionAjustada, nBootstrap=None, semilla=None):
    """Decide si el ajuste mejora al modelo base en validación.

    Entradas:
        y: objetivo de validación.
        prediccionBase: predicciones con config.PARAMS_BASE.
        prediccionAjustada: predicciones con los parámetros de la búsqueda.
        nBootstrap, semilla: ver errorEstandarDiferencia().

    Salida:
        Diccionario con rmse_base, rmse_ajustado, mejora (= rmse_base -
        rmse_ajustado), ee_mejora y usar_ajuste.

    Reglas:
        Se usa el ajuste solo si la mejora es mayor que 1 error estándar
        de la diferencia (bootstrap pareado); si no, se quedan los
        parámetros base, para no sobreajustar a la validación cruzada.
    """

    diferencia, errorEstandar = errorEstandarDiferencia(
        y, prediccionAjustada, prediccionBase, nBootstrap=nBootstrap, semilla=semilla
    )

    y = np.asarray(y, dtype=float)
    rmseBase = float(np.sqrt(np.mean((y - np.asarray(prediccionBase, dtype=float)) ** 2)))
    rmseAjustado = float(np.sqrt(np.mean((y - np.asarray(prediccionAjustada, dtype=float)) ** 2)))

    mejora = -diferencia

    return {
        "rmse_base": rmseBase,
        "rmse_ajustado": rmseAjustado,
        "mejora": mejora,
        "ee_mejora": errorEstandar,
        "usar_ajuste": bool(mejora > errorEstandar)
    }


def curvaValidacion(nombreModelo, datos, parametro, valores, params=None):
    """Curva de validación de un hiperparámetro con CV temporal en train.

    Entradas:
        nombreModelo: candidato de construirCandidato().
        datos: DatosModelo SOLO con filas de train.
        parametro: hiperparámetro que se varía (sin prefijo).
        valores: valores del hiperparámetro.
        params: resto de hiperparámetros fijos (por omisión los base).

    Salida:
        DataFrame con parametro, valor, rmse_train_media, rmse_train_de,
        rmse_cv_media y rmse_cv_de (media y desviación entre los folds
        de cvTemporal).

    Reglas:
        Falla si datos trae filas de validación o de prueba. La distancia
        entre rmse_cv y rmse_train mide la varianza; el nivel de rmse_train,
        el sesgo.
    """

    _verificarSoloTrain(datos, "curvaValidacion")

    params = {clave: valor for clave, valor in (params or {}).items() if clave != parametro}

    puntajesTrain, puntajesCv = validation_curve(
        construirCandidato(nombreModelo, **params),
        datos.X,
        datos.y,
        param_name=f"{PASO_MODELO}__{parametro}",
        param_range=list(valores),
        cv=cvTemporal(datos.fechas),
        scoring=SCORING_REGRESION,
        n_jobs=1
    )

    return pd.DataFrame({
        "parametro": parametro,
        "valor": list(valores),
        "rmse_train_media": -puntajesTrain.mean(axis=1),
        "rmse_train_de": puntajesTrain.std(axis=1),
        "rmse_cv_media": -puntajesCv.mean(axis=1),
        "rmse_cv_de": puntajesCv.std(axis=1)
    })


def modelosPorAjustar(seleccion):
    """Modelos que pasan a la búsqueda de S2-04 según la regla de selección.

    Entradas:
        seleccion: salida de aplicarReglaSeleccion().

    Salida:
        Lista de modelos: el seleccionado y, si otro candidato elegible
        (dentro de 1 error estándar del mejor) empata con él en
        config.ORDEN_SIMPLICIDAD, también ese.

    Reglas:
        Es la regla "si dos familias empatan, se ajustan las dos con
        config.N_ITER_BUSQUEDA // 2 iteraciones cada una": el empate solo
        puede darse entre modelos con la misma simplicidad (Lasso y
        ElasticNet), porque si no gana el más simple.
    """

    ganador = seleccion.loc[seleccion["seleccionado"]]

    if len(ganador) != 1:
        raise ValueError("La selección debe tener exactamente un modelo seleccionado")

    simplicidad = ganador["simplicidad"].iloc[0]

    empatados = seleccion.loc[
        seleccion["candidato"]
        & seleccion["dentro_1ee"]
        & seleccion["simplicidad"].eq(simplicidad)
    ].sort_values("rmse", kind="stable")

    return list(empatados["modelo"])


# ===================== D-026: grupos finales (S2-05 y S2-06) =====================

COLUMNAS_DECISION_GRUPOS = ("grupo", "delta_rmse", "ee_delta", "decision")
DECISIONES_VALIDAS = {"se queda": True, "se va": False}


def gruposFinales(decision):
    """Convierte la decisión de la ablación en config.GRUPOS_FINALES (regla D-026).

    Entradas:
        decision: DataFrame de 05_decision_grupos.csv (S2-05 y S2-06) con
            una fila por grupo de config.GRUPOS_VARIABLES y las columnas
            grupo, delta_rmse (RMSE sin el grupo - RMSE completo, en
            validación), ee_delta (error estándar de esa diferencia, bootstrap
            pareado por desarrollador) y decision ("se queda" o "se va").

    Salida:
        Tupla con los grupos que se quedan, en el orden de
        config.GRUPOS_VARIABLES.

    Reglas:
        D-026: un grupo se elimina si delta_rmse <= ee_delta. La función
        recalcula la regla y falla si:
        - faltan columnas, falta algún grupo de config.GRUPOS_VARIABLES,
          hay grupos desconocidos o repetidos;
        - alguna decisión no es "se queda" o "se va" (por ejemplo
          "no concluyente": la regla es binaria y ese caso lo decide el
          equipo antes de fijar GRUPOS_FINALES);
        - delta_rmse o ee_delta no son números finitos (NaN, infinito o
          texto): sin este control un NaN contaría como "se va" en silencio;
        - la decisión escrita no coincide con la regla recalculada;
        - no queda ningún grupo.

        Empate: delta_rmse == ee_delta cuenta como "se va" (la regla es <=).
    """

    faltantes = set(COLUMNAS_DECISION_GRUPOS) - set(decision.columns)

    if faltantes:
        raise ValueError(f"Faltan columnas en la decisión de grupos: {sorted(faltantes)}")

    tabla = decision.assign(
        grupo=decision["grupo"].astype(str).str.strip(),
        decision=decision["decision"].astype(str).str.strip().str.lower()
    )

    if tabla["grupo"].duplicated().any():
        raise ValueError("Hay grupos repetidos en la decisión")

    esperados = set(config.GRUPOS_VARIABLES)
    presentes = set(tabla["grupo"])

    if presentes - esperados:
        raise ValueError(f"Grupos desconocidos: {sorted(presentes - esperados)}")

    if esperados - presentes:
        raise ValueError(f"Faltan grupos en la decisión: {sorted(esperados - presentes)}")

    invalidas = sorted(set(tabla["decision"]) - set(DECISIONES_VALIDAS))

    if invalidas:
        raise ValueError(
            f"Decisiones no válidas: {invalidas}; D-026 solo admite 'se queda' o 'se va'"
        )

    tabla = tabla.set_index("grupo")
    numeros = tabla[["delta_rmse", "ee_delta"]].apply(pd.to_numeric, errors="coerce")
    noFinitos = sorted(numeros.index[~np.isfinite(numeros.to_numpy(dtype=float)).all(axis=1)])

    if noFinitos:
        raise ValueError(f"delta_rmse o ee_delta no son números finitos en: {noFinitos}")

    seQuedaRegla = numeros["delta_rmse"] > numeros["ee_delta"]
    seQuedaEscrita = tabla["decision"].map(DECISIONES_VALIDAS)

    discrepancias = sorted(seQuedaRegla.index[seQuedaRegla != seQuedaEscrita])

    if discrepancias:
        raise ValueError(f"La decisión no coincide con la regla D-026 en: {discrepancias}")

    finales = tuple(grupo for grupo in config.GRUPOS_VARIABLES if seQuedaRegla[grupo])

    if not finales:
        raise ValueError("Ningún grupo se queda; revisar la ablación con el equipo")

    return finales
