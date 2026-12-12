"""S2-07 · Evaluación final en prueba (UNA sola vez) y análisis de errores.

Responsable: Alejandra. Issue #53. Revisa: Diana.

Modos (hay que elegir uno):

    python scripts/s2_07_evaluacion_final.py --verificar
        Solo corre la lista de verificación previa. NO abre la prueba.

    python scripts/s2_07_evaluacion_final.py --simulacro
        Corre todo el flujo con datos sintéticos (tablaSintetica) en una
        carpeta temporal. NO abre la prueba real ni escribe en reports/.

    python scripts/s2_07_evaluacion_final.py --ejecutar --confirmo-una-sola-vez
        Corrida real y única (mié 9 dic). Falla si la lista de verificación
        no pasa. Escribe reports/metrics/09_*.csv, reports/figures/09_*.png,
        models/09_*.joblib y reports/metrics/09_prueba_ejecutada.json.
        Opcional: --bootstrap-por-juego (respaldo de D-026 si
        grupos_desarrollador.parquet no existe; se reporta como limitación).

Reglas:
    - La marca 09_prueba_ejecutada.json se escribe ANTES de abrir la prueba
      (estado "iniciada") y se completa al final (estado "completada"). Si la
      corrida falla a medias, la marca impide repetirla: se corrige el código
      sin volver a mirar la prueba y se documenta (sprint-2-tareas, S2-07).
    - Este script y evaluacion_final.py son los únicos (con S2-08) que piden
      incluirPrueba=True (test_arquitectura.py).
"""

import argparse
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from steam_exito import config  # noqa: E402
from steam_exito import evaluacion_final as ef  # noqa: E402
from steam_exito.datos_modelo import prepararDatos  # noqa: E402

PREFIJO = "09"
NOMBRE_MARCA = f"{PREFIJO}_prueba_ejecutada.json"

# Valores SOLO para --simulacro (datos sintéticos). La corrida real usa
# config.py y falla si falta algo. No representan ninguna decisión.
SIMULACRO = {
    "PARAMS_CANDIDATO": {"modelo": "hgb", "params": {}},
    "GRUPOS_FINALES": tuple(config.GRUPOS_VARIABLES),
    "PARAMS_CLASIFICADOR": {"modelo": "hgb", "params": {}, "umbral": 0.25},
    "B1_PRUEBA_ESPERADO": {"rmse": 0.150, "sesgo": 0.067},
    "TOLERANCIA_B1": 0.002,
    "NIVEL_CONFIANZA": 0.95,
    "N_BINS_CALIBRACION": 10,
    "N_BOOTSTRAP": 200,
    "N_JUEGOS": 2000,
    "N_DESARROLLADORES": 300,
}


# ---------------------------------------------------------------------------
# Hechos del repositorio (git y archivos)
# ---------------------------------------------------------------------------

def _git(*args):
    """Corre git en la raíz del repo y devuelve (código, salida)."""

    resultado = subprocess.run(
        ["git", *args], cwd=config.ROOT_DIR, capture_output=True, text=True
    )
    return resultado.returncode, resultado.stdout.strip()


def hechosRepositorio():
    """Junta etiquetas, estado del árbol, commit y la marca de ejecución."""

    _, etiquetas = _git("tag", "--list")
    codigo, _ = _git("merge-base", "--is-ancestor", ef.ETIQUETA_CANDIDATO, "HEAD")
    _, estado = _git("status", "--porcelain")
    _, commit = _git("rev-parse", "HEAD")

    return {
        "etiquetas": etiquetas.split(),
        "candidatoEnHistoria": codigo == 0,
        "estadoGit": estado,
        "commit": commit,
        "existeMarca": (config.REPORTS_DIR / "metrics" / NOMBRE_MARCA).exists(),
    }


def constantesFaltantes():
    """Constantes de evaluacion_final.CONSTANTES_REQUERIDAS ausentes en config."""

    return [n for n in ef.CONSTANTES_REQUERIDAS if not hasattr(config, n)]


