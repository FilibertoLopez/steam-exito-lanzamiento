"""Reproduce S2-06 con el candidato fijo y sin abrir prueba."""
import pandas as pd
from steam_exito import config
from steam_exito.datos_modelo import prepararDatos
from steam_exito.ablacion import (escenariosHistorial, prediccionesAblacion, resumirAblacion,
    evaluarAgrupada, evaluarColdStart, sustituirHistorial, decisionGrupos)
from steam_exito.carga import cargarSlim, verificarVersion
from steam_exito.pipeline import PASOS_LIMPIEZA
from steam_exito.variables_desarrollador import variablesDesarrollador
if __package__:
    from .s2_05_ablacion import METRICAS, FIGURAS, fabricaModelo, cargarGrupos, guardarFigura, verificarCandidato
else:
    from s2_05_ablacion import METRICAS, FIGURAS, fabricaModelo, cargarGrupos, guardarFigura, verificarCandidato


def main():
    """Genera ablación, CV, cold start, sensibilidad y decisiones actualizadas."""
    verificarCandidato()
    datos = prepararDatos(incluirPrueba=False)
    grupos = cargarGrupos(datos)
    valid = datos.subconjunto('valid')
    pred = prediccionesAblacion(datos, fabricaModelo, escenariosHistorial(datos.X.columns))
    historial = resumirAblacion(valid.y, pred, grupos=grupos).assign(modelo='candidato-v1')
    historial.to_csv(METRICAS / '05_ablacion_historial.csv', index=False)
    guardarFigura(historial, FIGURAS / '05_ablacion_historial.png')
    evaluarAgrupada(datos, fabricaModelo, grupos, nFolds=config.CV_TEMPORAL_SPLITS).assign(modelo='candidato-v1').to_csv(METRICAS / '05_agrupada_vs_aleatoria.csv', index=False)
    evaluarColdStart(datos, pred).assign(modelo='candidato-v1').to_csv(METRICAS / '05_cold_start.csv', index=False)
    crudos = cargarSlim()
    verificarVersion(crudos)
    for paso in PASOS_LIMPIEZA:
        crudos = paso.funcion(crudos)
    # D-011 y S2-06: únicamente se reconstruye el bloque dev_, pub_ permanece fijo.
    predMadurez = pd.DataFrame(index=valid.X.index)
    for meses in (config.MESES_ANTIGUEDAD_HISTORIAL, 2 * config.MESES_ANTIGUEDAD_HISTORIAL):
        bloque = variablesDesarrollador(crudos, mesesMinimos=meses)
        variante = sustituirHistorial(datos, bloque)
        nombre = 'completo' if meses == config.MESES_ANTIGUEDAD_HISTORIAL else f'madurez_{meses}'
        predMadurez[nombre] = prediccionesAblacion(variante, fabricaModelo, {nombre: []})[nombre]
    sensibilidad = resumirAblacion(valid.y, predMadurez, grupos=grupos)
    sensibilidad['meses_minimos'] = [config.MESES_ANTIGUEDAD_HISTORIAL, 2 * config.MESES_ANTIGUEDAD_HISTORIAL]
    sensibilidad.assign(modelo='candidato-v1').to_csv(METRICAS / '05_sensibilidad_madurez.csv', index=False)
    tabla = pd.read_csv(METRICAS / '05_ablacion_grupos.csv')
    if not tabla.modelo.eq('candidato-v1').all():
        raise ValueError('S2-05 debe ejecutarse con el candidato final')
    actual = historial[historial.escenario.isin(['sin_dev','sin_pub'])].copy()
    actual['escenario'] = actual.escenario.replace({'sin_dev':'sin_desarrollador','sin_pub':'sin_publisher'})
    tabla = pd.concat([tabla[~tabla.escenario.isin(actual.escenario)], actual], ignore_index=True)
    decision = decisionGrupos(tabla)
    decision.to_csv(METRICAS / '05_decision_grupos.csv', index=False)
    print(decision.to_string(index=False))


if __name__ == '__main__':
    main()
