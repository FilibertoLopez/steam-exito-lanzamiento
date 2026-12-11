"""Carga y preparación de datos para modelado.

Responsable: Luis.
Issue: S2-01.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from sklearn.model_selection import TimeSeriesSplit

from steam_exito import config


@dataclass
class DatosModelo:
    """Contiene los predictores, objetivos y metadatos de modelado."""

    X: pd.DataFrame
    y: pd.Series
    yBueno: pd.Series
    conjunto: pd.Series
    fechas: pd.Series
    anio: pd.Series

    def subconjunto(self, nombre):
        """Devuelve los datos correspondientes al conjunto solicitado."""

        # verificar que el conjunto esté disponible
        mascara = self.conjunto.eq(nombre)

        if not mascara.any():
            raise ValueError(f"Conjunto no disponible: {nombre}")

        # conservar la alineación entre predictores y objetivos
        return DatosModelo(
            X=self.X.loc[mascara].copy(),
            y=self.y.loc[mascara].copy(),
            yBueno=self.yBueno.loc[mascara].copy(),
            conjunto=self.conjunto.loc[mascara].copy(),
            fechas=self.fechas.loc[mascara].copy(),
            anio=self.anio.loc[mascara].copy()
        )


def cargarTablaModelo():
    """Carga la tabla de modelado generada por el pipeline."""

    ruta = (
        config.DATA_DIR
        / "processed"
        / f"{config.NOMBRE_TABLA_MODELO}.parquet"
    )

    # comprobar que el pipeline haya generado los datos
    if not ruta.exists():
        raise FileNotFoundError(f"No existe la tabla: {ruta}")

    return pd.read_parquet(ruta)


def cargarParticion():
    """Carga la partición temporal como una Serie indexada por app_id."""

    ruta = (
        config.DATA_DIR
        / "processed"
        / f"{config.NOMBRE_PARTICION}.parquet"
    )

    if not ruta.exists():
        raise FileNotFoundError(f"No existe la partición: {ruta}")

    particion = pd.read_parquet(ruta)

    # verificar el esquema de la partición
    if "conjunto" not in particion.columns:
        raise ValueError("La partición debe contener conjunto")

    if particion.index.name != "app_id":
        raise ValueError("La partición debe estar indexada por app_id")

    if not particion.index.is_unique:
        raise ValueError("La partición contiene app_id duplicados")

    return particion["conjunto"].copy()


def columnasPredictoras(tabla, grupos=None, excluirGrupos=()):
    """Selecciona predictores por grupo y verifica posibles fugas.

    Recibe una tabla y los grupos que se incluyen o excluyen.
    Devuelve una lista de nombres de columnas permitidas.
    """

    gruposDisponibles = config.GRUPOS_VARIABLES

    # seleccionar todos los grupos cuando no se especifican
    if grupos is None:
        grupos = tuple(gruposDisponibles)

    elif isinstance(grupos, str):
        grupos = (grupos,)

    if isinstance(excluirGrupos, str):
        excluirGrupos = (excluirGrupos,)

    # verificar que los grupos solicitados existan
    desconocidos = (
        set(grupos) | set(excluirGrupos)
    ) - set(gruposDisponibles)

    if desconocidos:
        raise ValueError(
            f"Grupos desconocidos: {sorted(desconocidos)}"
        )

    gruposActivos = [
        grupo for grupo in grupos
        if grupo not in excluirGrupos
    ]

    # reunir los prefijos de los grupos seleccionados
    prefijos = tuple(
        prefijo
        for grupo in gruposActivos
        for prefijo in gruposDisponibles[grupo]
    )

    columnas = [
        columna for columna in tabla.columns
        if columna.startswith(prefijos)
    ]

    # impedir que identificadores u objetivos entren al modelo
    prohibidas = (
        set(config.COLUMNAS_BASE)
        | set(config.COLUMNAS_POST)
    )

    fuga = [
        columna for columna in columnas
        if columna in prohibidas
        or columna.startswith(config.PREFIJOS["objetivo"])
    ]

    if fuga:
        raise ValueError(
            f"Columnas prohibidas como predictores: {fuga}"
        )

    if not columnas:
        raise ValueError("No se seleccionaron predictores")

    return columnas


def prepararDatos(
    grupos=None,
    excluirGrupos=(),
    incluirPrueba=False,
    columnasExcluir=()
):
    """Prepara los datos para regresión y clasificación.

    Selecciona los grupos de predictores y alinea la partición
    mediante app_id. Por defecto excluye las filas de prueba.

    Devuelve un objeto DatosModelo con predictores, objetivos,
    conjunto, fechas y año de lanzamiento.
    """

    tabla = cargarTablaModelo()
    particion = cargarParticion()

    # verificar que cada videojuego tenga un identificador único
    if "app_id" not in tabla.columns:
        raise ValueError("La tabla debe contener app_id")

    if tabla["app_id"].isna().any():
        raise ValueError("La tabla contiene app_id nulos")

    if tabla["app_id"].duplicated().any():
        raise ValueError("La tabla contiene app_id duplicados")

    tabla = tabla.set_index("app_id")

    # verificar que ambos archivos correspondan a la misma muestra
    if set(tabla.index) != set(particion.index):
        raise ValueError("La tabla y la partición no coinciden")

    conjunto = particion.reindex(tabla.index)

    if not conjunto.isin(("train", "valid", "test")).all():
        raise ValueError("La partición contiene conjuntos inválidos")

    # eliminar las filas de prueba antes de preparar los datos
    if not incluirPrueba:
        mascara = conjunto.isin(("train", "valid"))

        tabla = tabla.loc[mascara].copy()
        conjunto = conjunto.loc[mascara].copy()

    # ordenar cronológicamente las observaciones
    tabla = tabla.sort_values(
        "release_date",
        kind="stable"
    )

    conjunto = conjunto.reindex(tabla.index)

    # seleccionar los predictores permitidos
    columnas = columnasPredictoras(
        tabla,
        grupos=grupos,
        excluirGrupos=excluirGrupos
    )

    columnas = [
        columna for columna in columnas
        if columna not in columnasExcluir
    ]

    if not columnas:
        raise ValueError("No quedan predictores disponibles")

    X = tabla[columnas].copy()

    # recuperar los objetivos de regresión y clasificación
    y = tabla[config.OBJETIVO_PRINCIPAL].copy()
    yBueno = tabla[config.OBJETIVO_CLASIFICACION].copy()

    if y.isna().any() or yBueno.isna().any():
        raise ValueError("Los objetivos contienen valores faltantes")

    # conservar las fechas como información auxiliar
    fechas = pd.to_datetime(
        tabla["release_date"],
        errors="coerce"
    )

    if fechas.isna().any():
        raise ValueError("Existen fechas de lanzamiento inválidas")

    anio = fechas.dt.year.rename("anio")

    return DatosModelo(
        X=X,
        y=y,
        yBueno=yBueno,
        conjunto=conjunto,
        fechas=fechas,
        anio=anio
    )


def cvTemporal(fechas, nSplits=None):
    """Genera folds de validación temporal hacia adelante sin partir días.

    Recibe las fechas del conjunto de entrenamiento y devuelve
    pares de índices posicionales de entrenamiento y validación.

    Los cortes salen de TimeSeriesSplit sobre las posiciones ordenadas
    por fecha y después se mueven al final del día (D-020, issue #85):
    todos los juegos de una misma fecha quedan del mismo lado del corte,
    así que cada fold entrena solo con días anteriores a su validación.
    """

    if nSplits is None:
        nSplits = config.CV_TEMPORAL_SPLITS

    fechas = pd.to_datetime(
        pd.Series(fechas),
        errors="coerce"
    )

    if fechas.isna().any():
        raise ValueError("Existen fechas inválidas")

    # comparar por día, aunque la fecha traiga hora
    dias = fechas.dt.normalize().to_numpy()

    # obtener las posiciones ordenadas cronológicamente
    orden = np.argsort(
        dias,
        kind="stable"
    )
    diasOrdenados = dias[orden]
    nJuegos = len(orden)

    separador = TimeSeriesSplit(n_splits=nSplits)

    # inicio de la validación de cada fold en las posiciones ordenadas
    cortes = [
        len(indiceTrain)
        for indiceTrain, _
        in separador.split(orden)
    ]

    # mover cada corte al inicio del día siguiente: searchsorted con
    # side="right" da la primera posición posterior al día del corte
    cortesAjustados = [
        int(np.searchsorted(
            diasOrdenados,
            diasOrdenados[corte - 1],
            side="right"
        ))
        for corte in cortes
    ]

    limites = cortesAjustados + [nJuegos]

    folds = []

    for numeroFold, (inicio, fin) in enumerate(
        zip(limites[:-1], limites[1:]),
        start=1
    ):

        # un día con demasiados juegos puede tragarse un fold completo
        if fin <= inicio:
            raise ValueError(
                f"El fold {numeroFold} quedó sin validación al no partir "
                "días; reducir nSplits o revisar las fechas repetidas"
            )

        # recuperar las posiciones respecto a los datos originales
        folds.append((orden[:inicio], orden[inicio:fin]))

    return folds