def listaVerificacion(hechos):
    """Aplica evaluacion_final.verificarPrerrequisitos con config real."""

    return ef.verificarPrerrequisitos(
        etiquetas=hechos["etiquetas"],
        candidatoEnHistoria=hechos["candidatoEnHistoria"],
        estadoGit=hechos["estadoGit"],
        existeMarca=hechos["existeMarca"],
        paramsCandidato=config.PARAMS_CANDIDATO,
        paramsClasificador=config.PARAMS_CLASIFICADOR,
        gruposFinales=config.GRUPOS_FINALES,
        constantesFaltantes=constantesFaltantes(),
    )


def rutaGrupos():
    """Ruta de grupos_desarrollador.parquet (S2-00)."""

    return config.DATA_DIR / "processed" / f"{config.NOMBRE_GRUPOS_DEV}.parquet"


def cargarGrupos(ruta):
    """Lee grupos_desarrollador.parquet como Serie app_id -> grupo_dev."""

    tabla = pd.read_parquet(ruta)
    if "app_id" in tabla.columns:
        tabla = tabla.set_index("app_id")
    if "grupo_dev" not in tabla.columns:
        raise ValueError(f"{ruta} debe tener la columna grupo_dev")
    return tabla["grupo_dev"]


# ---------------------------------------------------------------------------
# Flujo común (real y simulacro)
# ---------------------------------------------------------------------------

