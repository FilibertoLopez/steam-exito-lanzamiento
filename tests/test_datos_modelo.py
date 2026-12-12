"""Pruebas de preparación de datos y validación temporal.

Responsable: Luis.
Issue: S2-01.
"""

import numpy as np
import pandas as pd
import pytest

from steam_exito import config
from steam_exito import datos_modelo

from tests.datos_sinteticos import tablaSintetica


@pytest.fixture
def configuracion(monkeypatch):
    """Proporciona las constantes acordadas para el Sprint 2."""

    # utilizar provisionalmente el contrato del anexo a
    constantes = {
        "GRUPOS_VARIABLES": {
            "precio": ("precio_",),
            "fecha": ("fecha_",),
            "ficha": ("ficha_",),
            "generos": ("gen_",),
            "categorias": ("cat_",),
            "idiomas": ("idi_",),
            "desarrollador": ("dev_",),
            "publisher": ("pub_",)
        },
        "CV_TEMPORAL_SPLITS": 5,
        "OBJETIVO_CLASIFICACION": "y_bueno",
        "NOMBRE_TABLA_MODELO": "steam_modelo",
        "NOMBRE_PARTICION": "particion"
    }

    # agregar temporalmente solo las constantes faltantes
    for nombre, valor in constantes.items():

        if not hasattr(config, nombre):
            monkeypatch.setattr(
                config,
                nombre,
                valor,
                raising=False
            )


@pytest.fixture
def datosPrueba(monkeypatch, configuracion):
    """Sustituye la carga de datos reales por datos sintéticos."""

    tabla, particion = tablaSintetica()

    # sustituir las funciones que leen los parquet
    monkeypatch.setattr(
        datos_modelo,
        "cargarTablaModelo",
        lambda: tabla.copy()
    )

    monkeypatch.setattr(
        datos_modelo,
        "cargarParticion",
        lambda: particion.copy()
    )

    return tabla, particion


def testTablaSintetica():

    # verificar dimensiones y objetivos
    tabla, particion = tablaSintetica()

    assert tabla.shape == (400, 103)
    assert tabla["app_id"].is_unique
    assert tabla["release_date"].is_monotonic_increasing

    assert tabla["y_pct_pos"].notna().all()
    assert tabla["y_bueno"].notna().all()
    assert tabla["y_bueno"].isin([0, 1]).all()

    assert tabla["dev_pct_pos_previo"].isna().any()

    assert particion.index.name == "app_id"
    assert set(tabla["app_id"]) == set(particion.index)


def testReproducibilidad():

    # comprobar que la misma semilla genera los mismos datos
    tablaA, particionA = tablaSintetica()
    tablaB, particionB = tablaSintetica()

    pd.testing.assert_frame_equal(tablaA, tablaB)
    pd.testing.assert_series_equal(particionA, particionB)


def testColumnasPredictoras(datosPrueba):

    tabla, _ = datosPrueba

    columnas = datos_modelo.columnasPredictoras(tabla)

    # verificar que solo se seleccionen predictores
    assert len(columnas) == 95

    assert "app_id" not in columnas
    assert "name" not in columnas
    assert "release_date" not in columnas

    assert not any(c.startswith("y_") for c in columnas)

    assert not set(columnas).intersection(
        config.COLUMNAS_POST
    )


def testSeleccionGrupos(datosPrueba):

    tabla, _ = datosPrueba

    # seleccionar únicamente precio y géneros
    columnas = datos_modelo.columnasPredictoras(
        tabla,
        grupos=("precio", "generos")
    )

    assert len(columnas) == 20

    assert all(
        c.startswith(("precio_", "gen_"))
        for c in columnas
    )


def testExcluirGrupos(datosPrueba):

    tabla, _ = datosPrueba

    # excluir el historial de desarrollador y publisher
    columnas = datos_modelo.columnasPredictoras(
        tabla,
        excluirGrupos=("desarrollador", "publisher")
    )

    assert len(columnas) == 85

    assert not any(
        c.startswith(("dev_", "pub_"))
        for c in columnas
    )


def testGrupoInvalido(datosPrueba):

    tabla, _ = datosPrueba

    # comprobar que se rechacen grupos inexistentes
    with pytest.raises(ValueError):
        datos_modelo.columnasPredictoras(
            tabla,
            grupos=("grupo_inexistente",)
        )


