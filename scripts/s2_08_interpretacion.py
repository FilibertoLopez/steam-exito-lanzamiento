"""S2-08 (#54): interpretación reproducible sin reajustar el modelo final.

python scripts/s2_08_interpretacion.py --simulacro
python scripts/s2_08_interpretacion.py --ejecutar

El simulacro solo usa datos sintéticos y una carpeta temporal. La corrida
real comprueba la marca, los grupos y las predicciones congeladas de S2-07.
Solo escribe resultados 08; no altera los modelos ni los resultados 09.
"""

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from steam_exito import config
from steam_exito.datos_modelo import prepararDatos, columnasPredictoras
from steam_exito.evaluacion_final import columnasFinales
from steam_exito.interpretacion import importanciaPermutacion, dependenciaParcial, contrasteHipotesis
from steam_exito.metricas import rmse


def sha256(ruta):
    """Calcula la huella del archivo sin modificarlo."""
    with ruta.open("rb") as archivo:
        return hashlib.file_digest(archivo, "sha256").hexdigest()


def verificarMarca(marca):
    """Comprueba que la configuración sigue siendo la de la corrida única."""
    esperado = {
        "tarea": "S2-07", "estado": "completada", "etiqueta_candidato": "candidato-v1",
        "semilla": config.SEMILLA, "version_datos": config.VERSION_DATOS,
        "params_candidato": config.PARAMS_CANDIDATO,
        "grupos_finales": list(config.GRUPOS_FINALES),
        "columnas_excluir_finales": list(getattr(config, "COLUMNAS_EXCLUIR_FINALES", ())),
        "params_clasificador": config.PARAMS_CLASIFICADOR,
    }
    for clave, valor in esperado.items():
        if marca.get(clave) != valor:
            raise ValueError(f"La marca no coincide con la configuración: {clave}")


def verificarPredicciones(modelo, clasificador, prueba, columnas, guardadas, marca, p):
    """Verifica identidad de filas, objetivos, esquema y predicciones de S2-07."""
    if len(prueba.X) != marca["n_prueba"] or len(columnas) != marca["n_columnas_modelo_final"]:
        raise ValueError("Tamaño de prueba o número de predictores distinto de S2-07")
    for estimador, nombres in ((modelo, columnas), (clasificador, list(prueba.X.columns))):
        if list(estimador.feature_names_in_) != list(nombres):
            raise ValueError("Orden o nombres de predictores distintos del modelo guardado")
    guardadas = guardadas.set_index("app_id", verify_integrity=True)
    if set(guardadas.index) != set(prueba.X.index):
        raise ValueError("Los app_id de prueba no coinciden con S2-07")
    guardadas = guardadas.loc[prueba.X.index]
    np.testing.assert_allclose(prueba.y, guardadas["y_pct_pos"], rtol=0, atol=p["pred_atol"])
    np.testing.assert_array_equal(prueba.yBueno, guardadas["y_bueno"])
    pred = modelo.predict(prueba.X[columnas])
    from steam_exito.modelos_clasificacion import probabilidadPositiva
    prob = probabilidadPositiva(clasificador, prueba.X)
    for actual, nombre in ((pred, "pred_modelo_final"), (prob, "prob_clasificador_final")):
        np.testing.assert_allclose(actual, guardadas[nombre], rtol=p["pred_rtol"], atol=p["pred_atol"])
    oficial = next(f["rmse"] for f in marca["resultados_regresion"] if f["modelo"] == "modelo_final")
    np.testing.assert_allclose(rmse(prueba.y, pred), oficial, rtol=p["pred_rtol"], atol=p["pred_atol"])
    return {"n_prueba": len(pred), "n_predictores": len(columnas),
            "rmse_base": rmse(prueba.y, pred),
            "max_diferencia_pred": float(np.max(np.abs(pred - guardadas["pred_modelo_final"]))),
            "max_diferencia_prob": float(np.max(np.abs(prob - guardadas["prob_clasificador_final"])))}