def evaluar(datos, parametros, grupos, carpetas):
    """Corre la evaluación completa y guarda tablas, figuras y modelos.

    parametros: PARAMS_CANDIDATO, GRUPOS_FINALES, PARAMS_CLASIFICADOR,
    COLUMNAS_EXCLUIR_FINALES, B1_PRUEBA_ESPERADO, TOLERANCIA_B1,
    NIVEL_CONFIANZA, N_BINS_CALIBRACION, N_BOOTSTRAP.
    Devuelve un resumen para la marca de ejecución.
    """

    metricsDir, figurasDir, modelosDir = carpetas
    for carpeta in carpetas:
        carpeta.mkdir(parents=True, exist_ok=True)

    # --- predicción única en prueba ---
    salida = ef.prediccionesPrueba(
        datos,
        parametros["PARAMS_CANDIDATO"],
        parametros["GRUPOS_FINALES"],
        parametros["PARAMS_CLASIFICADOR"],
        columnasExcluir=parametros["COLUMNAS_EXCLUIR_FINALES"],
    )
    _, prueba = ef.dividirFinal(datos)
    reg, cla = salida["regresion"], salida["clasificacion"]

    # --- métricas ---
    tablaReg = ef.tablaRegresionPrueba(prueba.y, reg)
    tablaCla = ef.tablaClasificacionPrueba(prueba.yBueno, cla, salida["umbrales"])
    tablaReg.to_csv(metricsDir / f"{PREFIJO}_resultados_prueba.csv", index=False)
    tablaCla.to_csv(metricsDir / f"{PREFIJO}_resultados_prueba_clasificacion.csv", index=False)

    chequeoB1 = ef.verificarB1(
        tablaReg, parametros["B1_PRUEBA_ESPERADO"], parametros["TOLERANCIA_B1"]
    )

    # --- contraste de H0 contra B2 ---
    gruposPrueba, tipoRemuestreo = ef.gruposBootstrap(prueba.y.index, grupos)
    contraste = ef.contrasteH0(
        prueba.y, reg[ef.MODELO_FINAL], reg[ef.B2], gruposPrueba,
        nBootstrap=parametros["N_BOOTSTRAP"], nivel=parametros["NIVEL_CONFIANZA"],
    )
    contraste.insert(0, "remuestreo", tipoRemuestreo)
    contraste.insert(0, "comparacion", f"{ef.MODELO_FINAL} - {ef.B2}")
    contraste.to_csv(metricsDir / f"{PREFIJO}_contraste_h0.csv", index=False)

    # --- análisis de errores (modelo final y B2) ---
    comparados = {ef.MODELO_FINAL: reg[ef.MODELO_FINAL], ef.B2: reg[ef.B2]}
    errores = {
        "cohorte": ef.erroresPorSubgrupo(
            prueba.y, comparados, ef.etiquetaTrimestre(prueba.fechas), "trimestre"),
        "genero": ef.erroresPorGenero(prueba.y, comparados, prueba.X),
        "precio": ef.erroresPorSubgrupo(
            prueba.y, comparados, ef.etiquetaPrecio(prueba.X["precio_rango"]), "precio"),
        "historial": ef.erroresPorSubgrupo(
            prueba.y, comparados, ef.etiquetaHistorial(prueba.X["dev_sin_historial"]),
            "historial"),
    }
    for nombre, tabla in errores.items():
        tabla.to_csv(metricsDir / f"{PREFIJO}_errores_por_{nombre}.csv", index=False)

    calibracion = ef.tablaCalibracion(
        prueba.y, reg[ef.MODELO_FINAL], parametros["N_BINS_CALIBRACION"])
    calibracion.to_csv(metricsDir / f"{PREFIJO}_calibracion.csv", index=False)

    # --- predicciones y modelos congelados (insumo de S2-08) ---
    pd.DataFrame({
        "app_id": prueba.y.index,
        "y_pct_pos": prueba.y.to_numpy(),
        "y_bueno": prueba.yBueno.to_numpy(),
        "pred_modelo_final": reg[ef.MODELO_FINAL],
        "pred_B2_cohorte_previa": reg[ef.B2],
        "prob_clasificador_final": cla[ef.CLASIFICADOR_FINAL],
    }).to_csv(metricsDir / f"{PREFIJO}_predicciones_prueba.csv", index=False)

    for nombre, modelo in salida["modelos"].items():
        joblib.dump(modelo, modelosDir / f"{PREFIJO}_{nombre}.joblib")

    # --- figuras ---
    figuraCalibracion(calibracion, figurasDir / f"{PREFIJO}_calibracion.png")
    figuraErrores(errores, figurasDir / f"{PREFIJO}_errores_subgrupos.png")

    return {
        "n_prueba": int(len(prueba.y)),
        "n_columnas_modelo_final": len(salida["columnas"]),
        "remuestreo_bootstrap": tipoRemuestreo,
        "chequeo_B1": chequeoB1,
        "contraste_h0": contraste.to_dict(orient="records"),
        "resultados_regresion": tablaReg.to_dict(orient="records"),
        "resultados_clasificacion": tablaCla.to_dict(orient="records"),
    }


def figuraCalibracion(calibracion, ruta):
    """Figura 9.x: predicho vs observado por deciles de la predicción."""

    fig, ax = plt.subplots(figsize=(5, 5))
    limites = [
        min(calibracion["pred_media"].min(), calibracion["obs_media"].min()),
        max(calibracion["pred_media"].max(), calibracion["obs_media"].max()),
    ]
    ax.plot(limites, limites, linestyle="--", color="grey", label="Calibración perfecta")
    ax.plot(calibracion["pred_media"], calibracion["obs_media"], marker="o", label="Modelo final")
    ax.set_xlabel("y_pct_pos predicho (media del decil)")
    ax.set_ylabel("y_pct_pos observado (media del decil)")
    ax.set_title("Calibración en prueba por deciles")
    ax.legend()
    fig.tight_layout()
    fig.savefig(ruta, dpi=150)
    plt.close(fig)


