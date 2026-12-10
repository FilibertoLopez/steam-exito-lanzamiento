"""Evaluación final en prueba (una sola vez) y análisis de errores.

Responsable: Alejandra.
Tarea: S2-07 (issue #53). Acuerdos: D-020, D-023, D-024, D-025, D-026, D-028.

Reglas del módulo:
    - Funciones puras: no leen ni escriben archivos, no imprimen y no
      llaman a git. El script scripts/s2_07_evaluacion_final.py junta los
      hechos (etiquetas, estado del árbol, archivos) y se los pasa.
    - Todo parámetro sale de config.py; aleatoriedad con config.SEMILLA.
    - Este módulo es, con S2-08, el único autorizado a recibir filas de
      prueba (test_arquitectura.py). Aun así no las pide: las recibe ya
      cargadas en un DatosModelo.
    - El modelo y el clasificador se reajustan con train ∪ validación con
      los parámetros congelados (D-025). El umbral del clasificador NO se
      vuelve a elegir: es config.PARAMS_CLASIFICADOR["umbral"].
"""

import numpy as np
import pandas as pd

from steam_exito import config
from steam_exito.baselines import (
    baselineCohortePrevia,
    baselineMediaTrain,
    baselineOLS,
)
from steam_exito.datos_modelo import DatosModelo, columnasPredictoras
from steam_exito.metricas import (
    metricasClasificacion,
    metricasRegresion,
    umbralF1,
)
from steam_exito.modelos_arboles import (
    construirGradientBoosting,
    construirRandomForest,
)
from steam_exito.modelos_clasificacion import (
    construirClasificador,
    probabilidadPositiva,
)
from steam_exito.modelos_lineales import construirModelo as _construirLineal


# Etiqueta de git que congela el candidato (S2-04)
ETIQUETA_CANDIDATO = "candidato-v1"

# Constantes que S2-07 necesita de config.py y que no estaban en el parche
# S2-00. Si falta alguna, la lista de verificación falla (cambio a
# coordinar con Filiberto, dueño de config.py).
CONSTANTES_REQUERIDAS = (
    "N_BOOTSTRAP",
    "MIN_JUEGOS_SUBGRUPO",
    "B1_PRUEBA_ESPERADO",
    "TOLERANCIA_B1",
    "NIVEL_CONFIANZA",
    "N_BINS_CALIBRACION",
)

# Nombres de los modelos en las tablas de resultados (mismos que 06a y 06d)
MODELO_FINAL = "modelo_final"
CLASIFICADOR_FINAL = "clasificador_final"
B1 = "B1_media_train"
B1_TRAIN_VALID = "B1_media_train_valid"
B2 = "B2_cohorte_previa"
B3 = "B3_OLS"
PREVALENCIA = "prevalencia_constante"
PREVALENCIA_COHORTE = "prevalencia_cohorte_previa"

LINEALES = ("ridge", "lasso", "elasticnet")


# ---------------------------------------------------------------------------
# 1. Lista de verificación previa
# ---------------------------------------------------------------------------

