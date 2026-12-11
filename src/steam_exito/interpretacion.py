"""Funciones puras de interpretación del modelo congelado (S2-08, #54)."""

from collections.abc import Mapping

import numpy as np
import pandas as pd
from scipy.stats import t

from steam_exito import config
from steam_exito.metricas import rmse


def _validarX(X):
    """Comprueba que los predictores tengan filas, columnas e índices únicos."""
    if not isinstance(X, pd.DataFrame) or X.empty:
        raise ValueError("X debe ser un DataFrame no vacío")
    if not X.index.is_unique or not X.columns.is_unique:
        raise ValueError("X debe tener índices y columnas únicos")


def importanciaPermutacion(
    modelo, X, y, grupos=None,
    nRepeticiones=config.N_REPETICIONES_PERMUTACION,
    semilla=config.SEMILLA,
    nivel=config.NIVEL_CONFIANZA,
):
    """Mide el incremento del RMSE al permutar predictores de un modelo ajustado.

    Entradas:
        modelo: regresor ajustado con método predict.
        X: DataFrame con los predictores en el orden del modelo.
        y: objetivo alineado con X (si es Serie) o vector posicional.
        grupos: diccionario nombre -> columnas explícitas; None evalúa
            individualmente todas las columnas.
        nRepeticiones, semilla, nivel: parámetros de las permutaciones y del IC.

    Salida:
        DataFrame con una fila por variable o grupo: variable, n_columnas,
        rmse_base, delta_rmse, desviacion, ee, ic_inf, ic_sup, n_repeticiones.

    Reglas:
        Se usa la misma permutación de filas para las columnas de cada grupo
        y las mismas remuestras de órdenes para comparar distintos grupos.
        No se reajusta el modelo ni se modifican X o y. El IC t de Student
        estima la media sobre permutaciones, condicional a los datos y modelo
        fijos; no es un IC poblacional ni una prueba de causalidad.
    """
    _validarX(X)
    if isinstance(y, pd.Series) and not X.index.equals(y.index):
        raise ValueError("X e y deben tener el mismo índice y orden")
    if not isinstance(nRepeticiones, (int, np.integer)) or nRepeticiones < 2:
        raise ValueError("Se requieren al menos dos repeticiones enteras")
    if not 0 < nivel < 1:
        raise ValueError("El nivel de confianza debe estar entre 0 y 1")

    if grupos is None:
        grupos = {columna: (columna,) for columna in X.columns}
    if not isinstance(grupos, Mapping) or not grupos:
        raise ValueError("grupos debe ser un diccionario no vacío")

    bloques = {}
    for nombre, columnas in grupos.items():
        columnas = (columnas,) if isinstance(columnas, str) else tuple(columnas)
        if not columnas or len(set(columnas)) != len(columnas):
            raise ValueError(f"Grupo vacío o con columnas repetidas: {nombre}")
        faltantes = set(columnas) - set(X.columns)
        if faltantes:
            raise ValueError(f"Columnas no disponibles en {nombre}: {sorted(faltantes)}")
        bloques[nombre] = columnas

    base = rmse(y, modelo.predict(X))
    rng = np.random.default_rng(semilla)
    ordenes = [rng.permutation(len(X)) for _ in range(nRepeticiones)]
    critico = t.ppf((1 + nivel) / 2, df=nRepeticiones - 1)
    filas = []

    for nombre, columnas in bloques.items():
        deltas = []
        permutada = X.copy()
        for orden in ordenes:
            # asignar por posición para evitar la realineación por app_id
            for columna in columnas:
                permutada[columna] = X[columna].iloc[orden].array
            deltas.append(rmse(y, modelo.predict(permutada)) - base)

        media = float(np.mean(deltas))
        desviacion = float(np.std(deltas, ddof=1))
        ee = desviacion / np.sqrt(nRepeticiones)
        filas.append({
            "variable": nombre,
            "n_columnas": len(columnas),
            "rmse_base": base,
            "delta_rmse": media,
            "desviacion": desviacion,
            "ee": float(ee),
            "ic_inf": float(media - critico * ee),
            "ic_sup": float(media + critico * ee),
            "n_repeticiones": nRepeticiones,
        })

    return (pd.DataFrame(filas)
            .sort_values("delta_rmse", ascending=False, kind="stable")
            .reset_index(drop=True))


