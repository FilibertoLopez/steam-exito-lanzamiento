"""Pruebas de la comparación de modelos y la regla de selección.

Responsable: Filiberto.
Issues: S2-02 y S2-04.
"""

import json

import numpy as np
import pandas as pd
import pytest

from steam_exito import config
from steam_exito.ajuste import (
    aplicarReglaSeleccion,
    errorEstandarDiferencia,
    marcarSuperaBaselines,
    tablaValidacion
)


def _resultados():
    """Resultados de regresión con el formato del contrato."""

    filas = [
        ("B1_media_train", "train", 0.16), ("B1_media_train", "valid", 0.145),
        ("B2_cohorte_previa", "valid", 0.136),
        ("B3_OLS", "train", 0.142), ("B3_OLS", "valid", 0.130),
        ("ridge", "train", 0.141), ("ridge", "valid", 0.1302),
        ("hgb", "train", 0.100), ("hgb", "valid", 0.120)
    ]

    return pd.DataFrame(
        [
            {"modelo": m, "conjunto": c, "rmse": r, "mae": r * 0.8, "sesgo": 0.01}
            for m, c, r in filas
        ]
    )


def testTablaValidacionBrecha():
    """La brecha es RMSE de valid menos RMSE de train; NaN sin train."""

    tabla = tablaValidacion(_resultados()).set_index("modelo")

    assert tabla.loc["hgb", "brecha"] == pytest.approx(0.020)
    assert np.isnan(tabla.loc["B2_cohorte_previa", "brecha"])
    assert len(tabla) == 5


def testTablaValidacionSinPrueba():
    """Falla si aparecen filas de prueba."""

    resultados = _resultados()
    resultados.loc[0, "conjunto"] = "test"

    with pytest.raises(ValueError):
        tablaValidacion(resultados)


def testTablaValidacionContrato():
    """Falla si falta una columna del contrato."""

    with pytest.raises(ValueError):
        tablaValidacion(_resultados().drop(columns="sesgo"))


def testMarcarSuperaBaselines():
    """Solo los modelos con RMSE menor que B1 y B2 se marcan."""

    tabla = marcarSuperaBaselines(tablaValidacion(_resultados())).set_index("modelo")

    assert tabla.loc["B3_OLS", "supera_baselines"]
    assert tabla.loc["hgb", "supera_baselines"]
    assert not tabla.loc["B1_media_train", "supera_baselines"]
    assert not tabla.loc["B2_cohorte_previa", "supera_baselines"]


def testErrorEstandarDiferencia():
    """Diferencia exacta, error estándar positivo y reproducible."""

    generador = np.random.default_rng(0)
    y = generador.normal(size=500)
    prediccionA = y + generador.normal(scale=0.5, size=500)
    prediccionB = y + generador.normal(scale=0.4, size=500)

    diferencia, errorEstandar = errorEstandarDiferencia(y, prediccionA, prediccionB, nBootstrap=100)

    esperado = np.sqrt(np.mean((y - prediccionA) ** 2)) - np.sqrt(np.mean((y - prediccionB) ** 2))

    assert diferencia == pytest.approx(esperado)
    assert errorEstandar > 0
    assert errorEstandarDiferencia(y, prediccionA, prediccionB, nBootstrap=100) == (diferencia, errorEstandar)


def testErrorEstandarModelosIguales():
    """Dos predicciones idénticas tienen diferencia y error estándar cero."""

    y = np.arange(10.0)
    prediccion = y + 1

    assert errorEstandarDiferencia(y, prediccion, prediccion, nBootstrap=20) == (0.0, 0.0)


def _prediccionesValid(ruidos, n=400):
    """Objetivo y predicciones sintéticas con distinto nivel de ruido."""

    generador = np.random.default_rng(config.SEMILLA)
    indice = pd.Index(np.arange(n), name="app_id")
    y = pd.Series(generador.normal(size=n), index=indice)

    predicciones = {
        modelo: y + generador.normal(scale=ruido, size=n)
        for modelo, ruido in ruidos.items()
    }

    tabla = pd.DataFrame({
        "modelo": list(ruidos),
        "rmse": [float(np.sqrt(np.mean((y - p) ** 2))) for p in predicciones.values()],
        "mae": 0.0,
        "sesgo": 0.0
    })

    return tabla, y, predicciones


def testReglaPrefiereSimpleDentroDe1EE():
    """Si Ridge queda a menos de 1 EE de HGB, gana Ridge."""

    tabla, y, predicciones = _prediccionesValid({"hgb": 0.300, "ridge": 0.301})

    resultado = aplicarReglaSeleccion(tabla, y, predicciones, nBootstrap=200).set_index("modelo")

    assert resultado.loc["ridge", "dentro_1ee"]
    assert resultado.loc["ridge", "seleccionado"]
    assert not resultado.loc["hgb", "seleccionado"]


