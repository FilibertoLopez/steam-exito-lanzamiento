"""Pipeline de limpieza e ingeniería de variables (todo lo previo al modelo baseline).

    cargarSlim -> verificarVersion -> [pasos de limpieza] -> [bloques de variables + objetivo]
    -> tabla unificada -> filtrarMuestra -> particionTemporal -> data/processed/

Guarda en data/processed/ (no se versiona) steam_modelo.parquet, particion.parquet y
grupos_desarrollador.parquet (app_id, grupo_dev; S2-00, para S2-06 y el bootstrap de S2-07).

Uso:
    from steam_exito.pipeline import correrPipeline
    r = correrPipeline()                          # falla si algún paso aún no está implementado
    r = correrPipeline(permitirPendientes=True)   # omite los pendientes (útil durante el sprint)
    r["muestra"], r["particion"], r["grupos"], r["omitidos"]
"""
from collections import namedtuple

import pandas as pd

from steam_exito import carga, config, contrato, evaluacion, limpieza_basica, muestra
from steam_exito.parsers import aLista
from steam_exito import variables_desarrollador as vd
from steam_exito import variables_ficha as vf
from steam_exito import variables_generos as vg
from steam_exito import variables_idiomas as vi
from steam_exito import variables_precio_fecha as vp

Paso = namedtuple("Paso", "nombre funcion responsable")

PASOS_LIMPIEZA = [
    Paso("tipos", limpieza_basica.convertirTipos, "Filiberto"),
    Paso("fechas", limpieza_basica.limpiarFechas, "Filiberto"),
    Paso("precios", limpieza_basica.limpiarPrecios, "Filiberto"),
    Paso("sin_dato", limpieza_basica.marcarSinDato, "Filiberto"),
    Paso("no_juegos", vg.quitarNoJuegos, "Luis"),
]

BLOQUES = [
    Paso("precio", vp.variablesPrecio, "Filiberto"),
    Paso("fecha", vp.variablesFecha, "Filiberto"),
    Paso("ficha", vf.variablesFicha, "Filiberto"),
    Paso("generos", vg.variablesGeneros, "Luis"),
    Paso("categorias", vg.variablesCategorias, "Luis"),
    Paso("idiomas", vi.variablesIdiomas, "Luis"),
    Paso("desarrollador", vd.variablesDesarrollador, "Diana"),
    Paso("publisher", vd.variablesPublisher, "Diana"),
    Paso("objetivo", muestra.construirObjetivo, "Alejandra"),
]


def _ejecutar(paso, args, permitirPendientes, omitidos):
    try:
        return paso.funcion(*args)
    except NotImplementedError:
        if not permitirPendientes:
            raise
        omitidos.append(f"{paso.nombre} ({paso.responsable})")
        return None


def ensamblar(base: pd.DataFrame, bloques: list) -> pd.DataFrame:
    """Une la tabla base (app_id, name, release_date) con los bloques por app_id."""
    tabla = base.set_index("app_id")
    for bloque in bloques:
        repetidas = set(tabla.columns) & set(bloque.columns)
        if repetidas:
            raise ValueError(f"Columnas repetidas entre bloques: {sorted(repetidas)}")
        tabla = tabla.join(bloque, how="left")
    return tabla.reset_index()


def gruposDesarrollador(df: pd.DataFrame, appIds) -> pd.DataFrame:
    """Asigna a cada juego su grupo de desarrollador para particiones y bootstrap agrupados.

    Entradas:
        df: tabla con app_id y developers (la del pipeline, después de la limpieza).
        appIds: app_id de los juegos de la muestra; define las filas y su orden.

    Salida:
        DataFrame con columnas app_id y grupo_dev, una fila por app_id de appIds.

    Reglas:
        grupo_dev es el primer desarrollador de parsers.aLista(developers), con strip() y
        casefold(), para que "Valve" y " valve " caigan en el mismo grupo. Si el juego no
        tiene desarrollador (o no aparece en df), grupo_dev = "sin_dev_<app_id>": queda solo
        en su grupo en vez de juntar a todos los juegos sin dato. Falla si df no trae
        developers o si appIds tiene repetidos.
    """
    if "developers" not in df.columns:
        raise ValueError("gruposDesarrollador: falta columna developers")
    appIds = pd.Index(appIds, name="app_id")
    if not appIds.is_unique:
        raise ValueError("gruposDesarrollador: app_id repetidos")

    def primerDesarrollador(valor):
        nombres = [n.strip().casefold() for n in aLista(valor)]
        nombres = [n for n in nombres if n]
        return nombres[0] if nombres else None

    primero = (
        df.drop_duplicates("app_id").set_index("app_id")["developers"]
        .map(primerDesarrollador).reindex(appIds)
    )
    sinDato = "sin_dev_" + pd.Series(appIds.astype(str), index=appIds)
    grupo = primero.where(primero.notna(), sinDato).astype(str)
    return pd.DataFrame({"app_id": appIds.to_numpy(), "grupo_dev": grupo.to_numpy()})


def correrPipeline(df: pd.DataFrame | None = None, permitirPendientes: bool = False,
                   guardar: bool = False, verificar: bool = True) -> dict:
    """Ejecuta todo el pipeline y devuelve ``tabla``, ``muestra``, ``particion``, ``grupos``
    y ``omitidos``."""
    contrato.BITACORA.clear()
    df = carga.cargarSlim() if df is None else df
    if verificar:
        carga.verificarVersion(df)
    omitidos: list = []

    for paso in PASOS_LIMPIEZA:
        salida = _ejecutar(paso, (df,), permitirPendientes, omitidos)
        df = df if salida is None else salida

    bloques = []
    for paso in BLOQUES:
        salida = _ejecutar(paso, (df,), permitirPendientes, omitidos)
        if salida is not None:
            bloques.append(salida)

    columnasBase = [c for c in config.COLUMNAS_BASE if c in df.columns]
    tabla = ensamblar(df[columnasBase], bloques)

    paso = Paso("muestra", muestra.filtrarMuestra, "Alejandra")
    salida = _ejecutar(paso, (tabla,), permitirPendientes, omitidos)
    seleccion = tabla if salida is None else salida

    paso = Paso("particion", evaluacion.particionTemporal, "Alejandra")
    particion = _ejecutar(paso, (seleccion,), permitirPendientes, omitidos)

    grupos = gruposDesarrollador(df, seleccion["app_id"])

    if guardar:
        carga.guardarProcesado(seleccion, config.NOMBRE_TABLA_MODELO)
        if particion is not None:
            carga.guardarProcesado(particion.to_frame("conjunto"), config.NOMBRE_PARTICION)
        carga.guardarProcesado(grupos, config.NOMBRE_GRUPOS_DEV)
    return {"tabla": tabla, "muestra": seleccion, "particion": particion, "grupos": grupos,
            "omitidos": omitidos, "bitacora": contrato.resumenBitacora()}


if __name__ == "__main__":  # python -m steam_exito.pipeline
    # Sin pendientes: si falta un paso, falla en vez de guardar un parquet incompleto.
    r = correrPipeline(permitirPendientes=False, guardar=True)
    print("Pendientes:", r["omitidos"] or "ninguno")
    print(r["bitacora"].to_string(index=False))