def verificarPrerrequisitos(
    etiquetas,
    candidatoEnHistoria,
    estadoGit,
    existeMarca,
    paramsCandidato,
    paramsClasificador,
    gruposFinales,
    constantesFaltantes=(),
):
    """Revisa la lista de verificación previa de S2-07.

    Entradas:
        etiquetas: etiquetas de git del repositorio (lista de str).
        candidatoEnHistoria: True si la etiqueta candidato-v1 es ancestro
            de HEAD (el código que corre contiene el candidato congelado).
        estadoGit: salida de `git status --porcelain` (str).
        existeMarca: True si ya existe reports/metrics/09_prueba_ejecutada.json.
        paramsCandidato: config.PARAMS_CANDIDATO.
        paramsClasificador: config.PARAMS_CLASIFICADOR.
        gruposFinales: config.GRUPOS_FINALES.
        constantesFaltantes: nombres de CONSTANTES_REQUERIDAS que no
            existen en config.

    Salida:
        Lista de problemas (str). Vacía = se puede correr.

    Reglas:
        Falla si falta la etiqueta candidato-v1, PARAMS_CANDIDATO,
        GRUPOS_FINALES o PARAMS_CLASIFICADOR (con umbral en (0, 1)), si el
        árbol de git no está limpio o si la prueba ya se ejecutó.
    """

    problemas = []

    if existeMarca:
        problemas.append(
            "La prueba YA se ejecutó (existe 09_prueba_ejecutada.json). "
            "Está prohibido repetir la corrida."
        )

    if ETIQUETA_CANDIDATO not in set(etiquetas):
        problemas.append(f"No existe la etiqueta de git '{ETIQUETA_CANDIDATO}' (S2-04).")
    elif not candidatoEnHistoria:
        problemas.append(
            f"La etiqueta '{ETIQUETA_CANDIDATO}' no está en la historia de HEAD: "
            "actualiza tu rama con main."
        )

    if str(estadoGit).strip():
        problemas.append(
            "El árbol de git no está limpio (git status --porcelain no está vacío): "
            "haz commit o descarta los cambios."
        )

    candidato = paramsCandidato or {}
    if not candidato.get("modelo"):
        problemas.append("config.PARAMS_CANDIDATO['modelo'] está vacío (S2-04).")
    elif candidato["modelo"] not in modelosRegresionConocidos():
        problemas.append(f"Modelo candidato desconocido: {candidato['modelo']}.")

    clasificador = paramsClasificador or {}
    if not clasificador.get("modelo"):
        problemas.append("config.PARAMS_CLASIFICADOR['modelo'] está vacío (S2-09).")
    umbral = clasificador.get("umbral")
    if umbral is None or not 0 < float(umbral) < 1:
        problemas.append("config.PARAMS_CLASIFICADOR['umbral'] falta o no está en (0, 1) (S2-09).")

    if not gruposFinales:
        problemas.append("config.GRUPOS_FINALES está vacío (D-026, S2-05/S2-06).")
    else:
        desconocidos = set(gruposFinales) - set(config.GRUPOS_VARIABLES)
        if desconocidos:
            problemas.append(f"Grupos desconocidos en GRUPOS_FINALES: {sorted(desconocidos)}.")

    for nombre in constantesFaltantes:
        problemas.append(f"Falta config.{nombre} (cambio a coordinar con Filiberto).")

    return problemas


# ---------------------------------------------------------------------------
# 2. Modelos congelados
# ---------------------------------------------------------------------------

def modelosRegresionConocidos():
    """Nombres canónicos de regresores que S2-07 sabe construir."""

    return (B3, *LINEALES, "rf", "hgb")


def construirRegresor(nombreModelo, **params):
    """Construye el regresor congelado a partir de su nombre canónico.

    Entradas:
        nombreModelo: "B3_OLS", "ridge", "lasso", "elasticnet", "rf" o
            "hgb" (nombres de config.MODELOS_CANDIDATOS en S2-04).
        **params: hiperparámetros congelados (PARAMS_CANDIDATO["params"]).

    Salida:
        Pipeline sin ajustar, con imputación (y escalado en los lineales)
        dentro y random_state=config.SEMILLA donde aplica.

    Reglas:
        Falla con ValueError si el nombre no existe. Equivale a
        ajuste.construirCandidato (S2-04) más B3_OLS.
    """

    if nombreModelo == B3:
        if params:
            raise ValueError("B3_OLS no recibe hiperparámetros")
        return baselineOLS()
    if nombreModelo == "rf":
        return construirRandomForest(**params)
    if nombreModelo == "hgb":
        return construirGradientBoosting(**params)
    if nombreModelo in LINEALES:
        return _construirLineal(nombreModelo, **params)

    raise ValueError(f"Regresor no disponible: {nombreModelo}")