def testReglaMejorClaro():
    """Si la diferencia supera 1 EE, gana el de menor RMSE."""

    tabla, y, predicciones = _prediccionesValid({"hgb": 0.2, "ridge": 0.6})

    resultado = aplicarReglaSeleccion(tabla, y, predicciones, nBootstrap=200).set_index("modelo")

    assert not resultado.loc["ridge", "dentro_1ee"]
    assert resultado.loc["hgb", "seleccionado"]
    assert resultado["seleccionado"].sum() == 1


def testReglaIgnoraNoCandidatos():
    """Los baselines B1 y B2 nunca se seleccionan."""

    tabla, y, predicciones = _prediccionesValid({"B1_media_train": 0.01, "ridge": 0.5})

    resultado = aplicarReglaSeleccion(tabla, y, predicciones, nBootstrap=50).set_index("modelo")

    assert not resultado.loc["B1_media_train", "candidato"]
    assert resultado.loc["ridge", "seleccionado"]


def testReglaSinPrediccionesSoloRmse():
    """Un candidato sin predicciones no entra dentro de 1 EE salvo que sea el mejor."""

    tabla, y, predicciones = _prediccionesValid({"hgb": 0.300, "ridge": 0.301})
    del predicciones["ridge"]

    # fijar el orden: ridge queda apenas por detrás de hgb
    rmseHgb = tabla.loc[tabla["modelo"].eq("hgb"), "rmse"].iloc[0]
    tabla.loc[tabla["modelo"].eq("ridge"), "rmse"] = rmseHgb + 0.001

    resultado = aplicarReglaSeleccion(tabla, y, predicciones, nBootstrap=50).set_index("modelo")

    assert np.isnan(resultado.loc["ridge", "ee_delta"])
    assert resultado.loc["hgb", "seleccionado"]


def testAliasModelosArboles():
    """Los nombres de 06c se traducen a los candidatos rf y hgb."""

    resultados = _resultados()
    resultados.loc[resultados["modelo"].eq("hgb"), "modelo"] = "HistGradientBoosting"

    tabla = tablaValidacion(resultados)

    assert "hgb" in set(tabla["modelo"])
    assert "HistGradientBoosting" not in set(tabla["modelo"])


def testReglaExigeSuperarBaselines():
    """Un candidato que no supera a B1 y B2 no se selecciona aunque sea el único."""

    tabla = pd.DataFrame({
        "modelo": ["B1_media_train", "B2_cohorte_previa", "ridge"],
        "rmse": [0.14, 0.12, 0.13],
        "mae": 0.0,
        "sesgo": 0.0
    })
    tabla = marcarSuperaBaselines(tabla)

    assert not tabla.set_index("modelo").loc["ridge", "supera_baselines"]

    with pytest.raises(ValueError, match="Ningún candidato supera a B1 y B2"):
        aplicarReglaSeleccion(tabla, pd.Series(dtype=float), {}, nBootstrap=10)


def testReglaDescartaCandidatoBajoBaselines():
    """Entre varios candidatos, solo compiten los que superan a los baselines."""

    tabla, y, predicciones = _prediccionesValid({"hgb": 0.300, "ridge": 0.301})
    tabla["supera_baselines"] = tabla["modelo"].eq("hgb")

    resultado = aplicarReglaSeleccion(tabla, y, predicciones, nBootstrap=200).set_index("modelo")

    assert not resultado.loc["ridge", "candidato"]
    assert not resultado.loc["ridge", "seleccionado"]
    assert resultado.loc["hgb", "seleccionado"]


# ===================== S2-04: búsqueda de hiperparámetros =====================

from steam_exito.ajuste import (  # noqa: E402
    compararAjuste,
    construirCandidato,
    curvaValidacion,
    buscarHiperparametros,
    espacioBusqueda,
    modelosPorAjustar
)
from steam_exito.datos_modelo import DatosModelo, columnasPredictoras  # noqa: E402
from tests.datos_sinteticos import tablaSintetica  # noqa: E402


def _datosSinteticos(n=300):
    """DatosModelo sintético con train, valid y test (no usa el parquet)."""

    tabla, particion = tablaSintetica(n=n)
    tabla = tabla.set_index("app_id").sort_values("release_date", kind="stable")
    conjunto = particion.reindex(tabla.index)
    fechas = pd.to_datetime(tabla["release_date"])

    return DatosModelo(
        X=tabla[columnasPredictoras(tabla)],
        y=tabla[config.OBJETIVO_PRINCIPAL],
        yBueno=tabla[config.OBJETIVO_CLASIFICACION],
        conjunto=conjunto,
        fechas=fechas,
        anio=fechas.dt.year.rename("anio")
    )


