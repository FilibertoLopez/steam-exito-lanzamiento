"""Pruebas unitarias de las métricas de S2-01."""

import numpy as np
import pytest

from steam_exito.metricas import (
    rmse,
    mae,
    sesgo,
    metricasRegresion,
    metricasClasificacion,
    umbralF1,
    tablaResultados
)


def testRmse():

    # verificar el cálculo del error cuadrático medio con raíz
    assert rmse([1, 2], [0, 0]) == pytest.approx(np.sqrt(2.5))


def testMae():

    # verificar el cálculo del error absoluto medio
    assert mae([1, 2], [0, 0]) == pytest.approx(1.5)


def testSesgoPositivo():

    # verificar que la subestimación produce un sesgo positivo
    assert sesgo([0.8, 0.9], [0.7, 0.8]) == pytest.approx(0.1)


def testSesgoNegativo():

    # verificar que la sobreestimación produce un sesgo negativo
    assert sesgo([0.7, 0.8], [0.8, 0.9]) == pytest.approx(-0.1)


def testSesgoCero():

    # verificar que los errores opuestos se compensan
    assert sesgo([0.7, 0.9], [0.8, 0.8]) == pytest.approx(0)


def testMetricasRegresion():

    # comprobar las métricas de regresión en conjunto
    resultado = metricasRegresion([0.8, 0.9], [0.7, 0.8])

    assert resultado["rmse"] == pytest.approx(0.1)
    assert resultado["mae"] == pytest.approx(0.1)
    assert resultado["sesgo"] == pytest.approx(0.1)


def testMetricasClasificacion():

    # utilizar predicciones con separación perfecta
    y = [0, 0, 1, 1]
    p = [0.1, 0.2, 0.8, 0.9]

    resultado = metricasClasificacion(y, p, umbral=0.5)

    assert resultado["auc"] == pytest.approx(1)
    assert resultado["precision"] == pytest.approx(1)
    assert resultado["recall"] == pytest.approx(1)
    assert resultado["prevalencia"] == pytest.approx(0.5)


def testAucPrevalenciaConstante():

    # comprobar el auc de un modelo con probabilidades constantes
    y = [0, 0, 1, 1]
    p = [0.5, 0.5, 0.5, 0.5]

    resultado = metricasClasificacion(y, p, umbral=0.5)

    assert resultado["auc"] == pytest.approx(0.5)


def testUmbralF1():

    # verificar la selección del umbral óptimo
    y = [0, 0, 1, 1]
    p = [0.1, 0.2, 0.8, 0.9]

    assert umbralF1(y, p) == pytest.approx(0.8)


def testLongitudesInvalidas():

    # comprobar que se rechacen vectores incompatibles
    with pytest.raises(ValueError):
        rmse([1, 2], [1])


def testValoresNulos():

    # comprobar que se rechacen valores faltantes
    with pytest.raises(ValueError):
        mae([0.8, np.nan], [0.7, 0.8])


def testProbabilidadesInvalidas():

    # comprobar que se rechacen probabilidades fuera de rango
    with pytest.raises(ValueError):
        metricasClasificacion([0, 1], [0.2, 1.5], 0.5)


def testTablaResultados():

    # verificar la estructura de la tabla de resultados
    tabla = tablaResultados([
        {
            "modelo": "B1",
            "conjunto": "valid",
            "rmse": 0.15,
            "mae": 0.10,
            "sesgo": 0.05
        }
    ])

    assert tabla.shape == (1, 5)

    assert list(tabla.columns) == [
        "modelo", "conjunto", "rmse", "mae", "sesgo"
    ]