def columnasFinales(X, gruposFinales, columnasExcluir=()):
    """Columnas del modelo final según GRUPOS_FINALES (D-026).

    Entradas:
        X: predictores completos (todas las columnas de prepararDatos).
        gruposFinales: tupla de grupos de config.GRUPOS_VARIABLES.
        columnasExcluir: columnas sueltas que también se quitan (por
            ejemplo, las Pre* de ficha_ si la ablación de S2-05 las quita).

    Salida:
        Lista de columnas, en el orden de X.
    """

    columnas = columnasPredictoras(X, grupos=tuple(gruposFinales))
    columnas = [c for c in columnas if c not in set(columnasExcluir)]

    if not columnas:
        raise ValueError("El modelo final se quedó sin predictores")

    return columnas


def _filtrar(datos, conjuntos):
    """DatosModelo con las filas de los conjuntos indicados."""

    mascara = datos.conjunto.isin(conjuntos)

    if not mascara.any():
        raise ValueError(f"Conjuntos no disponibles: {conjuntos}")

    return DatosModelo(
        X=datos.X.loc[mascara].copy(),
        y=datos.y.loc[mascara].copy(),
        yBueno=datos.yBueno.loc[mascara].copy(),
        conjunto=datos.conjunto.loc[mascara].copy(),
        fechas=datos.fechas.loc[mascara].copy(),
        anio=datos.anio.loc[mascara].copy(),
    )


def dividirFinal(datos):
    """Separa train ∪ validación (ajuste final) y prueba.

    Entradas:
        datos: DatosModelo con train, valid y test
            (prepararDatos(incluirPrueba=True), solo en el script S2-07).

    Salida:
        (ajuste, prueba): dos DatosModelo.

    Reglas:
        Falla si falta alguno de los tres conjuntos.
    """

    faltan = {"train", "valid", "test"} - set(datos.conjunto.unique())

    if faltan:
        raise ValueError(f"Faltan conjuntos: {sorted(faltan)}")

    return _filtrar(datos, ("train", "valid")), _filtrar(datos, ("test",))


# ---------------------------------------------------------------------------
# 3. Predicción única en prueba
# ---------------------------------------------------------------------------