def _hgbRapido(monkeypatch):
    """Espacio de HGB pequeño para que las pruebas sean rápidas."""

    monkeypatch.setitem(config.ESPACIO_BUSQUEDA, "hgb", {
        "learning_rate": ("log", 0.05, 0.2),
        "max_iter": [10, 20],
        "max_leaf_nodes": [7, 15],
        "min_samples_leaf": ("int", 5, 20)
    })


def testEspacioBusquedaTipos():
    """Listas categóricas y tuplas log/int se traducen con prefijo del Pipeline."""

    espacio = espacioBusqueda("hgb")

    assert all(clave.startswith("modelo__") for clave in espacio)
    assert isinstance(espacio["modelo__max_iter"], list)
    assert hasattr(espacio["modelo__learning_rate"], "rvs")

    with pytest.raises(ValueError):
        espacioBusqueda("ridge")


def testConstruirCandidatoDesconocido():
    """Solo se construyen candidatos de regresión conocidos."""

    assert construirCandidato("hgb", max_iter=5).named_steps["modelo"].max_iter == 5

    with pytest.raises(ValueError):
        construirCandidato("B1_media_train")


def testBuscarSoloTrain(monkeypatch):
    """buscarHiperparametros y curvaValidacion rechazan filas que no son de train."""

    _hgbRapido(monkeypatch)
    datos = _datosSinteticos()

    with pytest.raises(ValueError, match="solo acepta filas de train"):
        buscarHiperparametros("hgb", datos, nIter=2)

    with pytest.raises(ValueError, match="solo acepta filas de train"):
        curvaValidacion("hgb", datos, "max_iter", (5, 10))


def testBuscarBitacoraCompletaYReproducible(monkeypatch):
    """La bitácora tiene todas las combinaciones y la misma semilla da los mismos parámetros."""

    _hgbRapido(monkeypatch)
    train = _datosSinteticos().subconjunto("train")

    mejoresA, bitacoraA = buscarHiperparametros("hgb", train, nIter=4, semilla=7)
    mejoresB, bitacoraB = buscarHiperparametros("hgb", train, nIter=4, semilla=7)

    assert len(bitacoraA) == 4
    assert mejoresA == mejoresB
    assert bitacoraA["params"].tolist() == bitacoraB["params"].tolist()
    assert {f"rmse_fold_{k}" for k in range(1, config.CV_TEMPORAL_SPLITS + 1)} <= set(bitacoraA.columns)
    assert bitacoraA.loc[bitacoraA["rango"].eq(1), "params"].iloc[0] == json.dumps(mejoresA, sort_keys=True)
    assert isinstance(mejoresA["max_iter"], int)


def testCurvaValidacion(monkeypatch):
    """Una fila por valor y error de train que baja con más iteraciones."""

    train = _datosSinteticos().subconjunto("train")

    curva = curvaValidacion("hgb", train, "max_iter", (2, 50), params={"max_iter": 999})

    assert curva["valor"].tolist() == [2, 50]
    assert curva["rmse_train_media"].iloc[1] < curva["rmse_train_media"].iloc[0]


def testCompararAjuste():
    """El ajuste se usa solo si mejora por más de 1 error estándar."""

    generador = np.random.default_rng(config.SEMILLA)
    y = generador.normal(size=500)
    base = y + generador.normal(scale=0.5, size=500)

    mucho = compararAjuste(y, base, y + generador.normal(scale=0.1, size=500), nBootstrap=100)
    nada = compararAjuste(y, base, base + 0.05, nBootstrap=100)

    assert mucho["usar_ajuste"] and mucho["mejora"] > 0
    assert not nada["usar_ajuste"]


def testModelosPorAjustarEmpateFamilias():
    """Lasso y ElasticNet dentro de 1 EE y con la misma simplicidad se ajustan los dos."""

    seleccion = pd.DataFrame({
        "modelo": ["lasso", "elasticnet", "hgb"],
        "rmse": [0.130, 0.131, 0.129],
        "candidato": True,
        "dentro_1ee": [True, True, True],
        "simplicidad": [2, 2, 4],
        "seleccionado": [True, False, False]
    })

    assert modelosPorAjustar(seleccion) == ["lasso", "elasticnet"]

    seleccion["dentro_1ee"] = [True, False, True]
    assert modelosPorAjustar(seleccion) == ["lasso"]