def figuraErrores(errores, ruta):
    """Figura 9.y: RMSE del modelo final y de B2 por subgrupo."""

    fig, ejes = plt.subplots(2, 2, figsize=(12, 8))
    for ax, (nombre, tabla) in zip(ejes.ravel(), errores.items()):
        if tabla.empty:
            ax.set_visible(False)
            continue
        pivote = tabla.pivot(index="subgrupo", columns="modelo", values="rmse")
        pivote.plot.bar(ax=ax)
        ax.set_title(f"RMSE en prueba por {nombre}")
        ax.set_xlabel("")
        ax.set_ylabel("RMSE")
        ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(ruta, dpi=150)
    plt.close(fig)


def _escribirMarca(ruta, contenido):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(contenido, indent=2, ensure_ascii=False, default=str),
                    encoding="utf-8")


def _imprimirResumen(resumen):
    print("\nResultados de regresión en prueba:")
    print(pd.DataFrame(resumen["resultados_regresion"]).to_string(index=False))
    print("\nResultados de clasificación en prueba:")
    print(pd.DataFrame(resumen["resultados_clasificacion"]).to_string(index=False))
    print("\nContraste de H0 contra B2 (delta < 0 = el modelo mejora):")
    print(pd.DataFrame(resumen["contraste_h0"]).to_string(index=False))
    b1 = resumen["chequeo_B1"]
    print(f"\nChequeo B1: RMSE {b1['rmse_observado']:.4f} (esperado {b1['rmse_esperado']}), "
          f"sesgo {b1['sesgo_observado']:+.4f} (esperado {b1['sesgo_esperado']:+}) "
          f"-> {'OK' if b1['coincide'] else 'NO COINCIDE: investigar antes de interpretar'}")


# ---------------------------------------------------------------------------
# Modos
# ---------------------------------------------------------------------------

def modoVerificar():
    hechos = hechosRepositorio()
    problemas = listaVerificacion(hechos)
    if not rutaGrupos().exists():
        print(f"AVISO: no existe {rutaGrupos()}. La corrida real fallará salvo que "
              "se use --bootstrap-por-juego (respaldo de D-026, limitación).")
    if problemas:
        print("La lista de verificación NO pasa:")
        for p in problemas:
            print(f"  - {p}")
        return 1
    print("Lista de verificación OK. No se abrió la prueba.")
    return 0


def modoSimulacro():
    if str(config.ROOT_DIR) not in sys.path:   # para importar tests/ desde scripts/
        sys.path.insert(0, str(config.ROOT_DIR))
    from tests.datos_sinteticos import tablaSintetica

    carpeta = Path(tempfile.mkdtemp(prefix="s2_07_simulacro_"))
    tabla, particion = tablaSintetica(n=SIMULACRO["N_JUEGOS"])
    procesados = carpeta / "data" / "processed"
    procesados.mkdir(parents=True)
    tabla.to_parquet(procesados / f"{config.NOMBRE_TABLA_MODELO}.parquet")
    particion.to_frame().to_parquet(procesados / f"{config.NOMBRE_PARTICION}.parquet")
    pd.DataFrame({
        "app_id": tabla["app_id"],
        "grupo_dev": "dev_" + (tabla["app_id"] % SIMULACRO["N_DESARROLLADORES"]).astype(str),
    }).to_parquet(procesados / f"{config.NOMBRE_GRUPOS_DEV}.parquet")

    # Solo en el simulacro: los datos se leen de la carpeta temporal
    config.DATA_DIR = carpeta / "data"

    datos = prepararDatos(incluirPrueba=True)
    parametros = dict(SIMULACRO, COLUMNAS_EXCLUIR_FINALES=())
    resumen = evaluar(
        datos, parametros, cargarGrupos(rutaGrupos()),
        (carpeta / "reports" / "metrics", carpeta / "reports" / "figures", carpeta / "models"),
    )
    _imprimirResumen(resumen)
    print("\n(Simulacro con datos sintéticos: el chequeo de B1 NO tiene por qué coincidir.)")
    print(f"Salidas del simulacro en: {carpeta}")
    return 0