def prediccionesPrueba(datos, paramsCandidato, gruposFinales, paramsClasificador,
                       columnasExcluir=()):
    """Reajusta los modelos congelados y predice la prueba una sola vez.

    Entradas:
        datos: DatosModelo con train, valid y test y TODAS las columnas
            predictoras (el clasificador y B3 usan todas, como en S2-09 y
            S2-01; el modelo final usa GRUPOS_FINALES).
        paramsCandidato: {"modelo": nombre, "params": {...}} (S2-04).
        gruposFinales: tupla de grupos (D-026).
        paramsClasificador: {"modelo", "params", "umbral"} (S2-09).
        columnasExcluir: columnas sueltas que se quitan del modelo final.

    Salida:
        Diccionario con:
            "regresion": {modelo: predicciones en prueba (np.ndarray)}
            "clasificacion": {modelo: probabilidades en prueba}
            "umbrales": {modelo: umbral fijo de validación}
            "modelos": {"modelo_final": Pipeline, "clasificador_final": Pipeline}
            "columnas": columnas del modelo final

    Reglas:
        - D-025: modelo final, B3 y clasificador se ajustan con
          train ∪ validación y parámetros congelados.
        - B1 es la media de train (definición de la decisión 0003); se
          agrega B1_media_train_valid solo como referencia informativa.
        - B2 usa train ∪ validación como cohortes previas (D-023).
        - Umbrales: el del clasificador es PARAMS_CLASIFICADOR["umbral"];
          el de la cohorte previa se elige con umbralF1 en validación
          (con cohortes de train), y el de la prevalencia constante es la
          propia prevalencia de train, como en 06a.
    """

    ajuste, prueba = dividirFinal(datos)
    train = _filtrar(datos, ("train",))
    valid = _filtrar(datos, ("valid",))
    nPrueba = len(prueba.y)

    # --- regresión ---
    columnas = columnasFinales(datos.X, gruposFinales, columnasExcluir)
    modelo = construirRegresor(paramsCandidato["modelo"], **paramsCandidato.get("params", {}))
    modelo.fit(ajuste.X[columnas], ajuste.y)

    modeloOLS = baselineOLS()
    modeloOLS.fit(ajuste.X, ajuste.y)

    regresion = {
        MODELO_FINAL: np.asarray(modelo.predict(prueba.X[columnas]), dtype=float),
        B1: baselineMediaTrain(train.y, nPrueba),
        B1_TRAIN_VALID: baselineMediaTrain(ajuste.y, nPrueba),
        B2: baselineCohortePrevia(datos, conjunto="test"),
        B3: np.asarray(modeloOLS.predict(prueba.X), dtype=float),
    }

    # --- clasificación ---
    clasificador = construirClasificador(
        paramsClasificador["modelo"], **paramsClasificador.get("params", {})
    )
    clasificador.fit(ajuste.X, ajuste.yBueno)

    prevalenciaTrain = float(np.mean(train.yBueno))
    cohorteValid = baselineCohortePrevia(datos, conjunto="valid", clasificacion=True)

    clasificacion = {
        CLASIFICADOR_FINAL: probabilidadPositiva(clasificador, prueba.X),
        PREVALENCIA: baselineMediaTrain(train.yBueno, nPrueba),
        PREVALENCIA_COHORTE: baselineCohortePrevia(datos, conjunto="test", clasificacion=True),
    }

    umbrales = {
        CLASIFICADOR_FINAL: float(paramsClasificador["umbral"]),
        PREVALENCIA: prevalenciaTrain,
        PREVALENCIA_COHORTE: umbralF1(valid.yBueno, cohorteValid),
    }

    return {
        "regresion": regresion,
        "clasificacion": clasificacion,
        "umbrales": umbrales,
        "modelos": {MODELO_FINAL: modelo, CLASIFICADOR_FINAL: clasificador},
        "columnas": columnas,
    }


# ---------------------------------------------------------------------------
# 4. Métricas en prueba
# ---------------------------------------------------------------------------

def tablaRegresionPrueba(y, predicciones):
    """Métricas de regresión en prueba (contrato: modelo, conjunto, rmse, mae, sesgo)."""

    return pd.DataFrame([
        {"modelo": nombre, "conjunto": "test", **metricasRegresion(y, pred)}
        for nombre, pred in predicciones.items()
    ])


def tablaClasificacionPrueba(y, probabilidades, umbrales):
    """Métricas de clasificación en prueba con umbrales fijos de validación.

    Salida:
        DataFrame con modelo, conjunto, auc, precision, recall, umbral,
        prevalencia (contrato de clasificación).
    """

    return pd.DataFrame([
        {"modelo": nombre, "conjunto": "test",
         **metricasClasificacion(y, prob, umbrales[nombre])}
        for nombre, prob in probabilidades.items()
    ])


def verificarB1(tablaRegresion, esperado, tolerancia):
    """Compara B1 en prueba con la referencia de la decisión 0003.

    Entradas:
        tablaRegresion: salida de tablaRegresionPrueba.
        esperado: {"rmse": 0.150, "sesgo": 0.067} (config.B1_PRUEBA_ESPERADO).
        tolerancia: diferencia absoluta máxima aceptada (config.TOLERANCIA_B1).

    Salida:
        Diccionario con los valores observados y esperados y coincide (bool).
        Si no coincide, se investiga antes de interpretar (no se repite
        la corrida).
    """

    fila = tablaRegresion.loc[tablaRegresion["modelo"].eq(B1)].iloc[0]
    salida = {"coincide": True}

    for metrica in ("rmse", "sesgo"):
        observado = float(fila[metrica])
        salida[f"{metrica}_observado"] = observado
        salida[f"{metrica}_esperado"] = float(esperado[metrica])
        if abs(observado - float(esperado[metrica])) > tolerancia:
            salida["coincide"] = False

    return salida