def testErrorEstandarPorGrupos():
    """Con grupos de observaciones idénticas el EE por grupo es mayor que por juego."""

    generador = np.random.default_rng(config.SEMILLA)
    base = generador.normal(size=100)
    y = np.repeat(base, 5)                      # 100 grupos de 5 juegos iguales
    grupos = np.repeat(np.arange(100), 5)
    prediccionA = y + np.repeat(generador.normal(scale=0.5, size=100), 5)
    prediccionB = y + np.repeat(generador.normal(scale=0.3, size=100), 5)

    diferencia, eeJuego = errorEstandarDiferencia(y, prediccionA, prediccionB, nBootstrap=300)
    diferenciaG, eeGrupo = errorEstandarDiferencia(
        y, prediccionA, prediccionB, nBootstrap=300, grupos=grupos
    )

    assert diferencia == diferenciaG
    assert eeGrupo > 1.5 * eeJuego

    with pytest.raises(ValueError):
        errorEstandarDiferencia(y, prediccionA, prediccionB, nBootstrap=10, grupos=grupos[:-1])


# ===================== D-026: grupos finales =====================

from steam_exito.ajuste import gruposFinales  # noqa: E402


def _decisionGrupos():
    """Decisión sintética: se van fecha e idiomas (ΔRMSE <= 1 EE)."""

    filas = []
    for grupo in config.GRUPOS_VARIABLES:
        seVa = grupo in ("fecha", "idiomas")
        filas.append({
            "grupo": grupo,
            "delta_rmse": 0.0001 if seVa else 0.004,
            "ee_delta": 0.0005,
            "decision": "se va" if seVa else "se queda"
        })
    return pd.DataFrame(filas)


def testGruposFinalesAplicaRegla():
    """Se quedan los grupos con ΔRMSE > 1 EE, en el orden de config."""

    finales = gruposFinales(_decisionGrupos())

    assert finales == tuple(g for g in config.GRUPOS_VARIABLES if g not in ("fecha", "idiomas"))


def testGruposFinalesDiscrepancia():
    """Falla si la decisión escrita contradice la regla D-026."""

    decision = _decisionGrupos()
    decision.loc[decision["grupo"].eq("fecha"), "decision"] = "se queda"

    with pytest.raises(ValueError, match="no coincide"):
        gruposFinales(decision)


def testGruposFinalesEmpateSeVa():
    """Empate exacto (ΔRMSE == 1 EE): el grupo se va, porque la regla D-026 es <=."""

    decision = _decisionGrupos()
    esFicha = decision["grupo"].eq("ficha")
    decision.loc[esFicha, ["delta_rmse", "ee_delta", "decision"]] = [0.0005, 0.0005, "se va"]

    assert "ficha" not in gruposFinales(decision)

    decision.loc[esFicha, "decision"] = "se queda"

    with pytest.raises(ValueError, match="no coincide"):
        gruposFinales(decision)


def _conValor(columna, grupo, valor):
    """Cambia una celda de la decisión sintética (para los casos no finitos)."""

    def cambio(d):
        d = d.astype({columna: object})
        d.loc[d["grupo"].eq(grupo), columna] = valor
        return d

    return cambio


@pytest.mark.parametrize("cambio", [
    _conValor("delta_rmse", "fecha", np.nan),
    _conValor("ee_delta", "ficha", np.nan),
    _conValor("delta_rmse", "precio", np.inf),
    _conValor("ee_delta", "generos", "sin dato")
])
def testGruposFinalesRechazaNoFinitos(cambio):
    """NaN, infinito o texto en delta_rmse o ee_delta fallan, aunque la decisión diga "se va"."""

    with pytest.raises(ValueError, match="no son números finitos"):
        gruposFinales(cambio(_decisionGrupos()))


@pytest.mark.parametrize("cambio, mensaje", [
    (lambda d: d.assign(decision=d["decision"].where(d["grupo"].ne("ficha"), "no concluyente")), "no válidas"),
    (lambda d: d.loc[d["grupo"].ne("precio")], "Faltan grupos"),
    (lambda d: pd.concat([d, d.iloc[[0]]]), "repetidos"),
    (lambda d: d.drop(columns="ee_delta"), "Faltan columnas"),
    (lambda d: d.assign(delta_rmse=0.0, decision="se va"), "Ningún grupo")
])
def testGruposFinalesValidaciones(cambio, mensaje):
    """Grupos incompletos, decisiones no binarias o sin grupos fallan."""

    with pytest.raises(ValueError, match=mensaje):
        gruposFinales(cambio(_decisionGrupos()))
