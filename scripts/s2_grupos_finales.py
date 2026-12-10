"""Fija config.GRUPOS_FINALES a partir de la ablación de S2-05 y S2-06 (D-026).

Responsable: Filiberto (dueño de config.py).
Issues: S2-05 (#51) y S2-06 (#52).

Uso, desde la raíz del repositorio y después de correr
scripts/s2_05_ablacion.py y scripts/s2_06_historial.py (Diana):

    python scripts/s2_grupos_finales.py

Lee reports/metrics/05_decision_grupos.csv (una fila por grupo de
config.GRUPOS_VARIABLES con grupo, delta_rmse, ee_delta y decision),
recalcula la regla D-026 con ajuste.gruposFinales (falla si la decisión
escrita no coincide con la regla o si algún grupo quedó "no concluyente")
y compara el resultado con config.GRUPOS_FINALES.

Archivo generado:
    reports/metrics/07_grupos_finales.csv
"""

import sys

import pandas as pd

from steam_exito import config
from steam_exito.ajuste import gruposFinales


def main():
    """Aplica D-026, guarda 07_grupos_finales.csv y compara con config."""

    rutaMetricas = config.REPORTS_DIR / "metrics"
    ruta = rutaMetricas / "05_decision_grupos.csv"

    if not ruta.exists():
        raise FileNotFoundError(f"No existe {ruta.name}; corre s2_05_ablacion.py y s2_06_historial.py")

    decision = pd.read_csv(ruta)
    finales = gruposFinales(decision)

    tabla = pd.DataFrame({
        "grupo": list(config.GRUPOS_VARIABLES),
        "prefijos": [" ".join(config.GRUPOS_VARIABLES[g]) for g in config.GRUPOS_VARIABLES],
        "se_queda": [g in finales for g in config.GRUPOS_VARIABLES]
    }).merge(
        decision[["grupo", "delta_rmse", "ee_delta", "decision"]], on="grupo", how="left"
    )

    tabla.to_csv(rutaMetricas / "07_grupos_finales.csv", index=False)

    print(tabla.to_string(index=False))
    print(f"\nGRUPOS_FINALES = {finales!r}")

    if config.GRUPOS_FINALES is None:
        print("config.GRUPOS_FINALES todavía es None: pega la línea de arriba en config.py")
        return 1

    if tuple(config.GRUPOS_FINALES) != finales:
        print(f"config.GRUPOS_FINALES = {config.GRUPOS_FINALES!r} NO coincide con la decisión")
        return 1

    print("config.GRUPOS_FINALES coincide con la decisión de la ablación")
    return 0


if __name__ == "__main__":
    sys.exit(main())
