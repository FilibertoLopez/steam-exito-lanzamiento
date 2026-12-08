---
titulo: Evaluación e interpretación
estado: borrador
notebook: notebooks/09_evaluacion_final.ipynb
script: scripts/s2_07_evaluacion_final.py
responsable: Alejandra (S2-07, issue #53)
---

# Evaluación e interpretación

> **Borrador escrito antes de la corrida.** Las cifras se llenan el miércoles 9 de diciembre, **copiadas tal cual** de los archivos `reports/metrics/09_*.csv` que deja la corrida única. Cada `[PENDIENTE: …]` indica de qué archivo y columna sale la cifra. El texto de método no cambia con los resultados.

## Protocolo de la evaluación final

La partición de prueba (4,299 juegos lanzados del 2023-08-03 al 2024-12-31; decisión 0003) se abrió **una sola vez** con el modelo ya congelado (D-024). El script `scripts/s2_07_evaluacion_final.py` no corre si falla alguna condición de la lista de verificación previa: la etiqueta `candidato-v1`, `PARAMS_CANDIDATO`, `GRUPOS_FINALES` y `PARAMS_CLASIFICADOR` deben existir en `config.py`, el árbol de git debe estar limpio y no debe existir `reports/metrics/09_prueba_ejecutada.json`. Esa marca se escribe **antes** de cargar la prueba y guarda la fecha, el *hash* del commit, la semilla (`config.SEMILLA`) y los parámetros congelados. Así, la corrida no puede repetirse aunque falle a medias.

1. **Modelo final (D-025).** El candidato `[PENDIENTE: PARAMS_CANDIDATO["modelo"] y params]`, con los grupos de variables de `GRUPOS_FINALES` `[PENDIENTE]` (regla de ablación D-026), se reajustó con train ∪ validación (24,409 juegos) y predijo la prueba una vez.
2. **Baselines.**
   - **B1** es la media de `y_pct_pos` en train, como en la decisión 0003. `B1_media_train_valid` (media de train ∪ validación) se reporta solo como referencia.
   - **B2** es la media de la cohorte del año anterior con train ∪ validación (D-023).
   - **B3** es una regresión lineal (OLS) con todas las variables, reajustada con train ∪ validación.
3. **Clasificador (`y_bueno`).** `[PENDIENTE: PARAMS_CLASIFICADOR["modelo"]]` se reajustó con train ∪ validación. Usa el **umbral fijo elegido en validación**, `[PENDIENTE: umbral]` (D-025, D-028), que no se vuelve a elegir. Los baselines son la prevalencia constante (AUC 0.5) y la prevalencia de la cohorte previa.
4. **Contraste de H0 (§4.6 de docs/01).** Δ = RMSE(modelo) − RMSE(B2), y lo mismo con el MAE. El IC al 95 % se calcula por *bootstrap* de percentiles con `N_BOOTSTRAP` = 1,000 remuestras **por desarrollador**: se remuestrean desarrolladores con reemplazo y entran todos sus juegos, con las mismas remuestras para ambos modelos. **La regla se fijó de antemano: se rechaza H0 si el IC de ΔRMSE no incluye 0.**

## Desempeño en prueba

**Tabla 8.1.** Regresión de `y_pct_pos` en prueba (fuente: `09_resultados_prueba.csv`).

| Modelo | RMSE | MAE | Sesgo (y − ŷ) |
| --- | --- | --- | --- |
| Modelo final | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| B1 · media de train | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| B2 · cohorte previa | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| B3 · OLS | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |

Comprobación de B1: la decisión 0003 anticipa un RMSE ≈ 0.150 y un sesgo ≈ +0.067. Resultado: `[PENDIENTE: chequeo_B1 en 09_prueba_ejecutada.json]`.

**Tabla 8.2.** Clasificación de `y_bueno` en prueba con el umbral de validación (fuente: `09_resultados_prueba_clasificacion.csv`).

| Modelo | AUC | Precisión | Recall | Umbral | Prevalencia |
| --- | --- | --- | --- | --- | --- |
| Clasificador final | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| Prevalencia constante | [PENDIENTE] | | | | |
| Prevalencia de la cohorte previa | [PENDIENTE] | | | | |

**Tabla 8.3.** Contraste de H0 contra B2 (fuente: `09_contraste_h0.csv`).

| Métrica | Modelo | B2 | Δ | IC 95 % | ¿Se rechaza H0? |
| --- | --- | --- | --- | --- | --- |
| RMSE | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] |
| MAE | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | [PENDIENTE] | (descriptivo) |

[PENDIENTE: una o dos frases con la conclusión. Si el modelo **no** supera a B2 de forma significativa, no se vuelve a ajustar: ese es el resultado y se redacta como tal (sprint-2-tareas, S2-07).]

## Importancia de variables

Ver la sección de S2-08 (Luis, `docs/08b`), que usa el modelo y las predicciones congeladas de esta corrida (`09_predicciones_prueba.csv` y `models/09_modelo_final.joblib`).

## Análisis de errores

Se reportan el RMSE, el MAE y el sesgo del modelo final y de B2 por subgrupo. Los subgrupos con menos de `MIN_JUEGOS_SUBGRUPO` (100) juegos quedan marcados con `n_suficiente = False` y no se interpretan.

- **Tabla 8.4.** Por cohorte trimestral de la prueba (`09_errores_por_cohorte.csv`). [PENDIENTE: ¿el error o el sesgo crecen hacia 2024?]
- **Tabla 8.5.** Por género y etiqueta de mercado, solo los grupos con al menos 100 juegos (`09_errores_por_genero.csv`). [PENDIENTE]
- **Tabla 8.6.** Por rango de precio, `precio_rango` (`09_errores_por_precio.csv`). [PENDIENTE]
- **Tabla 8.7.** Con y sin historial del desarrollador, `dev_sin_historial` (`09_errores_por_historial.csv`). Relación con H1: se espera que el modelo mejore más a B2 en los juegos con historial. [PENDIENTE]
- **Figura 8.1.** RMSE por subgrupo, modelo final frente a B2 (`reports/figures/09_errores_subgrupos.png`).
- **Figura 8.2.** Calibración por deciles de la predicción (`09_calibracion.csv`, `reports/figures/09_calibracion.png`). [PENDIENTE: ¿el modelo comprime las predicciones hacia la media, es decir, sobreestima los deciles bajos y subestima los altos?]

## Limitaciones

- **Umbral fijo (D-025, D-028).** El umbral del clasificador se eligió con el modelo ajustado solo con train. Al reajustar con train ∪ validación, las probabilidades pueden desplazarse, así que la precisión y el recall en prueba pueden diferir de los de validación. La precisión y el recall de validación son optimistas.
- **Deriva temporal.** La media de `y_pct_pos` sube con el tiempo: 0.764 en train, 0.815 en validación y 0.831 en prueba. El reajuste con validación la atenúa, pero el sesgo en prueba se reporta.
- **Bootstrap.** [PENDIENTE: si `remuestreo_bootstrap` = "juego" en la marca, se dice aquí: no existía `grupos_desarrollador.parquet` y se remuestrearon juegos (respaldo de D-026). Los IC son entonces más estrechos de lo debido, porque los juegos de un mismo desarrollador no son independientes.]
- **Pre\*.** Las variables de precio, categorías, idiomas y algunas de la ficha reflejan el valor actual de la tienda (D-010, D-027). Ver la ablación de S2-05.
- **Una sola corrida.** Si apareciera un error en el código después de la corrida, se corrige sin volver a mirar la prueba y se documenta aquí.
