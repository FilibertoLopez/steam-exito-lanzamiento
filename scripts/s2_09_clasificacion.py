"""Clasificación de y_bueno en validación (S2-09).

Responsable: Alejandra. Issue #55.

Entrena con train, evalúa en train y validación (nunca en prueba), elige
el clasificador por AUC con la regla de 1 error estándar, hace el ajuste
reducido (config.N_ITER_BUSQUEDA_CLASIF) y propone PARAMS_CLASIFICADOR.

Uso (desde la raíz del repositorio):
    python scripts/s2_09_clasificacion.py

Genera:
    reports/metrics/06d_clasificacion_validacion.csv   (contrato de clasificación)
    reports/metrics/06d_clasificacion_diagnostico.csv  (F1, EE del AUC, supera_baselines, tiempos)
    reports/metrics/06d_busqueda_clasificador.csv      (bitácora completa de la búsqueda)
    reports/metrics/06d_params_clasificador.json       (propuesta para config.PARAMS_CLASIFICADOR)
    reports/figures/06d_curvas_roc.png
    reports/figures/06d_curvas_pr.png
"""

import json
from time import perf_counter

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve, roc_curve

from steam_exito import config
from steam_exito.baselines import baselineCohortePrevia, baselineMediaTrain
from steam_exito.datos_modelo import prepararDatos
from steam_exito.modelos_clasificacion import (
    COLUMNAS_RESULTADOS,
    confirmarAjuste,
    construirClasificador,
    constructoresDisponibles,
    elegirClasificador,
    errorEstandarAuc,
    evaluarClasificador,
    buscarHiperparametrosClasif,
    metricasConF1,
    umbralValidacion,
)

RUTA_METRICAS = config.REPORTS_DIR / "metrics"
RUTA_FIGURAS = config.REPORTS_DIR / "figures"


def evaluarBaselines(datos, train, valid):
    """Baselines de S2-01: prevalencia constante y cohorte previa (D-023)."""

    probabilidades = {
        "prevalencia_constante": {
            "train": baselineMediaTrain(train.yBueno, len(train.X)),
            "valid": baselineMediaTrain(train.yBueno, len(valid.X)),
        },
        "prevalencia_cohorte_previa": {
            "train": None,
            "valid": baselineCohortePrevia(datos, conjunto="valid", clasificacion=True),
        },
    }

    filas = []
    for nombre, prob in probabilidades.items():
        umbral = umbralValidacion(valid.yBueno, prob["valid"], valid.conjunto)
        for conjunto, sub in (("train", train), ("valid", valid)):
            if prob[conjunto] is None:
                filas.append({"modelo": nombre, "conjunto": conjunto,
                              "prevalencia": float(sub.yBueno.mean())})
            else:
                filas.append({"modelo": nombre, "conjunto": conjunto,
                              **metricasConF1(sub.yBueno, prob[conjunto], umbral)})

    return filas, {n: p["valid"] for n, p in probabilidades.items()}


def graficarCurvas(yValid, probabilidades, umbrales, probBaselines):
    """Guarda las curvas ROC y precisión-recall de validación.

    Los baselines solo van en la ROC: en la curva precisión-recall una
    probabilidad (casi) constante no traza una curva útil, y su
    referencia es la línea de prevalencia.
    """

    RUTA_FIGURAS.mkdir(parents=True, exist_ok=True)
    prevalencia = float(np.mean(yValid))

    figura, eje = plt.subplots(figsize=(6.5, 6))
    for nombre, p in {**probBaselines, **probabilidades}.items():
        fpr, tpr, _ = roc_curve(yValid, p)
        eje.plot(fpr, tpr, label=nombre, ls=":" if nombre in probBaselines else "-")
    eje.plot([0, 1], [0, 1], "--", color="grey", label="azar (AUC 0.5)")
    eje.set_title("Figura 06d.1. Curvas ROC en validación (y_bueno)")
    eje.set_xlabel("Tasa de falsos positivos")
    eje.set_ylabel("Tasa de verdaderos positivos (recall)")
    eje.grid(alpha=0.3)
    eje.legend(loc="lower right")
    figura.tight_layout()
    figura.savefig(RUTA_FIGURAS / "06d_curvas_roc.png", dpi=150, bbox_inches="tight")
    plt.close(figura)

    figura, eje = plt.subplots(figsize=(6.5, 6))
    for nombre, p in probabilidades.items():
        precision, recall, _ = precision_recall_curve(yValid, p)
        linea, = eje.plot(recall, precision, label=nombre)
        if nombre in umbrales:
            yhat = p >= umbrales[nombre]
            eje.scatter(yhat[yValid == 1].mean(), yValid[yhat].mean(),
                        color=linea.get_color(), zorder=3)
    eje.axhline(prevalencia, ls="--", color="grey",
                label=f"baseline: prevalencia ({prevalencia:.3f})")
    eje.set_title("Figura 06d.2. Precisión–recall en validación (punto = umbral F1)")
    eje.set_xlabel("Recall")
    eje.set_ylabel("Precisión")
    eje.grid(alpha=0.3)
    eje.legend(loc="upper right")
    figura.tight_layout()
    figura.savefig(RUTA_FIGURAS / "06d_curvas_pr.png", dpi=150, bbox_inches="tight")
    plt.close(figura)


