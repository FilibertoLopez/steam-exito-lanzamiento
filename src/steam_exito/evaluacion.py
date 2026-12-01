"""Particiones, métricas y comparación de modelos (ver docs/07). Responsable: Alejandra."""
import math

import pandas as pd

from steam_exito import config


def _validarFracciones(fraccionTrain: float, fraccionValid: float) -> None:
    if not math.isfinite(fraccionTrain) or not math.isfinite(fraccionValid):
        raise ValueError("Las fracciones de train y valid deben ser números finitos")
    if fraccionTrain < 0 or fraccionValid < 0:
        raise ValueError("Las fracciones de train y valid no pueden ser negativas")
    if fraccionTrain + fraccionValid >= 1:
        raise ValueError("La suma de las fracciones de train y valid debe ser menor que 1")


def _obtenerFechas(df: pd.DataFrame) -> pd.Series:
    if "release_date" not in df.columns:
        raise ValueError("El DataFrame debe contener la columna release_date")
    fechas = pd.to_datetime(df["release_date"], errors="coerce")
    if fechas.isna().any():
        raise ValueError("release_date contiene fechas nulas o inválidas (NaT)")
    return fechas


def fechasDeCorte(df: pd.DataFrame, fraccionTrain: float = config.FRACCION_TRAIN,
                  fraccionValid: float = config.FRACCION_VALID) -> tuple:
    """Calcula los cortes temporales por cuantiles de ``release_date`` sin escribir archivos.

    Devuelve el cuantil ``fraccionTrain`` y el cuantil ``fraccionTrain + fraccionValid``.
    Un DataFrame vacío produce ``(NaT, NaT)``. Las fracciones deben ser finitas, no negativas
    y sumar menos de 1; las fechas nulas o inválidas producen ``ValueError``.
    """
    _validarFracciones(fraccionTrain, fraccionValid)
    fechas = _obtenerFechas(df)
    if fechas.empty:
        return pd.NaT, pd.NaT
    return (
        fechas.quantile(fraccionTrain),
        fechas.quantile(fraccionTrain + fraccionValid),
    )


def particionTemporal(df: pd.DataFrame, fraccionTrain: float = config.FRACCION_TRAIN,
                      fraccionValid: float = config.FRACCION_VALID) -> pd.Series:
    """Asigna ``train`` / ``valid`` / ``test`` en orden temporal (decisión 0003).

    Los cortes son los cuantiles de ``release_date`` en ``fraccionTrain`` y
    ``fraccionTrain + fraccionValid``. Como en el EDA, las fechas iguales al primer corte quedan
    en train y las fechas iguales al segundo quedan en valid; los días nunca se parten.
    Devuelve una Serie llamada ``conjunto``, indexada y ordenada por ``app_id``. Requiere
    ``app_id`` único como columna y fechas válidas; un ``NaT`` produce ``ValueError``.
    Las fechas se consultan con ``fechasDeCorte``; esta función no escribe archivos. No usa
    aleatoriedad ni columnas distintas de ``release_date`` para asignar los conjuntos.
    """
    _validarFracciones(fraccionTrain, fraccionValid)
    if "app_id" not in df.columns:
        raise ValueError("El DataFrame debe contener app_id como columna")
    if df["app_id"].duplicated().any():
        raise ValueError("app_id debe ser único para particionar los juegos")

    corteTrain, corteValid = fechasDeCorte(df, fraccionTrain, fraccionValid)
    fechas = _obtenerFechas(df)
    indice = pd.Index(df["app_id"].to_numpy(), name="app_id")
    conjuntos = pd.Series("test", index=indice, name="conjunto", dtype="object")

    if not fechas.empty:
        esTrain = fechas.le(corteTrain).to_numpy()
        esValid = (fechas.gt(corteTrain) & fechas.le(corteValid)).to_numpy()
        conjuntos.loc[esTrain] = "train"
        conjuntos.loc[esValid] = "valid"

    return conjuntos.sort_index()
