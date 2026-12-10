"""Pruebas sintéticas para S2-05 y S2-06, sin archivos reales."""
import numpy as np
import pandas as pd
import pytest
from sklearn.dummy import DummyRegressor
from steam_exito import config, datos_modelo
from steam_exito.ablacion import (ablacion, escenariosPre, escenariosHistorial, decisionGrupos,
    particionAgrupada, evaluarAgrupada, evaluarColdStart, prediccionesAblacion, sustituirHistorial)
from tests.datos_sinteticos import tablaSintetica


@pytest.fixture
def datos(monkeypatch):
    tabla, particion = tablaSintetica()
    monkeypatch.setattr(datos_modelo, 'cargarTablaModelo', lambda: tabla)
    monkeypatch.setattr(datos_modelo, 'cargarParticion', lambda: particion if isinstance(particion, pd.Series) else particion['conjunto'])
    return datos_modelo.prepararDatos(incluirPrueba=False)


def test_pre_y_decision(datos):
    escenarios = escenariosPre(datos.X.columns)
    assert len(escenarios) == 3 + 2 * len(config.GRUPOS_VARIABLES)
    assert 'ficha_mac' not in escenarios['sin_pre_asterisco']
    assert 'ficha_logros_log' in escenarios['sin_pre_asterisco']
    grupos = pd.Series(np.arange(len(datos.X)) // 3, index=datos.X.index)
    tabla = ablacion(datos, DummyRegressor, escenarios, grupos=grupos)
    assert tabla.conjunto.eq('valid').all()
    assert tabla.delta_rmse.eq(0).all()
    assert decisionGrupos(tabla).decision.eq('se va').all()
    with pytest.raises(ValueError, match='no quedan predictores'):
        ablacion(datos, DummyRegressor, {'completo': [], 'vacio': list(datos.X)})


def test_particion_y_cv(datos):
    grupos = pd.Series(np.arange(len(datos.X)) // 3, index=datos.X.index)
    folds = particionAgrupada(grupos)
    assert folds.index.equals(grupos.index)
    assert folds.notna().all() and folds.nunique() == 5
    assert folds.groupby(grupos).nunique().eq(1).all()
    pd.testing.assert_series_equal(folds, particionAgrupada(grupos))
    tabla = evaluarAgrupada(datos, DummyRegressor, grupos)
    assert len(tabla[tabla.fold.eq('global')]) == 4
    assert tabla.loc[tabla.fold.eq('global'), 'n'].eq(len(datos.X)).all()


def test_historial(datos):
    escenarios = escenariosHistorial(datos.X.columns)
    assert 'dev_sin_historial' in escenarios['sin_dev']
    assert 'pub_sin_historial' in escenarios['sin_pub']
    pred = prediccionesAblacion(datos, DummyRegressor, escenarios)
    cold = evaluarColdStart(datos, pred)
    assert cold.groupby('escenario').n.sum().eq(len(pred)).all()
    bloque = datos.X.filter(regex='^dev_').copy()
    nuevo = sustituirHistorial(datos, bloque)
    pd.testing.assert_frame_equal(nuevo.X, datos.X)


def test_no_prueba(datos):
    from dataclasses import replace
    conjunto = datos.conjunto.copy()
    conjunto.iloc[0] = 'test'
    with pytest.raises(ValueError, match='prueba'):
        ablacion(replace(datos, conjunto=conjunto), DummyRegressor, {'completo': []})