def modoEjecutar(bootstrapPorJuego):
    hechos = hechosRepositorio()
    problemas = listaVerificacion(hechos)

    grupos = None
    if rutaGrupos().exists():
        grupos = cargarGrupos(rutaGrupos())
    elif not bootstrapPorJuego:
        problemas.append(
            f"No existe {rutaGrupos()}. Genera los grupos (S2-00) o usa "
            "--bootstrap-por-juego (respaldo de D-026, se reporta como limitación)."
        )

    if problemas:
        print("La lista de verificación NO pasa; no se abrió la prueba:")
        for p in problemas:
            print(f"  - {p}")
        return 1

    rutaMarca = config.REPORTS_DIR / "metrics" / NOMBRE_MARCA
    marca = {
        "tarea": "S2-07",
        "estado": "iniciada",
        "fecha_inicio_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit": hechos["commit"],
        "etiqueta_candidato": ef.ETIQUETA_CANDIDATO,
        "semilla": config.SEMILLA,
        "version_datos": config.VERSION_DATOS,
        "params_candidato": config.PARAMS_CANDIDATO,
        "grupos_finales": list(config.GRUPOS_FINALES),
        "columnas_excluir_finales": list(getattr(config, "COLUMNAS_EXCLUIR_FINALES", ())),
        "params_clasificador": config.PARAMS_CLASIFICADOR,
        "n_bootstrap": config.N_BOOTSTRAP,
        "remuestreo_solicitado": "desarrollador" if grupos is not None else "juego",
    }
    # La marca va ANTES de abrir la prueba: si algo falla, no se puede repetir.
    _escribirMarca(rutaMarca, marca)

    datos = prepararDatos(incluirPrueba=True)

    parametros = {
        "PARAMS_CANDIDATO": config.PARAMS_CANDIDATO,
        "GRUPOS_FINALES": tuple(config.GRUPOS_FINALES),
        "PARAMS_CLASIFICADOR": config.PARAMS_CLASIFICADOR,
        "COLUMNAS_EXCLUIR_FINALES": tuple(getattr(config, "COLUMNAS_EXCLUIR_FINALES", ())),
        "B1_PRUEBA_ESPERADO": config.B1_PRUEBA_ESPERADO,
        "TOLERANCIA_B1": config.TOLERANCIA_B1,
        "NIVEL_CONFIANZA": config.NIVEL_CONFIANZA,
        "N_BINS_CALIBRACION": config.N_BINS_CALIBRACION,
        "N_BOOTSTRAP": config.N_BOOTSTRAP,
    }
    resumen = evaluar(
        datos, parametros, grupos,
        (config.REPORTS_DIR / "metrics", config.REPORTS_DIR / "figures",
         config.ROOT_DIR / "models"),
    )

    marca.update({
        "estado": "completada",
        "fecha_fin_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        **resumen,
    })
    _escribirMarca(rutaMarca, marca)
    _imprimirResumen(resumen)
    print(f"\nMarca guardada en {rutaMarca}. La prueba NO se vuelve a correr.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument("--verificar", action="store_true", help="solo la lista de verificación")
    modo.add_argument("--simulacro", action="store_true", help="flujo completo con datos sintéticos")
    modo.add_argument("--ejecutar", action="store_true", help="corrida real y ÚNICA en prueba")
    parser.add_argument("--confirmo-una-sola-vez", action="store_true",
                        help="obligatorio con --ejecutar")
    parser.add_argument("--bootstrap-por-juego", action="store_true",
                        help="respaldo de D-026 si no existe grupos_desarrollador.parquet")
    args = parser.parse_args(argv)

    if args.verificar:
        return modoVerificar()
    if args.simulacro:
        return modoSimulacro()
    if not args.confirmo_una_sola_vez:
        print("--ejecutar requiere --confirmo-una-sola-vez. La prueba se abre una sola vez.")
        return 1
    return modoEjecutar(args.bootstrap_por_juego)


if __name__ == "__main__":
    sys.exit(main())
