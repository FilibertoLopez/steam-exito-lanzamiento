"""Pruebas sintéticas para S2-05 y S2-06, sin archivos reales."""
import numpy as np
import pandas as pd
import pytest
from sklearn.dummy import DummyRegressor
from steam_exito import config, datos_modelo
from steam_exito.ablacion import ablacion, escenariosPre, decisionGrupos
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


def test_no_prueba(datos):
    from dataclasses import replace
    conjunto = datos.conjunto.copy()
    conjunto.iloc[0] = 'test'
    with pytest.raises(ValueError, match='prueba'):
        ablacion(replace(datos, conjunto=conjunto), DummyRegressor, {'completo': []})