# ---------------------------------------------------------------------------
# 5. Contraste de H0 con bootstrap por desarrollador
# ---------------------------------------------------------------------------

def gruposBootstrap(indice, grupos=None):
    """Grupo de remuestreo de cada juego de prueba.

    Entradas:
        indice: app_id de las filas de prueba (en orden).
        grupos: Serie app_id -> grupo_dev (grupos_desarrollador.parquet,
            S2-00) o None si el archivo no existe.

    Salida:
        (Serie de grupos alineada con indice, tipo) donde tipo es
        "desarrollador" o "juego".

    Reglas:
        Con grupos, se remuestrea por desarrollador (D-026, S2-07). Sin
        grupos, cada juego es su propio grupo (respaldo de D-026, se
        reporta como limitación). Falla si a algún juego le falta grupo.
    """

    indice = pd.Index(indice)

    if grupos is None:
        return pd.Series(indice.astype(str), index=indice, name="grupo"), "juego"

    alineados = pd.Series(grupos).reindex(indice)

    if alineados.isna().any():
        faltan = int(alineados.isna().sum())
        raise ValueError(f"{faltan} juegos de prueba no tienen grupo de desarrollador")

    return alineados.rename("grupo"), "desarrollador"


def contrasteH0(y, prediccionModelo, prediccionReferencia, grupos,
                nBootstrap=None, nivel=None, semilla=None):
    """Contraste de la hipótesis nula general contra B2 (§4.6).

    Entradas:
        y: objetivo de prueba.
        prediccionModelo: predicciones del modelo final.
        prediccionReferencia: predicciones de B2 (cohorte previa).
        grupos: grupo de remuestreo de cada juego (gruposBootstrap).
        nBootstrap: remuestras; por omisión config.N_BOOTSTRAP.
        nivel: nivel de confianza; por omisión config.NIVEL_CONFIANZA.
        semilla: por omisión config.SEMILLA.

    Salida:
        DataFrame con una fila por métrica (rmse, mae): modelo,
        referencia, delta = modelo − referencia, ee, ic_inf, ic_sup,
        rechaza_h0, n_grupos, n_bootstrap.

    Reglas:
        - Bootstrap por conglomerados: se remuestrean grupos con
          reemplazo y entran todos sus juegos; las mismas remuestras
          para ambos modelos (pareado).
        - IC por percentiles. Regla fijada de antemano: se rechaza H0 si
          el IC de ΔRMSE no incluye 0 (rechaza_h0 de la fila mae es solo
          descriptivo). Delta negativo = el modelo mejora a B2.
    """

    if nBootstrap is None:
        nBootstrap = config.N_BOOTSTRAP
    if nivel is None:
        nivel = config.NIVEL_CONFIANZA
    if semilla is None:
        semilla = config.SEMILLA

    y = np.asarray(y, dtype=float)
    prediccionModelo = np.asarray(prediccionModelo, dtype=float)
    prediccionReferencia = np.asarray(prediccionReferencia, dtype=float)

    if not (len(y) == len(prediccionModelo) == len(prediccionReferencia) == len(grupos)):
        raise ValueError("y, predicciones y grupos deben tener la misma longitud")
    if len(y) == 0:
        raise ValueError("No hay observaciones")

    errorModelo = y - prediccionModelo
    errorReferencia = y - prediccionReferencia

    codigos, unicos = pd.factorize(pd.Series(grupos).to_numpy())
    nGrupos = len(unicos)

    # sumas por grupo: con ellas cada remuestra es un producto matricial
    juegosPorGrupo = np.bincount(codigos, minlength=nGrupos)
    sumas = {
        ("rmse", "modelo"): np.bincount(codigos, errorModelo ** 2, nGrupos),
        ("rmse", "referencia"): np.bincount(codigos, errorReferencia ** 2, nGrupos),
        ("mae", "modelo"): np.bincount(codigos, np.abs(errorModelo), nGrupos),
        ("mae", "referencia"): np.bincount(codigos, np.abs(errorReferencia), nGrupos),
    }

    rng = np.random.default_rng(semilla)
    conteos = np.empty((nBootstrap, nGrupos))
    for b in range(nBootstrap):
        conteos[b] = np.bincount(rng.integers(0, nGrupos, nGrupos), minlength=nGrupos)

    juegos = conteos @ juegosPorGrupo
    alfa = (1 - nivel) / 2
    filas = []

    for metrica in ("rmse", "mae"):
        transformar = np.sqrt if metrica == "rmse" else (lambda v: v)
        puntual = {
            lado: float(transformar(sumas[(metrica, lado)].sum() / len(y)))
            for lado in ("modelo", "referencia")
        }
        remuestras = (
            transformar(conteos @ sumas[(metrica, "modelo")] / juegos)
            - transformar(conteos @ sumas[(metrica, "referencia")] / juegos)
        )
        icInf, icSup = np.quantile(remuestras, [alfa, 1 - alfa])
        filas.append({
            "metrica": metrica,
            "modelo": puntual["modelo"],
            "referencia": puntual["referencia"],
            "delta": puntual["modelo"] - puntual["referencia"],
            "ee": float(remuestras.std(ddof=1)),
            "ic_inf": float(icInf),
            "ic_sup": float(icSup),
            "rechaza_h0": bool(icInf > 0 or icSup < 0),
            "n_grupos": nGrupos,
            "n_bootstrap": nBootstrap,
        })

    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# 6. Análisis de errores
