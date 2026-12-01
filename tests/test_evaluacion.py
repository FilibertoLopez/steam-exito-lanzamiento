import numpy as np
import pandas as pd
import pytest

from steam_exito.evaluacion import fechasDeCorte, particionTemporal


def _dfParticion():
    fechas = pd.date_range("2020-01-01", periods=10, freq="D").repeat(10)
    return pd.DataFrame({
        "app_id": range(100, 200),
        "release_date": fechas,
        "y_pct_pos": np.linspace(0.1, 1.0, len(fechas)),
        "columna_irrelevante": "sin usar",
    })


def test_particion_forma_indice_nombre_y_tres_conjuntos():
    salida = particionTemporal(_dfParticion())

    assert isinstance(salida, pd.Series)
    assert salida.index.name == "app_id"
    assert salida.name == "conjunto"
    assert set(salida.unique()) == {"train", "valid", "test"}


def test_particion_orden_temporal_estricto():
    df = _dfParticion()
    salida = particionTemporal(df)
    fechasPorApp = df.set_index("app_id")["release_date"]
    fechasPorConjunto = fechasPorApp.groupby(salida).agg(["min", "max"])

    assert fechasPorConjunto.loc["train", "max"] < fechasPorConjunto.loc["valid", "min"]
    assert fechasPorConjunto.loc["valid", "max"] < fechasPorConjunto.loc["test", "min"]


def test_particion_no_separa_dias_de_corte_y_los_asigna_al_conjunto_anterior():
    df = _dfParticion()
    cortes = fechasDeCorte(df)
    salida = particionTemporal(df)
    dias = df["release_date"].dt.normalize()

    assert salida.loc[df.loc[dias == cortes[0].normalize(), "app_id"]].eq("train").all()
    assert salida.loc[df.loc[dias == cortes[1].normalize(), "app_id"]].eq("valid").all()


def test_particion_fracciones_personalizadas():
    df = _dfParticion()
    salida = particionTemporal(df, fraccionTrain=0.5, fraccionValid=0.25)
    cortes = fechasDeCorte(df, fraccionTrain=0.5, fraccionValid=0.25)

    assert salida.loc[df.loc[df["release_date"] <= cortes[0], "app_id"]].eq("train").all()
    assert salida.loc[df.loc[
        (df["release_date"] > cortes[0]) & (df["release_date"] <= cortes[1]), "app_id"
    ]].eq("valid").all()
    assert salida.loc[df.loc[df["release_date"] > cortes[1], "app_id"]].eq("test").all()


def test_particion_no_depende_del_orden_de_entrada():
    df = _dfParticion()
    original = particionTemporal(df)
    invertido = particionTemporal(df.iloc[::-1].reset_index(drop=True))

    pd.testing.assert_series_equal(original, invertido)


def test_particion_usa_solo_app_id_y_release_date():
    df = _dfParticion()
    esperado = particionTemporal(df[["app_id", "release_date"]])
    df["y_pct_pos"] = 1 - df["y_pct_pos"]

    pd.testing.assert_series_equal(esperado, particionTemporal(df))


def test_particion_no_modifica_la_entrada():
    df = _dfParticion()
    copia = df.copy()

    particionTemporal(df)

    pd.testing.assert_frame_equal(df, copia)


@pytest.mark.parametrize(
    ("fraccionTrain", "fraccionValid"),
    [(-0.1, 0.1), (0.7, -0.1), (0.8, 0.2), (float("nan"), 0.1)],
)
def test_fracciones_invalidas_lanzan_value_error(fraccionTrain, fraccionValid):
    with pytest.raises(ValueError, match="fracciones"):
        particionTemporal(
            _dfParticion(),
            fraccionTrain=fraccionTrain,
            fraccionValid=fraccionValid,
        )


def test_fechas_nulas_lanzan_value_error():
    df = _dfParticion()
    df.loc[0, "release_date"] = pd.NaT

    with pytest.raises(ValueError, match="NaT"):
        particionTemporal(df)


def test_app_id_duplicado_lanza_value_error():
    df = _dfParticion()
    df.loc[1, "app_id"] = df.loc[0, "app_id"]

    with pytest.raises(ValueError, match="app_id"):
        particionTemporal(df)


def test_dataframe_vacio_y_fechas_de_corte():
    df = pd.DataFrame({
        "app_id": pd.Series(dtype="int64"),
        "release_date": pd.Series(dtype="datetime64[ns]"),
    })

    salida = particionTemporal(df)
    cortes = fechasDeCorte(df)

    assert salida.empty
    assert salida.index.name == "app_id"
    assert salida.name == "conjunto"
    assert pd.isna(cortes[0]) and pd.isna(cortes[1])


def test_un_juego_se_asigna_a_train():
    df = pd.DataFrame({
        "app_id": [1],
        "release_date": pd.to_datetime(["2022-01-01"]),
    })

    salida = particionTemporal(df)

    assert salida.to_dict() == {1: "train"}


def test_fechas_todas_iguales_no_se_dividen():
    df = pd.DataFrame({
        "app_id": [3, 1, 2],
        "release_date": pd.to_datetime(["2022-01-01"] * 3),
    })

    salida = particionTemporal(df)

    assert salida.eq("train").all()


def test_fechas_de_corte_coinciden_con_limites_de_la_particion():
    df = _dfParticion()
    corteTrain, corteValid = fechasDeCorte(df)
    salida = particionTemporal(df)
    fechasPorApp = df.set_index("app_id")["release_date"]

    fechaFinTrain = fechasPorApp.loc[salida[salida == "train"].index].max()
    fechaInicioValid = fechasPorApp.loc[salida[salida == "valid"].index].min()
    fechaFinValid = fechasPorApp.loc[salida[salida == "valid"].index].max()
    fechaInicioTest = fechasPorApp.loc[salida[salida == "test"].index].min()
    assert fechaFinTrain <= corteTrain < fechaInicioValid
    assert fechaFinValid <= corteValid < fechaInicioTest