def bloquesInterpretacion(X):
    """Devuelve los grupos finales y los subbloques de géneros y marketing."""
    grupos = {g: tuple(columnasPredictoras(X, grupos=(g,))) for g in config.GRUPOS_FINALES}
    subgrupos = {
        "generos_juego": tuple(f"gen_{g.replace(' ', '_')}" for g in config.GENEROS_JUEGO),
        "marketing": tuple("gen_mkt_" + "".join(e.split()) for e in config.ETIQUETAS_MARKETING),
    }
    return grupos, {g: tuple(c for c in cols if c in X.columns) for g, cols in subgrupos.items()
                    if any(c in X.columns for c in cols)}


def curvasYAnclas(modelo, X, p):
    """PDP sobre validación y anclas con soporte; devuelve tablas y contrastes."""
    partes, filas, anclas = [], [], {}
    minimo = p["min_soporte_ancla"]

    def curva(columna, datos, valores):
        if columna not in datos or datos.empty or not len(valores):
            return None
        tabla = dependenciaParcial(modelo, datos, columna, np.unique(valores))
        partes.append(tabla)
        return dict(zip(tabla.valor, tabla.pred_media))

    def registrar(nombre, columna, valor, soporte, pred):
        resultado = float(pred) if pred is not None and soporte >= minimo else None
        anclas[nombre] = resultado
        filas.append({"ancla": nombre, "variable": columna, "valor": valor,
                      "n_soporte": soporte, "pred_media_o_contraste": resultado,
                      "soporte_suficiente": resultado is not None})

    # usar las escalas originales para comprobar soporte en precio
    if "precio_log" in X:
        columna = "precio_log"
        datos = X.loc[X[columna].notna() & ~X["precio_sin_dato"].astype(bool)] if "precio_sin_dato" in X else X.loc[X[columna].notna()]
        serie = datos[columna]
        if not serie.empty:
            precios = np.expm1(serie)
            anchors = p["precio_anclas_usd"]
            valores = {k: np.log1p(v) for k, v in anchors.items()}
            soporte = {k: int((precios.eq(0) if v == 0 else (precios.gt(0) & (precios-v).abs().le(p["precio_vecindad_usd"]))).sum()) for k,v in anchors.items()}
            a, b = serie.quantile(list(p["pdp_cuantiles"]))
            rejilla = np.unique([*np.linspace(a, b, p["pdp_puntos"]), *[v for k,v in valores.items() if soporte[k] >= minimo and serie.min() <= v <= serie.max()]])
            pred = curva(columna, datos, rejilla) or {}
            for k, v in valores.items():
                registrar(k, columna, v, soporte[k], pred.get(v))

    # las variables de conteo se evalúan únicamente en valores observados
    for columna in ("idi_n_idiomas", "gen_n_generos"):
        if columna not in X:
            continue
        datos = X.loc[X[columna].notna()]
        if datos.empty:
            continue
        conteos = datos[columna].value_counts()
        valores = conteos[conteos >= minimo].index.to_numpy(dtype=float)
        pred = curva(columna, datos, valores) or {}
        if columna == "idi_n_idiomas":
            for k, v in p["idiomas_anclas"].items():
                registrar(k, columna, v, int(conteos.get(v, 0)), pred.get(v))

    # no imponer un historial ficticio a juegos sin historial
    columna = "dev_pct_pos_previo"
    if columna in X:
        datos = X.loc[X[columna].notna()]
        if "dev_sin_historial" in datos:
            datos = datos.loc[~datos["dev_sin_historial"].astype(bool)]
        if len(datos) >= config.MIN_JUEGOS_SUBGRUPO:
            serie = datos[columna]
            q1, q3 = serie.quantile(list(p["historial_cuantiles"]))
            a, b = serie.quantile(list(p["pdp_cuantiles"]))
            pred = curva(columna, datos, np.unique([*np.linspace(a,b,p["pdp_puntos"]),q1,q3])) or {}
            for k, v in (("historial_q25", q1), ("historial_q75", q3)):
                registrar(k, columna, v, len(datos), pred.get(v) if q1 < q3 else None)

    for nombre, columna in p["contrastes_binarios"].items():
        if columna not in X:
            registrar(nombre, columna, "1-0", 0, None)
            continue
        datos = X.loc[X[columna].isin([0, 1])]
        soporte = min(int(datos[columna].eq(v).sum()) for v in (0, 1))
        pred = curva(columna, datos, [0, 1]) if soporte >= minimo else None
        registrar(nombre, columna, "1-0", soporte, pred[1] - pred[0] if pred else None)
    if not partes:
        raise ValueError("No se pudieron calcular curvas de dependencia parcial")
    return pd.concat(partes, ignore_index=True), pd.DataFrame(filas), anclas


