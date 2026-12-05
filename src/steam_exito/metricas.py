"""Métricas de evaluación de regresión y clasificación.

Responsable: Luis.
Issue: S2-01.
"""

import numpy as np
import pandas as pd

from sklearn.metrics import (
    roc_auc_score,
    precision_score,
    recall_score,
    precision_recall_curve
)


def _validarVectores(y, predicciones):
    """Valida dimensiones, longitudes y valores de los vectores."""

    # convertir las entradas en arreglos numéricos
    y = np.asarray(y, dtype=float)
    predicciones = np.asarray(predicciones, dtype=float)

    # verificar que los vectores sean compatibles
    if y.ndim != 1 or predicciones.ndim != 1:
        raise ValueError("Las entradas deben ser unidimensionales")

    if len(y) != len(predicciones):
        raise ValueError("Las entradas deben tener la misma longitud")

    if len(y) == 0:
        raise ValueError("Las entradas no pueden estar vacías")

    if not np.isfinite(y).all() or not np.isfinite(predicciones).all():
        raise ValueError("Las entradas contienen valores no finitos")

    return y, predicciones


def rmse(y, yhat):
    """Calcula la raíz del error cuadrático medio."""

    y, yhat = _validarVectores(y, yhat)

    # penalizar los errores de mayor magnitud
    return float(np.sqrt(np.mean((y - yhat) ** 2)))


def mae(y, yhat):
    """Calcula el error absoluto medio."""

    y, yhat = _validarVectores(y, yhat)

    # calcular la magnitud promedio del error
    return float(np.mean(np.abs(y - yhat)))


def sesgo(y, yhat):
    """Calcula el residuo promedio y - yhat."""

    y, yhat = _validarVectores(y, yhat)

    # positivo indica subestimación y negativo sobreestimación
    return float(np.mean(y - yhat))


def metricasRegresion(y, yhat):
    """Devuelve las métricas de regresión en un diccionario."""

    # reunir las métricas acordadas para regresión
    return {
        "rmse": rmse(y, yhat),
        "mae": mae(y, yhat),
        "sesgo": sesgo(y, yhat)
    }


def _validarClasificacion(y, p):
    """Valida objetivos binarios y probabilidades predichas."""

    y, p = _validarVectores(y, p)

    # verificar que el objetivo sea binario
    if not np.isin(y, [0, 1]).all():
        raise ValueError("El objetivo debe ser binario")

    # verificar el rango de las probabilidades
    if ((p < 0) | (p > 1)).any():
        raise ValueError("Las probabilidades deben estar entre 0 y 1")

    return y.astype(int), p


def metricasClasificacion(y, p, umbral):
    """Devuelve las métricas de clasificación con un umbral dado.

    El umbral debe determinarse previamente en validación.
    """

    y, p = _validarClasificacion(y, p)

    if not 0 <= umbral <= 1:
        raise ValueError("El umbral debe estar entre 0 y 1")

    # convertir probabilidades en clases predichas
    yhat = (p >= umbral).astype(int)

    # calcular el auc cuando existen ambas clases
    auc = (
        float(roc_auc_score(y, p))
        if np.unique(y).size == 2
        else np.nan
    )

    # reunir las métricas acordadas para clasificación
    return {
        "auc": auc,
        "precision": float(
            precision_score(y, yhat, zero_division=0)
        ),
        "recall": float(
            recall_score(y, yhat, zero_division=0)
        ),
        "umbral": float(umbral),
        "prevalencia": float(np.mean(y))
    }


def umbralF1(y, p):
    """Devuelve el umbral que maximiza F1 en validación."""

    y, p = _validarClasificacion(y, p)

    if np.unique(y).size != 2:
        raise ValueError("Se requieren ambas clases")

    # obtener precisión y recall para cada umbral
    precision, recall, umbrales = precision_recall_curve(y, p)

    # excluir el último punto sin umbral asociado
    precision = precision[:-1]
    recall = recall[:-1]

    denominador = precision + recall

    # calcular f1 evitando divisiones entre cero
    valoresF1 = np.divide(
        2 * precision * recall,
        denominador,
        out=np.zeros_like(denominador),
        where=denominador != 0
    )

    # seleccionar el umbral más alto en caso de empate
    mejores = np.flatnonzero(valoresF1 == valoresF1.max())

    return float(umbrales[mejores[-1]])


def tablaResultados(filas):
    """Convierte una colección de resultados en un DataFrame.

    Cada fila identifica el modelo, el conjunto y sus métricas.
    """

    # organizar los resultados en formato tabular
    return pd.DataFrame(filas)