@pytest.mark.parametrize(
    "columna",
    [
        "app_id",
        "name",
        "release_date",
        "y_pct_pos",
        "positive"
    ]
)
def testColumnasProhibidas(
    columna,
    datosPrueba,
    monkeypatch
):

    tabla, _ = datosPrueba

    tabla = tabla.copy()
    tabla[columna] = 0

    # simular una configuración que permite una columna prohibida
    grupos = dict(config.GRUPOS_VARIABLES)

    grupos["prohibido"] = (columna,)

    monkeypatch.setattr(
        config,
        "GRUPOS_VARIABLES",
        grupos
    )

    # comprobar que la protección contra fuga detecte el error
    with pytest.raises(
        ValueError,
        match="Columnas prohibidas"
    ):
        datos_modelo.columnasPredictoras(
            tabla,
            grupos=("prohibido",)
        )


def testPrepararDatosSinPrueba(datosPrueba):

    _, particion = datosPrueba

    datos = datos_modelo.prepararDatos(
        incluirPrueba=False
    )

    # verificar que las filas de prueba no existan en el objeto
    assert len(datos.X) == 340

    assert set(datos.conjunto.unique()) == {
        "train", "valid"
    }

    idsPrueba = particion[
        particion.eq("test")
    ].index

    assert not datos.X.index.isin(idsPrueba).any()
    assert not datos.y.index.isin(idsPrueba).any()
    assert not datos.yBueno.index.isin(idsPrueba).any()
    assert not datos.fechas.index.isin(idsPrueba).any()
    assert not datos.anio.index.isin(idsPrueba).any()


def testAlineacionDatos(datosPrueba):

    tabla, particion = datosPrueba

    datos = datos_modelo.prepararDatos()

    # comprobar que todos los objetos compartan el mismo índice
    assert datos.X.index.equals(datos.y.index)
    assert datos.X.index.equals(datos.yBueno.index)
    assert datos.X.index.equals(datos.conjunto.index)
    assert datos.X.index.equals(datos.fechas.index)
    assert datos.X.index.equals(datos.anio.index)

    # comprobar que los objetivos correspondan al videojuego correcto
    objetivo = tabla.set_index("app_id")["y_pct_pos"]

    pd.testing.assert_series_equal(
        datos.y,
        objetivo.reindex(datos.X.index)
    )

    pd.testing.assert_series_equal(
        datos.conjunto,
        particion.reindex(datos.X.index)
    )


def testSubconjuntos(datosPrueba):

    datos = datos_modelo.prepararDatos()

    train = datos.subconjunto("train")
    valid = datos.subconjunto("valid")

    # comprobar tamaños y separación temporal
    assert len(train.X) == 280
    assert len(valid.X) == 60

    assert train.conjunto.eq("train").all()
    assert valid.conjunto.eq("valid").all()

    assert train.fechas.max() < valid.fechas.min()

    assert not train.X.index.isin(valid.X.index).any()


def testPruebaNoDisponible(datosPrueba):

    datos = datos_modelo.prepararDatos()

    # impedir el acceso a un conjunto que fue excluido
    with pytest.raises(ValueError):
        datos.subconjunto("test")


def testExcluirColumnas(datosPrueba):

    datos = datos_modelo.prepararDatos(
        columnasExcluir=("precio_log", "idi_n_idiomas")
    )

    # comprobar la exclusión de variables individuales
    assert "precio_log" not in datos.X.columns
    assert "idi_n_idiomas" not in datos.X.columns

    assert datos.X.shape[1] == 93


def testObjetivosSinNaN(datosPrueba):

    datos = datos_modelo.prepararDatos()

    # verificar que ambos objetivos estén completos
    assert datos.y.notna().all()
    assert datos.yBueno.notna().all()


def testRechazarObjetivoNulo(datosPrueba, monkeypatch):

    tabla, particion = datosPrueba

    tabla = tabla.copy()

    appId = particion[
        particion.eq("train")
    ].index[0]

    tabla.loc[
        tabla["app_id"].eq(appId),
        "y_pct_pos"
    ] = np.nan

    monkeypatch.setattr(
        datos_modelo,
        "cargarTablaModelo",
        lambda: tabla
    )

    # comprobar que un objetivo faltante produzca un error
    with pytest.raises(
        ValueError,
        match="objetivos contienen valores faltantes"
    ):
        datos_modelo.prepararDatos()