def evidenciaComplementaria(metrics, lasso, p):
    """Resume evidencia anterior sin recalcular ablaciones ni ajustar Lasso."""
    grupos = pd.read_csv(metrics / "07_grupos_finales.csv").set_index("grupo")
    ficha = grupos.loc["ficha"]
    historia = pd.read_csv(metrics / "05_ablacion_historial.csv")
    cv = pd.read_csv(metrics / "05_agrupada_vs_aleatoria.csv")
    evidencia = {"H1": "Ablación de historial y CV agrupada de S2-06: " + historia.to_json(orient="records", force_ascii=False) + "; CV: " + cv.to_json(orient="records", force_ascii=False),
                 "H6": f"Ablación de ficha en validación: ΔRMSE={ficha.delta_rmse:.9g}; EE={ficha.ee_delta:.9g}; no aísla plataformas."}
    mapa = {"H1": ("desarrollador", "publisher"), "H2": ("generos",), "H3": ("precio",), "H4": ("idiomas",), "H5": ("categorias",)}
    for h, gs in mapa.items():
        parte = lasso.loc[lasso.grupo.isin(gs), ["variable", "coef_lasso"]].copy()
        parte = parte.loc[parte.coef_lasso.abs().sort_values(ascending=False).index].head(3)
        evidencia[h] = (evidencia.get(h, "") + " Lasso S2-02 (mayores |coef| del bloque): " + parte.to_json(orient="records", force_ascii=False)).strip()
    plataforma = lasso.loc[lasso.variable.isin(p["columnas_plataforma"]), ["variable", "coef_lasso"]]
    evidencia["H6"] += " Lasso S2-02: " + plataforma.to_json(orient="records", force_ascii=False)
    return evidencia


def figuraImportancia(tabla, ruta, titulo, limite=None):
    """Gráfica de ΔRMSE con IC t entre permutaciones."""
    t = tabla.head(limite).iloc[::-1] if limite else tabla.iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, max(4, len(t)*0.35)))
    error = np.vstack([t.delta_rmse-t.ic_inf, t.ic_sup-t.delta_rmse])
    ax.errorbar(t.delta_rmse, t.variable, xerr=error, fmt="o", capsize=3)
    ax.axvline(0, color="grey", linestyle="--")
    ax.set(xlabel="Incremento de RMSE (IC entre permutaciones)", title=titulo)
    fig.tight_layout(); fig.savefig(ruta, dpi=150); plt.close(fig)


def figuraCurvas(tabla, ruta):
    """Cuatro curvas principales de dependencia parcial en validación."""
    fig, ejes = plt.subplots(2, 2, figsize=(12, 8))
    for ax, c in zip(ejes.ravel(), ("precio_log", "idi_n_idiomas", "gen_n_generos", "dev_pct_pos_previo")):
        parte = tabla.loc[tabla.variable.eq(c)].sort_values("valor")
        ax.plot(parte.valor, parte.pred_media, marker=".")
        ax.set(xlabel=c, ylabel="Predicción media", title=c)
    fig.tight_layout(); fig.savefig(ruta, dpi=150); plt.close(fig)