# ---------------------------------------------------------------------------

def etiquetaTrimestre(fechas):
    """Etiqueta de cohorte trimestral, p. ej. "2023T3"."""

    fechas = pd.to_datetime(pd.Series(fechas))
    return (fechas.dt.year.astype(str) + "T" + fechas.dt.quarter.astype(str)).rename("trimestre")


def etiquetaPrecio(precioRango):
    """Etiqueta legible de precio_rango con los cortes de config.CORTES_PRECIO.

    "0 gratis", "1 (0, 5]", ..., "5 > 40"; NaN = "sin dato". El número
    inicial conserva el orden de los rangos al ordenar las etiquetas.
    """

    cortes = list(config.CORTES_PRECIO)
    nombres = {0: "0 gratis"}
    for i in range(1, len(cortes)):
        nombres[i] = f"{i} ({cortes[i - 1]}, {cortes[i]}]"
    nombres[len(cortes)] = f"{len(cortes)} > {cortes[-1]}"

    rango = pd.Series(precioRango)
    return rango.map(lambda v: "sin dato" if pd.isna(v) else nombres[int(v)]).rename("precio")


def etiquetaHistorial(sinHistorial):
    """"con historial" / "sin historial" a partir de dev_sin_historial."""

    serie = pd.Series(sinHistorial)
    return serie.map(
        lambda v: "sin dato" if pd.isna(v) else ("sin historial" if bool(v) else "con historial")
    ).rename("historial")


def columnasGenero():
    """Columnas gen_ de género y etiqueta de mercado (como en variables_generos)."""

    generos = [f"gen_{g.replace(' ', '_')}" for g in config.GENEROS_JUEGO]
    mercado = ["gen_mkt_" + "".join(e.split()) for e in config.ETIQUETAS_MARKETING]
    return generos + mercado