def testCvTemporal(datosPrueba):

    datos = datos_modelo.prepararDatos()
    train = datos.subconjunto("train")

    fechas = train.fechas.reset_index(drop=True)

    folds = datos_modelo.cvTemporal(fechas)

    assert len(folds) == config.CV_TEMPORAL_SPLITS

    # comprobar que ningún fold utilice información futura
    for indicesTrain, indicesValid in folds:

        fechasTrain = fechas.iloc[indicesTrain]
        fechasValid = fechas.iloc[indicesValid]

        assert fechasTrain.max() <= fechasValid.min()

        assert not np.intersect1d(
            indicesTrain,
            indicesValid
        ).size


def testCvTemporalDesordenada(configuracion):

    fechas = pd.Series(
        pd.date_range(
            "2020-01-01",
            periods=30
        )
    )

    fechas = fechas.sample(
        frac=1,
        random_state=config.SEMILLA
    ).reset_index(drop=True)

    folds = datos_modelo.cvTemporal(fechas)

    # verificar los índices posicionales con fechas desordenadas
    for indicesTrain, indicesValid in folds:

        assert (
            fechas.iloc[indicesTrain].max()
            <= fechas.iloc[indicesValid].min()
        )


def testCvTemporalNoParteDias(configuracion):

    # 10 días con 3 juegos cada uno: con 30 juegos y 5 folds,
    # TimeSeriesSplit corta en las posiciones 5, 10, 15, 20 y 25,
    # y cuatro de esos cortes caen a mitad de un día
    fechas = pd.Series(
        np.repeat(
            pd.date_range("2020-01-01", periods=10),
            3
        )
    )

    fechas = fechas.sample(
        frac=1,
        random_state=config.SEMILLA
    ).reset_index(drop=True)

    folds = datos_modelo.cvTemporal(fechas, nSplits=5)

    assert len(folds) == 5

    for indicesTrain, indicesValid in folds:

        fechasTrain = fechas.iloc[indicesTrain]
        fechasValid = fechas.iloc[indicesValid]

        # ningún día aparece a la vez en train y en validación
        assert fechasTrain.max() < fechasValid.min()
        assert not set(fechasTrain) & set(fechasValid)

        # cada día de la validación queda completo en ella
        for dia in fechasValid.unique():
            assert (fechas == dia).sum() == (fechasValid == dia).sum()

    # la validación de cada fold empieza donde acaba su train
    # y el último fold llega hasta el último juego
    inicios = [len(indicesTrain) for indicesTrain, _ in folds]
    fines = [
        len(indicesTrain) + len(indicesValid)
        for indicesTrain, indicesValid in folds
    ]

    assert inicios == sorted(inicios)
    assert inicios[1:] == fines[:-1]
    assert fines[-1] == len(fechas)


def testCvTemporalDiasConHora(configuracion):

    # dos juegos del mismo día con distinta hora cuentan como el mismo día
    fechas = pd.Series(
        pd.to_datetime([
            "2020-01-01 08:00", "2020-01-01 20:00",
            "2020-01-02 08:00", "2020-01-02 20:00",
            "2020-01-03 08:00", "2020-01-03 20:00",
            "2020-01-04 08:00", "2020-01-04 20:00",
            "2020-01-05 08:00",
        ])
    )

    folds = datos_modelo.cvTemporal(fechas, nSplits=2)
    dias = fechas.dt.normalize()

    for indicesTrain, indicesValid in folds:
        assert dias.iloc[indicesTrain].max() < dias.iloc[indicesValid].min()


def testCvTemporalDiaQueAbsorbeUnFold(configuracion):

    # un solo día con casi todos los juegos deja un fold sin validación
    fechas = pd.Series(
        pd.to_datetime(
            ["2020-01-01"] + ["2020-01-02"] * 10 + ["2020-01-03"]
        )
    )

    with pytest.raises(ValueError, match="quedó sin validación"):
        datos_modelo.cvTemporal(fechas, nSplits=3)