def interpretar(modelo, prueba, valid, y, metrics, figuras, p, lasso=None, evidencia=None):
    """Genera únicamente salidas 08 a partir de un modelo ajustado."""
    grupos, subgrupos = bloquesInterpretacion(prueba)
    individual = importanciaPermutacion(modelo, prueba, y)
    agrupada = importanciaPermutacion(modelo, prueba, y, grupos=grupos)
    sub = importanciaPermutacion(modelo, prueba, y, grupos=subgrupos)
    curvas, soporte, anclas = curvasYAnclas(modelo, valid, p)
    contraste = contrasteHipotesis(agrupada, sub, anclas, evidencia)
    tablas = {"importancia_permutacion": individual, "importancia_grupos": agrupada,
              "importancia_subgrupos": sub, "dependencia_parcial": curvas,
              "anclas": soporte, "contraste_hipotesis": contraste}
    if lasso is not None:
        tablas["lasso_coeficientes"] = lasso
    for carpeta in (metrics, figuras):
        carpeta.mkdir(parents=True, exist_ok=True)
    for nombre, tabla in tablas.items():
        tabla.to_csv(metrics / f"08_{nombre}.csv", index=False)
    figuraImportancia(individual, figuras / "08_importancia_permutacion.png", "Importancia individual en prueba", p["top_figura"])
    figuraImportancia(agrupada, figuras / "08_importancia_grupos.png", "Importancia agrupada en prueba")
    figuraCurvas(curvas, figuras / "08_dependencia_parcial.png")
    print(agrupada.to_string(index=False))
    print(contraste[["id", "estado"]].to_string(index=False))
    return tablas


def modoSimulacro(p):
    """Ensaya todo el cálculo con juegos sintéticos, sin abrir la prueba real."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    sys.path.insert(0, str(config.ROOT_DIR))
    from tests.datos_sinteticos import tablaSintetica
    tabla, particion = tablaSintetica(n=p["simulacro_n"])
    tabla = tabla.set_index("app_id")
    X = tabla[columnasFinales(tabla, config.GRUPOS_FINALES)]
    y = tabla[config.OBJETIVO_PRINCIPAL]
    train, valid, prueba = (particion.reindex(X.index).eq(n) for n in ("train", "valid", "test"))
    modelo = HistGradientBoostingRegressor(random_state=config.SEMILLA, **config.PARAMS_BASE["hgb"]).fit(X.loc[train | valid], y.loc[train | valid])
    ruta = Path(tempfile.mkdtemp(prefix="s2_08_simulacro_"))
    interpretar(modelo, X.loc[prueba], X.loc[valid], y.loc[prueba], ruta / "metrics", ruta / "figures", p)
    print(f"Simulacro sintético: {ruta}")


def modoEjecutar(p):
    """Interpreta el modelo recibido; no llama a fit ni a S2-07."""
    metrics, figuras = config.REPORTS_DIR / "metrics", config.REPORTS_DIR / "figures"
    marca = json.loads((metrics / "09_prueba_ejecutada.json").read_text(encoding="utf-8"))
    verificarMarca(marca)
    rutas = {n: config.ROOT_DIR / "models" / f"09_{n}.joblib" for n in ("modelo_final", "clasificador_final")}
    huellas = {n: sha256(r) for n,r in rutas.items()}
    modelo, clasificador = (joblib.load(rutas[n]) for n in rutas)
    lasso = pd.read_csv(metrics / "06b_lasso_coeficientes.csv")
    evidencia = evidenciaComplementaria(metrics, lasso, p)
    datos = prepararDatos(incluirPrueba=True)
    prueba, valid = datos.subconjunto("test"), datos.subconjunto("valid")
    columnas = columnasFinales(datos.X, config.GRUPOS_FINALES, marca["columnas_excluir_finales"])
    verificacion = verificarPredicciones(modelo, clasificador, prueba, columnas,
        pd.read_csv(metrics / "09_predicciones_prueba.csv"), marca, p)
    print("Verificación de S2-07:", verificacion, flush=True)
    interpretar(modelo, prueba.X[columnas], valid.X[columnas], prueba.y, metrics, figuras, p, lasso, evidencia)
    if huellas != {n: sha256(r) for n,r in rutas.items()}:
        raise ValueError("Los archivos de modelos se modificaron durante la interpretación")
    (metrics / "08_verificacion_modelo.json").write_text(json.dumps({**verificacion, "sha256": huellas,
        "commit_s2_07": marca["commit"], "parametros_interpretacion": p}, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument("--simulacro", action="store_true")
    modo.add_argument("--ejecutar", action="store_true")
    args = parser.parse_args()
    if not hasattr(config, "INTERPRETACION"):
        parser.error("Falta config.INTERPRETACION; incorporar los parámetros acordados antes de continuar")
    if args.simulacro:
        modoSimulacro(config.INTERPRETACION)
    else:
        modoEjecutar(config.INTERPRETACION)


if __name__ == "__main__":
    main()