def erroresPorSubgrupo(y, predicciones, etiquetas, nombreGrupo, minJuegos=None):
    """RMSE, MAE y sesgo por subgrupo para cada modelo.

    Entradas:
        y: objetivo de prueba.
        predicciones: {modelo: predicciones} alineadas con y.
        etiquetas: subgrupo de cada juego (misma longitud que y).
        nombreGrupo: nombre del análisis ("trimestre", "precio", ...).
        minJuegos: por omisión config.MIN_JUEGOS_SUBGRUPO.

    Salida:
        DataFrame largo: grupo, subgrupo, n, modelo, rmse, mae, sesgo,
        n_suficiente (n >= minJuegos). Se reportan todos los subgrupos;
        los pequeños quedan marcados para no interpretarlos.
    """

    if minJuegos is None:
        minJuegos = config.MIN_JUEGOS_SUBGRUPO

    y = np.asarray(y, dtype=float)
    etiquetas = np.asarray(pd.Series(etiquetas).astype(str))

    if len(etiquetas) != len(y):
        raise ValueError("etiquetas debe tener una entrada por juego")

    filas = []
    for subgrupo in sorted(pd.unique(etiquetas)):
        mascara = etiquetas == subgrupo
        for nombre, pred in predicciones.items():
            pred = np.asarray(pred, dtype=float)
            filas.append({
                "grupo": nombreGrupo,
                "subgrupo": subgrupo,
                "n": int(mascara.sum()),
                "modelo": nombre,
                **metricasRegresion(y[mascara], pred[mascara]),
                "n_suficiente": bool(mascara.sum() >= minJuegos),
            })

    return pd.DataFrame(filas)


def erroresPorGenero(y, predicciones, X, minJuegos=None):
    """Errores por género: un subgrupo por columna gen_ (un juego puede estar en varios).

    Entradas:
        y, predicciones: como en erroresPorSubgrupo.
        X: predictores de prueba (deben traer las columnas de columnasGenero()).
        minJuegos: por omisión config.MIN_JUEGOS_SUBGRUPO.

    Salida:
        DataFrame con el formato de erroresPorSubgrupo, solo con los
        géneros que tienen al menos minJuegos juegos (S2-07).
    """

    if minJuegos is None:
        minJuegos = config.MIN_JUEGOS_SUBGRUPO

    y = np.asarray(y, dtype=float)
    partes = []

    for columna in columnasGenero():
        if columna not in X.columns:
            continue
        mascara = X[columna].fillna(0).astype(bool).to_numpy()
        if mascara.sum() < minJuegos:
            continue
        etiquetas = np.where(mascara, columna.replace("gen_", ""), "")
        tabla = erroresPorSubgrupo(
            y[mascara],
            {n: np.asarray(p, dtype=float)[mascara] for n, p in predicciones.items()},
            etiquetas[mascara],
            "genero",
            minJuegos,
        )
        partes.append(tabla)

    if not partes:
        return pd.DataFrame(columns=["grupo", "subgrupo", "n", "modelo", "rmse",
                                     "mae", "sesgo", "n_suficiente"])

    return pd.concat(partes, ignore_index=True)


def tablaCalibracion(y, prediccion, nBins=None):
    """Calibración: predicho vs observado por cuantiles de la predicción.

    Entradas:
        y: objetivo de prueba.
        prediccion: predicciones del modelo.
        nBins: número de cuantiles; por omisión config.N_BINS_CALIBRACION
            (deciles).

    Salida:
        DataFrame: bin, n, pred_media, obs_media, pred_min, pred_max.
        Si hay predicciones repetidas, puede haber menos bins.
    """

    if nBins is None:
        nBins = config.N_BINS_CALIBRACION

    tabla = pd.DataFrame({
        "y": np.asarray(y, dtype=float),
        "pred": np.asarray(prediccion, dtype=float),
    })
    tabla["bin"] = pd.qcut(tabla["pred"], q=nBins, labels=False, duplicates="drop")

    return (
        tabla.groupby("bin")
        .agg(n=("y", "size"), pred_media=("pred", "mean"), obs_media=("y", "mean"),
             pred_min=("pred", "min"), pred_max=("pred", "max"))
        .reset_index()
    )