def dependenciaParcial(modelo, X, columna, rejilla):
    """Promedia las predicciones al fijar una columna en cada valor de la rejilla.

    Entradas:
        modelo: regresor ajustado; X: DataFrame de referencia.
        columna: predictor que se modifica; rejilla: valores numéricos finitos.

    Salida:
        DataFrame con variable, valor, pred_media y n.

    Reglas:
        Se mantienen fijas las demás columnas. No se entrena ni se modifica
        X. La curva es descriptiva y puede incluir combinaciones de variables
        que no se observan conjuntamente en los datos.
    """
    _validarX(X)
    if columna not in X.columns:
        raise ValueError(f"Columna no disponible: {columna}")
    valores = np.asarray(list(rejilla), dtype=float)
    if valores.ndim != 1 or not len(valores) or not np.isfinite(valores).all():
        raise ValueError("La rejilla debe ser un vector no vacío de valores finitos")

    filas = []
    modificada = X.copy()
    for valor in valores:
        modificada[columna] = valor
        pred = np.asarray(modelo.predict(modificada), dtype=float)
        if pred.shape != (len(X),) or not np.isfinite(pred).all():
            raise ValueError("Predicciones inválidas en dependencia parcial")
        filas.append({
            "variable": columna,
            "valor": float(valor),
            "pred_media": float(pred.mean()),
            "n": len(X),
        })

    return pd.DataFrame(filas)


# textos y evidencia preliminar de la tabla 4.2 del planteamiento
_HIPOTESIS = {
    "H1": (
        "El historial del desarrollador es el factor con mayor asociación: quienes ya tuvieron juegos bien recibidos tienden a repetir.",
        "ΔRMSE agrupado y PDP del historial entre cuartiles",
        "Spearman con pct_pos: desarrollador 0.475, publisher 0.451; cobertura de historial calificado del desarrollador 32.5 %.",
        "Respaldada: IC inferior del desarrollador > 0, primer lugar sin empate entre bloques y PDP creciente entre Q25 y Q75. No respaldada: otro bloque lo supera con IC separados, PDP decreciente o IC superior del desarrollador <= 0. En otro caso, no concluyente.",
    ),
    "H2": (
        "La recepción varía por género, y las etiquetas de marketing (Indie, Early Access, Free to Play) tienen un efecto distinto al del género.",
        "ΔRMSE de géneros y subbloques; contrastes PDP binarios",
        "Diferencia contra cohorte: Massively Multiplayer -0.108, Early Access -0.068 y Casual +0.010; Spearman del número de géneros -0.12.",
        "Respaldada: IC inferiores de géneros de juego y marketing > 0, contraste Casual > Massively Multiplayer y Early Access < Casual. No respaldada: IC superior del bloque géneros <= 0. En otro caso, no concluyente.",
    ),
    "H3": (
        "El precio tiene una relación no lineal con la recepción: los juegos gratuitos y los de precio muy bajo o muy alto se reciben distinto que los de precio medio.",
        "ΔRMSE de precio y PDP en anclajes de precio_log",
        "Diferencia contra cohorte: 5–20 USD +0.012 a +0.016; gratis y menos de 5 USD alrededor de -0.01; 40 USD o más -0.027.",
        "Respaldada: IC inferior de precio > 0 y ambas predicciones medias superan todas las de los extremos. No respaldada: IC superior <= 0 o ambas predicciones medias son menores o iguales a todas las de los extremos. En otro caso, no concluyente.",
    ),
    "H4": (
        "Traducir a más idiomas se asocia con mejor recepción, con rendimientos decrecientes.",
        "ΔRMSE de idiomas y diferencias entre anclajes de su PDP",
        "Spearman con dif_cohorte +0.011; 11 o más idiomas +0.010 frente a -0.004 con uno.",
        "Respaldada: IC inferior de idiomas > 0 y primer incremento de PDP mayor que el segundo, ambos positivos. No respaldada: IC superior <= 0, disminución neta o ambos incrementos positivos con el segundo mayor. En otro caso, no concluyente.",
    ),
    "H5": (
        "Las funciones de la plataforma (logros, Steam Cloud, soporte de control) se asocian con mejor recepción como señal de cuidado en el producto.",
        "ΔRMSE de categorías y contrastes PDP binarios de funciones",
        "Remote Play on TV +0.056; tener logros +0.044; Steam Cloud y Full controller support por encima de su cohorte.",
        "Respaldada: IC inferior de categorías > 0 y al menos dos de los tres contrastes positivos. No respaldada: IC superior <= 0 o los tres contrastes no positivos. En otro caso, no concluyente.",
    ),
    "H6": (
        "La plataforma (Windows, Mac, Linux) aporta poco, porque casi todos los juegos salen en Windows.",
        "Ablación de ficha y coeficientes de Lasso; sin ΔRMSE directo en el regresor final",
        "Windows en 100 % de la muestra; Mac y Linux +0.052 y +0.053 respecto a su cohorte.",
        "No concluyente: las variables de plataforma no pertenecen al regresor congelado. La ablación de ficha no aísla plataformas y Lasso es otro modelo.",
    ),
}


