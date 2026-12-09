"""Ablaciones de regresión y validación agrupada (S2-05/S2-06, Diana)."""

import numpy as np
import pandas as pd

from steam_exito import config
from steam_exito.ajuste import errorEstandarDiferencia
from steam_exito.metricas import metricasRegresion


def verificarDatos(datos):
    """Rechaza conjuntos distintos de train y valid y verifica alineación."""
    if not datos.conjunto.isin(('train', 'valid')).all():
        raise ValueError('La ablación no admite filas de prueba')
    if not datos.X.index.is_unique or not datos.X.index.equals(datos.y.index):
        raise ValueError('Predictores y objetivo desalineados')


def escenariosPre(columnas):
    """Devuelve exclusiones para Pre* (D-027) y los ocho grupos de config."""
    columnas = list(columnas)
    pre = [c for c in columnas if c.startswith(config.PRE_ASTERISCO_PREFIJOS)
           or c in config.PRE_ASTERISCO_COLUMNAS]
    escenarios = {'completo': [], 'sin_pre_asterisco': pre,
                  'solo_pre_asterisco': [c for c in columnas if c not in pre]}
    for grupo, prefijos in config.GRUPOS_VARIABLES.items():
        escenarios[f'sin_{grupo}'] = [c for c in columnas if c.startswith(prefijos)]
        escenarios[f'solo_{grupo}'] = [c for c in columnas if not c.startswith(prefijos)]
    return escenarios


def prediccionesAblacion(datos, fabricaModelo, escenarios):
    """Ajusta un modelo nuevo por escenario en train; devuelve predicciones de validación."""
    verificarDatos(datos)
    train, valid = datos.subconjunto('train'), datos.subconjunto('valid')
    predicciones = {}
    for nombre, excluir in escenarios.items():
        columnas = [c for c in train.X if c not in excluir]
        if not columnas:
            raise ValueError(f'Escenario {nombre}: no quedan predictores en común con el modelo')
        modelo = fabricaModelo()
        modelo.fit(train.X[columnas], train.y)
        predicciones[nombre] = modelo.predict(valid.X[columnas])
    return pd.DataFrame(predicciones, index=valid.X.index)


def resumirAblacion(y, predicciones, nBootstrap=config.N_BOOTSTRAP_ABLACION, grupos=None):
    """Calcula métricas y delta pareado frente al completo, por desarrollador si disponible."""
    if nBootstrap < 2:
        raise ValueError('Se requieren al menos dos remuestras')
    if not y.index.equals(predicciones.index):
        raise ValueError('Predicciones desalineadas')
    if grupos is not None:
        grupos = grupos.reindex(y.index)
        if grupos.isna().any():
            raise ValueError('Faltan grupos de desarrollador')
    filas = []
    for nombre in predicciones:
        delta, ee = errorEstandarDiferencia(y, predicciones[nombre], predicciones['completo'],
                                             nBootstrap=nBootstrap, grupos=grupos)
        filas.append({'escenario': nombre, 'conjunto': 'valid',
                      **metricasRegresion(y, predicciones[nombre]), 'delta_rmse': delta,
                      'ee_delta': ee, 'n': len(y),
                      'bootstrap': 'desarrollador' if grupos is not None else 'juego'})
    return pd.DataFrame(filas)


def ablacion(datos, fabricaModelo, escenarios, nBootstrap=config.N_BOOTSTRAP_ABLACION, *, grupos=None):
    """Entrena en train y resume la ablación exclusivamente en validación (D-026).

    grupos: Serie opcional indexada por app_id; None activa contingencia por juego.
    """
    predicciones = prediccionesAblacion(datos, fabricaModelo, escenarios)
    return resumirAblacion(datos.subconjunto('valid').y, predicciones, nBootstrap, grupos)


def decisionGrupos(tabla):
    """Devuelve el contrato exacto del PR #86, aplicando D-026 sin redondear."""
    filas = []
    for grupo in config.GRUPOS_VARIABLES:
        fila = tabla.loc[tabla.escenario.eq(f'sin_{grupo}')]
        if len(fila) != 1:
            raise ValueError(f'Falta o se repite el escenario de {grupo}')
        delta, ee = fila.iloc[0][['delta_rmse', 'ee_delta']]
        decision = ('se va' if delta <= ee else 'se queda') if np.isfinite([delta, ee]).all() else 'no concluyente'
        filas.append(dict(grupo=grupo, delta_rmse=delta, ee_delta=ee, decision=decision))
    return pd.DataFrame(filas)

