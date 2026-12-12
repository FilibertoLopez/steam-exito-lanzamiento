"""Ablaciones de regresión y validación agrupada (S2-05/S2-06, Diana)."""
from dataclasses import replace

import numpy as np
import pandas as pd
from sklearn.model_selection import KFold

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


def escenariosHistorial(columnas):
    """Excluye bloques completos, incluidos indicadores de ausencia de historial."""
    return {'completo': [], 'sin_dev': [c for c in columnas if c.startswith('dev_')],
            'sin_pub': [c for c in columnas if c.startswith('pub_')],
            'sin_dev_ni_pub': [c for c in columnas if c.startswith(('dev_', 'pub_'))]}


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


def particionAgrupada(grupos, nFolds=5, semilla=config.SEMILLA):
    """Asigna cada desarrollador completo a un fold, equilibrando cantidad de juegos."""
    if isinstance(grupos, pd.DataFrame):
        grupos = grupos.set_index('app_id')['grupo_dev'] if 'app_id' in grupos else grupos['grupo_dev']
    if not grupos.index.is_unique or grupos.isna().any():
        raise ValueError('Grupos incompletos o app_id duplicados')
    conteos = grupos.value_counts()
    if not 2 <= nFolds <= len(conteos):
        raise ValueError('Cantidad de folds incompatible con los grupos')
    rng = np.random.default_rng(semilla)
    conteos = conteos.iloc[rng.permutation(len(conteos))].sort_values(ascending=False, kind='stable')
    cargas = np.zeros(nFolds, dtype=int)
    asignacion = {}
    for grupo, cantidad in conteos.items():
        fold = int(np.argmin(cargas))
        asignacion[grupo] = fold
        cargas[fold] += cantidad
    return grupos.map(asignacion).rename('fold')


def evaluarAgrupada(datos, fabricaModelo, grupos, nFolds=5, semilla=config.SEMILLA):
    """Compara CV aleatoria y agrupada en train+valid, con/sin historial.

    Devuelve métricas OOF globales y RMSE por fold; la CV mezcla épocas.
    """
    verificarDatos(datos)
    grupos = grupos.reindex(datos.X.index)
    folds = particionAgrupada(grupos, nFolds, semilla)
    aleatoria = list(KFold(n_splits=nFolds, shuffle=True, random_state=semilla).split(datos.X))
    agrupada = [(np.flatnonzero(folds.ne(f)), np.flatnonzero(folds.eq(f))) for f in range(nFolds)]
    if folds.groupby(grupos).nunique().ne(1).any() or folds.isna().any():
        raise ValueError('La partición agrupada no respeta los grupos')
    filas = []
    for tipo, particiones in [('aleatoria', aleatoria), ('agrupada', agrupada)]:
        for escenario in ('completo', 'sin_dev_ni_pub'):
            excluir = escenariosHistorial(datos.X.columns)[escenario]
            X = datos.X.drop(columns=excluir)
            oof = np.empty(len(X))
            for fold, (it, iv) in enumerate(particiones):
                modelo = fabricaModelo()
                modelo.fit(X.iloc[it], datos.y.iloc[it])
                oof[iv] = modelo.predict(X.iloc[iv])
                filas.append(dict(cv=tipo, escenario=escenario, fold=str(fold), n=len(iv),
                                  **metricasRegresion(datos.y.iloc[iv], oof[iv])))
            filas.append(dict(cv=tipo, escenario=escenario, fold='global', n=len(X),
                              **metricasRegresion(datos.y, oof)))
    return pd.DataFrame(filas)


def evaluarColdStart(datos, predicciones):
    """Desglosa validación por presencia de historial calificado de desarrollador."""
    valid = datos.subconjunto('valid')
    filas = []
    for nombre, mascara in [('sin_historial', valid.X.dev_sin_historial.astype(bool)),
                            ('con_historial', ~valid.X.dev_sin_historial.astype(bool))]:
        if mascara.any():
            for escenario in predicciones:
                filas.append(dict(historial=nombre, escenario=escenario, n=int(mascara.sum()),
                                  **metricasRegresion(valid.y[mascara], predicciones.loc[mascara, escenario])))
    return pd.DataFrame(filas)


def sustituirHistorial(datos, bloque):
    """Reemplaza únicamente las columnas dev_ con un bloque recalculado y alineado."""
    verificarDatos(datos)
    columnas = [c for c in datos.X if c.startswith('dev_')]
    if not datos.X.index.isin(bloque.index).all() or not set(columnas).issubset(bloque.columns):
        raise ValueError('El historial reconstruido no cubre la muestra o sus columnas')
    X = datos.X.copy()
    for c in columnas:
        X[c] = bloque[c].reindex(X.index)
    return replace(datos, X=X)