def _importanciasPorNombre(tabla):
    """Convierte las filas de importancia en un diccionario sin duplicados."""
    columnas = ["variable", "delta_rmse", "ic_inf", "ic_sup"]
    if not isinstance(tabla, pd.DataFrame) or not set(columnas).issubset(tabla.columns):
        raise ValueError("La tabla de importancia no tiene el esquema requerido")
    if tabla["variable"].duplicated().any():
        raise ValueError("La tabla de importancia contiene nombres duplicados")
    salida = {}
    for nombre, media, inferior, superior in tabla[columnas].itertuples(index=False, name=None):
        valores = np.asarray([media, inferior, superior], dtype=float)
        if not np.isfinite(valores).all() or not inferior <= media <= superior:
            raise ValueError(f"Importancia o intervalo inválido: {nombre}")
        salida[nombre] = dict(zip(columnas[1:], map(float, valores)))
    return salida


def contrasteHipotesis(importanciaGrupos, importanciaSubgrupos, anclas,
                       evidenciaComplementaria=None):
    """Aplica las reglas fijadas en docs/08b-interpretacion.md para H1 a H6.

    Entradas:
        importanciaGrupos: salida de importanciaPermutacion por bloque final.
        importanciaSubgrupos: misma salida para generos_juego y marketing.
        anclas: diccionario de contrastes o predicciones de PDP en validación.
            H1: historial_q25, historial_q75 (predicciones).
            H2: casual, mmo, early_access (PDP de 1 menos PDP de 0).
            H3: precio_gratis, precio_bajo, precio_medio_1, precio_medio_2,
                precio_alto (predicciones en los anclajes acordados).
            H4: idiomas_bajo, idiomas_medio, idiomas_alto (predicciones).
            H5: logros, cloud, control (PDP de 1 menos PDP de 0).
            Un valor ausente o no finito indica falta de soporte.
        evidenciaComplementaria: texto opcional por ID de hipótesis con las
            cifras de ablación, CV agrupada o Lasso, sin cambiar las reglas.

    Salida:
        DataFrame de seis filas con id, hipotesis, metrica, regla, resultado,
        estado, evidencia_eda y evidencia_complementaria.

    Reglas:
        No entrena, no lee archivos ni calcula nuevas predicciones. Un IC
        positivo requiere ic_inf > 0; ic_sup <= 0 indica ausencia de señal
        positiva según el criterio operativo. Si falta evidencia necesaria,
        la hipótesis es no concluyente. H6 no se evalúa directamente porque
        ficha quedó fuera. Las comparaciones no son pruebas poblacionales.
    """
    import json

    if not isinstance(anclas, Mapping):
        raise ValueError("anclas debe ser un diccionario")
    evidenciaComplementaria = evidenciaComplementaria or {}
    grupos = _importanciasPorNombre(importanciaGrupos)
    subgrupos = _importanciasPorNombre(importanciaSubgrupos)
    if "ficha" in grupos:
        raise ValueError("Las reglas de H6 requieren el regresor final sin ficha")

    def obtenerAnclas(nombres):
        valores = {}
        for nombre in nombres:
            valor = anclas.get(nombre)
            valores[nombre] = float(valor) if valor is not None and np.isfinite(valor) else None
        return valores

    def positiva(fila):
        return fila["ic_inf"] > 0

    def noPositiva(fila):
        return fila["ic_sup"] <= 0

    filas = []

    def agregar(identificador, estado, detalle):
        hipotesis, metrica, evidencia, regla = _HIPOTESIS[identificador]
        filas.append({
            "id": identificador, "hipotesis": hipotesis, "metrica": metrica,
            "regla": regla, "resultado": json.dumps(detalle, ensure_ascii=False, allow_nan=False),
            "estado": estado, "evidencia_eda": evidencia,
            "evidencia_complementaria": evidenciaComplementaria.get(identificador, ""),
        })

    # el contraste de rango de H1 requiere todos los bloques congelados
    a = obtenerAnclas(("historial_q25", "historial_q75"))
    faltan = set(config.GRUPOS_FINALES) - set(grupos)
    dev = grupos.get("desarrollador")
    estado = "no concluyente"
    detalle = {"importancias": grupos, "anclas": a, "grupos_faltantes": sorted(faltan)}
    if dev is not None and not faltan and None not in a.values():
        otros = [fila for nombre, fila in grupos.items() if nombre != "desarrollador"]
        primero = all(dev["delta_rmse"] > fila["delta_rmse"] for fila in otros)
        superado = any(fila["ic_inf"] > dev["ic_sup"] for fila in otros)
        cambio = a["historial_q75"] - a["historial_q25"]
        detalle.update(primero_sin_empate=primero, superado_con_ic_separados=superado,
                       cambio_pdp=cambio)
        if superado or cambio < 0 or noPositiva(dev):
            estado = "no respaldada"
        elif positiva(dev) and primero and cambio > 0:
            estado = "respaldada"
    agregar("H1", estado, detalle)

    a = obtenerAnclas(("casual", "mmo", "early_access"))
    gen = grupos.get("generos")
    juego = subgrupos.get("generos_juego")
    marketing = subgrupos.get("marketing")
    estado = "no concluyente"
    if all(fila is not None for fila in (gen, juego, marketing)) and None not in a.values():
        if noPositiva(gen):
            estado = "no respaldada"
        elif positiva(juego) and positiva(marketing) and a["casual"] > a["mmo"] and a["early_access"] < a["casual"]:
            estado = "respaldada"
    agregar("H2", estado, {"generos": gen, "generos_juego": juego,
                            "marketing": marketing, "contrastes": a})

    a = obtenerAnclas(("precio_gratis", "precio_bajo", "precio_medio_1",
                        "precio_medio_2", "precio_alto"))
    precio = grupos.get("precio")
    estado = "no concluyente"
    if precio is not None and None not in a.values():
        medios = (a["precio_medio_1"], a["precio_medio_2"])
        extremos = (a["precio_gratis"], a["precio_bajo"], a["precio_alto"])
        if noPositiva(precio) or max(medios) <= min(extremos):
            estado = "no respaldada"
        elif positiva(precio) and min(medios) > max(extremos):
            estado = "respaldada"
    agregar("H3", estado, {"precio": precio, "anclas": a})

    a = obtenerAnclas(("idiomas_bajo", "idiomas_medio", "idiomas_alto"))
    idiomas = grupos.get("idiomas")
    estado = "no concluyente"
    detalle = {"idiomas": idiomas, "anclas": a}
    if idiomas is not None and None not in a.values():
        primero = a["idiomas_medio"] - a["idiomas_bajo"]
        segundo = a["idiomas_alto"] - a["idiomas_medio"]
        detalle.update(incremento_primero=primero, incremento_segundo=segundo)
        if noPositiva(idiomas) or primero + segundo < 0 or 0 < primero < segundo:
            estado = "no respaldada"
        elif positiva(idiomas) and primero > segundo > 0:
            estado = "respaldada"
    agregar("H4", estado, detalle)

    a = obtenerAnclas(("logros", "cloud", "control"))
    categorias = grupos.get("categorias")
    estado = "no concluyente"
    detalle = {"categorias": categorias, "contrastes": a}
    if categorias is not None and None not in a.values():
        nPositivos = sum(valor > 0 for valor in a.values())
        detalle["n_positivos"] = nPositivos
        if noPositiva(categorias) or nPositivos == 0:
            estado = "no respaldada"
        elif positiva(categorias) and nPositivos >= 2:
            estado = "respaldada"
    agregar("H5", estado, detalle)

    agregar("H6", "no concluyente", {
        "delta_rmse_plataformas": None,
        "motivo": "variables excluidas del regresor congelado; no equivale a importancia cero",
    })
    return pd.DataFrame(filas)
