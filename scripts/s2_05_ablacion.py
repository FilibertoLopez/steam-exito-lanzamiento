"""Reproduce S2-05 con el candidato registrado, sin abrir prueba."""
import json
import matplotlib.pyplot as plt
import pandas as pd
from steam_exito import config
from steam_exito.ajuste import construirCandidato
from steam_exito.datos_modelo import prepararDatos
from steam_exito.ablacion import (escenariosPre, prediccionesAblacion, resumirAblacion, decisionGrupos)

METRICAS = config.DATA_DIR.parent / 'reports' / 'metrics'
FIGURAS = METRICAS.parent / 'figures'


def fabricaModelo():
    """Construye una instancia nueva del candidato sin ajustar hiperparámetros."""
    candidato = config.PARAMS_CANDIDATO
    return construirCandidato(candidato['modelo'], **candidato['params'])


def verificarCandidato():
    """Contrasta config con el registro congelado de S2-04 antes de etiquetar resultados."""
    registro = pd.read_csv(METRICAS / '07_candidato.csv')
    candidato = config.PARAMS_CANDIDATO
    if len(registro) != 1:
        raise ValueError('Se espera un único candidato congelado en 07_candidato.csv')
    fila = registro.iloc[0]
    if (str(fila['congelado']).lower() != 'true' or fila['modelo'] != candidato['modelo']
            or json.loads(fila['params_finales']) != candidato['params']):
        raise ValueError('config.PARAMS_CANDIDATO no coincide con el candidato congelado')


def cargarGrupos(datos):
    """Lee los grupos oficiales; si faltan, los reconstruye con el pipeline del dueño."""
    from steam_exito.carga import cargarSlim, verificarVersion
    from steam_exito.pipeline import gruposDesarrollador, PASOS_LIMPIEZA
    ruta = config.DATA_DIR / 'processed' / f'{config.NOMBRE_GRUPOS_DEV}.parquet'
    if ruta.exists():
        tabla = pd.read_parquet(ruta)
    else:
        print('No está el parquet de grupos; se reconstruye con la función oficial del pipeline.')
        crudos = cargarSlim()
        verificarVersion(crudos)
        for paso in PASOS_LIMPIEZA:
            crudos = paso.funcion(crudos)
        tabla = gruposDesarrollador(crudos, datos.X.index)
    grupos = tabla.set_index('app_id')['grupo_dev'].reindex(datos.X.index)
    if grupos.isna().any():
        raise ValueError('Faltan grupos para la muestra')
    return grupos


def guardarFigura(tabla, ruta):
    """Grafica diferencias y un error estándar respecto al completo."""
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(tabla.escenario, tabla.delta_rmse, xerr=tabla.ee_delta, capsize=3)
    ax.axvline(0, color='black', linewidth=1)
    ax.set_xlabel('ΔRMSE respecto al completo (± 1 EE)')
    fig.tight_layout()
    fig.savefig(ruta, dpi=150)
    plt.close(fig)


def main():
    """Genera las tablas y figura de S2-05."""
    verificarCandidato()
    datos = prepararDatos(incluirPrueba=False)
    grupos = cargarGrupos(datos)
    valid = datos.subconjunto('valid')
    pred = prediccionesAblacion(datos, fabricaModelo, escenariosPre(datos.X.columns))
    tabla = resumirAblacion(valid.y, pred, grupos=grupos)
    tabla['modelo'] = 'candidato-v1'
    tabla.to_csv(METRICAS / '05_ablacion_grupos.csv', index=False)
    filas = []
    for anio in sorted(valid.anio.unique()):
        mascara = valid.anio.eq(anio)
        t = resumirAblacion(valid.y[mascara], pred.loc[mascara, ['completo','sin_pre_asterisco']], grupos=grupos)
        filas.append(t.assign(anio=anio, modelo='candidato-v1'))
    pd.concat(filas).to_csv(METRICAS / '05_ablacion_pre_asterisco_por_anio.csv', index=False)
    decisionGrupos(tabla).to_csv(METRICAS / '05_decision_grupos.csv', index=False)
    guardarFigura(tabla[tabla.escenario.isin([f'sin_{g}' for g in config.GRUPOS_VARIABLES])], FIGURAS / '05_ablacion_grupos.png')
    print(decisionGrupos(tabla).to_string(index=False))


if __name__ == '__main__':
    main()
