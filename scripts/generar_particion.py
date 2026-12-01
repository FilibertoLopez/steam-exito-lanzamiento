"""Genera la tabla de conteos y fechas de corte de la partición temporal (S1-13)."""
from pathlib import Path
import sys

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))

from steam_exito import carga, config
from steam_exito.variables_generos import quitarNoJuegos
from steam_exito.limpieza_basica import (
    convertirTipos,
    limpiarFechas,
    limpiarPrecios,
    marcarSinDato,
)
from steam_exito.evaluacion import fechasDeCorte, particionTemporal
from steam_exito.muestra import construirObjetivo, filtrarMuestra


def main():
    df = carga.cargarSlim()
    carga.verificarVersion(df)
    df = convertirTipos(df)
    df = limpiarFechas(df)
    df = limpiarPrecios(df)
    df = marcarSinDato(df)
    df = quitarNoJuegos(df)

    objetivo = construirObjetivo(df)
    df = df.set_index("app_id").join(objetivo).reset_index()
    muestra = filtrarMuestra(df)
    particion = particionTemporal(muestra)
    corteTrain, corteValid = fechasDeCorte(muestra)

    tablaParticion = muestra.set_index("app_id").join(particion).reset_index()
    total = len(muestra)
    filas = []
    for conjunto in ("train", "valid", "test"):
        grupo = tablaParticion.loc[tablaParticion["conjunto"] == conjunto]
        filas.append({
            "corte_train": "" if pd.isna(corteTrain) else corteTrain.date().isoformat(),
            "corte_valid": "" if pd.isna(corteValid) else corteValid.date().isoformat(),
            "conjunto": conjunto,
            "n_juegos": len(grupo),
            "fecha_min": "" if grupo.empty else grupo["release_date"].min().date().isoformat(),
            "fecha_max": "" if grupo.empty else grupo["release_date"].max().date().isoformat(),
            "pct_total": len(grupo) / total * 100 if total else float("nan"),
        })

    resultado = pd.DataFrame(filas)
    rutaCsv = config.REPORTS_DIR / "metrics" / "03_particion_cortes.csv"
    rutaCsv.parent.mkdir(parents=True, exist_ok=True)
    resultado.to_csv(rutaCsv, index=False, encoding="utf-8", float_format="%.6f")

    print(resultado.to_string(index=False))
    print(f"CSV: {rutaCsv}")


if __name__ == "__main__":
    main()