def main():
    """Ejecuta S2-09 de principio a fin, sin tocar la prueba."""

    datos = prepararDatos(incluirPrueba=False)
    if datos.conjunto.eq("test").any():
        raise ValueError("No se permite utilizar prueba")

    train = datos.subconjunto("train")
    valid = datos.subconjunto("valid")
    print(f"train: {len(train.X)} · valid: {len(valid.X)} · predictores: {train.X.shape[1]}")

    constructores = constructoresDisponibles()
    if "logistica" not in constructores:
        print("AVISO: modelos_lineales.construirLogistica no está en main (PR #79); "
              "la logística queda fuera de esta corrida.")

    # 1. Baselines
    filas, probValid = evaluarBaselines(datos, train, valid)
    aucBaselines = [f["auc"] for f in filas if f["conjunto"] == "valid"]

    # 2. Modelos con parámetros base (ajuste solo con train)
    tiempos, umbrales, probModelos = {}, {}, {}
    for nombre in constructores:
        print(f"Entrenando {nombre}...")
        inicio = perf_counter()
        filasModelo, pValid = evaluarClasificador(
            nombre, construirClasificador(nombre), train, valid)
        tiempos[nombre] = perf_counter() - inicio
        filas.extend(filasModelo)
        probModelos[nombre] = pValid
        umbrales[nombre] = filasModelo[0]["umbral"]

    # 3. Elección: mayor AUC en validación, empate a 1 EE -> el más simple
    tablaAuc = errorEstandarAuc(valid.yBueno, probModelos, config.N_BOOTSTRAP_ABLACION)
    elegido = elegirClasificador(tablaAuc, aucBaselines)
    print("\nAUC de validación con error estándar:\n", tablaAuc.round(4).to_string())
    print(f"Clasificador elegido: {elegido}")

    # 4. Ajuste reducido del elegido (CV temporal solo en train)
    print(f"\nBúsqueda aleatoria ({config.N_ITER_BUSQUEDA_CLASIF} iteraciones) de {elegido}...")
    mejores, bitacora = buscarHiperparametrosClasif(
        elegido, train, config.N_ITER_BUSQUEDA_CLASIF)
    nombreAjustado = f"{elegido}_ajustado"
    inicio = perf_counter()
    filasAjuste, pAjustado = evaluarClasificador(
        nombreAjustado, construirClasificador(elegido, **mejores), train, valid)
    tiempos[nombreAjustado] = perf_counter() - inicio
    filas.extend(filasAjuste)
    probModelos[nombreAjustado] = pAjustado
    umbrales[nombreAjustado] = filasAjuste[0]["umbral"]

    comparacion = errorEstandarAuc(
        valid.yBueno, {elegido: probModelos[elegido], nombreAjustado: pAjustado},
        config.N_BOOTSTRAP_ABLACION)
    eeDif = comparacion["ee_dif"].max()
    usarAjuste = confirmarAjuste(comparacion.loc[elegido, "auc"],
                                 comparacion.loc[nombreAjustado, "auc"], eeDif)
    final = nombreAjustado if usarAjuste else elegido
    paramsFinales = mejores if usarAjuste else {}

    # 5. Tablas
    tabla = pd.DataFrame(filas)
    diagnostico = tabla.copy()
    referencia = max(aucBaselines)
    esValid = diagnostico["conjunto"].eq("valid")
    diagnostico["supera_baselines"] = pd.NA
    diagnostico.loc[esValid, "supera_baselines"] = diagnostico.loc[esValid, "auc"] > referencia
    eeTodos = errorEstandarAuc(valid.yBueno, probModelos, config.N_BOOTSTRAP_ABLACION)
    diagnostico["ee_auc"] = diagnostico["modelo"].map(eeTodos["ee_auc"]).where(esValid)
    diagnostico["tiempo_ajuste_seg"] = diagnostico["modelo"].map(tiempos)
    aucTrain = diagnostico.loc[~esValid].set_index("modelo")["auc"]
    diagnostico["brecha_auc_train_valid"] = (
        diagnostico["modelo"].map(aucTrain) - diagnostico["auc"]).where(esValid)
    diagnostico["elegido"] = diagnostico["modelo"].eq(final)

    RUTA_METRICAS.mkdir(parents=True, exist_ok=True)
    tabla[list(COLUMNAS_RESULTADOS)].to_csv(
        RUTA_METRICAS / "06d_clasificacion_validacion.csv", index=False)
    diagnostico.to_csv(RUTA_METRICAS / "06d_clasificacion_diagnostico.csv", index=False)
    bitacora.to_csv(RUTA_METRICAS / "06d_busqueda_clasificador.csv", index=False)

    propuesta = {
        "modelo": elegido,
        "params": paramsFinales,
        "umbral": float(umbrales[final]),
        "auc_valid": float(eeTodos.loc[final, "auc"]),
        "ee_auc_valid": float(eeTodos.loc[final, "ee_auc"]),
        "ajuste_aceptado": bool(usarAjuste),
        "logistica_evaluada": "logistica" in constructores,
    }
    with open(RUTA_METRICAS / "06d_params_clasificador.json", "w", encoding="utf-8") as f:
        json.dump(propuesta, f, ensure_ascii=False, indent=2)

    graficarCurvas(valid.yBueno.to_numpy(dtype=int),
                   probModelos, umbrales, probValid)

    print("\nResultados (validación):")
    print(diagnostico.loc[esValid].drop(columns="conjunto").round(4).to_string(index=False))
    print("\nPropuesta para config.PARAMS_CLASIFICADOR:")
    print({k: propuesta[k] for k in ("modelo", "params", "umbral")})


if __name__ == "__main__":
    main()
