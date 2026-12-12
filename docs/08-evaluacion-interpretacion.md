---
titulo: Evaluación e interpretación
estado: versión final de §10.4 (S3-05, issue #60)
notebook: notebooks/09_evaluacion_final.ipynb
script: scripts/s2_07_evaluacion_final.py
responsable: Alejandra (S2-07, issue #53; S3-05, issue #60)
revisa: Diana
---

# Evaluación e interpretación

> **Corrida única en prueba: 2026-12-10 04:54 UTC**, sobre el commit `6ffe2fe` (rama `alejandra/s2-07-evaluacion-final`, ya con `main` y la etiqueta `candidato-v1`) y con semilla 42. Todas las cifras se copiaron tal cual de `reports/metrics/09_*.csv` y de `09_prueba_ejecutada.json`; en el texto van redondeadas a tres o cuatro decimales. La prueba no se volverá a abrir (D-024).

## Protocolo de la evaluación final

La partición de prueba (4,299 juegos lanzados del 2023-08-03 al 2024-12-31; decisión 0003) es temporal: todos sus juegos salieron después de los de entrenamiento y validación, como recomiendan para datos ordenados en el tiempo @bergmeir2012. Se abrió **una sola vez** con el modelo ya congelado (D-024). El script `scripts/s2_07_evaluacion_final.py` no corre si falla alguna condición de la lista de verificación previa: deben existir la etiqueta `candidato-v1` y, en `config.py`, `PARAMS_CANDIDATO`, `GRUPOS_FINALES` y `PARAMS_CLASIFICADOR`; el árbol de git debe estar limpio, y no debe existir `reports/metrics/09_prueba_ejecutada.json`. Esa marca se escribe **antes** de cargar la prueba y guarda la fecha, el *hash* del commit, la semilla (`config.SEMILLA`) y los parámetros congelados. Así, la corrida no puede repetirse aunque falle a medias, y ninguna decisión de modelado pudo usar información de la prueba, que es la forma de fuga más difícil de detectar [@kaufman2012].

1. **Modelo final (D-025).** El candidato es un `HistGradientBoostingRegressor` (`hgb`) con los parámetros base (`params = {}`, S2-04). Usa los grupos de variables de `GRUPOS_FINALES` = precio, géneros, categorías, idiomas, desarrollador y publisher, es decir, 81 de las 95 predictoras. Salen los grupos `fecha` y `ficha` por la regla de ablación D-026 (S2-05, S2-06, #86). El modelo se reajustó con train ∪ validación (24,409 juegos) y predijo la prueba una vez.
2. **Baselines.**
   - **B1** es la media de `y_pct_pos` en train, como en la decisión 0003. `B1_media_train_valid` (media de train ∪ validación) se reporta solo como referencia.
   - **B2** es la media de la cohorte del año anterior, calculada con train ∪ validación (D-023).
   - **B3** es una regresión lineal (OLS) con todas las variables, reajustada con train ∪ validación.
3. **Clasificador (`y_bueno`).** Un `HistGradientBoostingClassifier` (`hgb`, parámetros base; S2-09) se reajustó con train ∪ validación. Usa el **umbral fijo elegido en validación**, 0.2550 (D-025, D-028), que no se vuelve a elegir. Los baselines son la prevalencia constante (AUC 0.5) y la prevalencia de la cohorte previa.
   - **`GRUPOS_FINALES` solo se aplica a la regresión.** El clasificador conserva las 95 predictoras de S2-09. Así el umbral elegido en validación corresponde al mismo modelo que se evalúa, y la regla D-026 está definida sobre el RMSE de `y_pct_pos`, no sobre el AUC. Los acuerdos no lo especifican, así que se deja explícito aquí (observación de Diana en la revisión de #83).
4. **Contraste de H0 (§4.6 de docs/01).** Δ = RMSE(modelo) − RMSE(B2), y lo mismo con el MAE. El IC al 95 % se calcula por *bootstrap* de percentiles [@efron1993] con `N_BOOTSTRAP` = 1,000 remuestras **por desarrollador** (3,788 grupos en prueba): se remuestrean desarrolladores con reemplazo, entran todos sus juegos y se usan las mismas remuestras para ambos modelos. Remuestrear grupos completos respeta la dependencia entre los juegos de un mismo desarrollador [@cameron2008]. **La regla se fijó de antemano: se rechaza H0 si el IC de ΔRMSE no incluye 0.**

## Desempeño en prueba

**Tabla 8.1.** Regresión de `y_pct_pos` en prueba, n = 4,299 (fuente: `09_resultados_prueba.csv`).

| Modelo | RMSE | MAE | Sesgo (y − ŷ) |
| --- | --- | --- | --- |
| Modelo final (HGB) | **0.1244** | **0.0970** | +0.0244 |
| B1 · media de train | 0.1504 | 0.1274 | +0.0671 |
| B1 · media de train ∪ validación (referencia) | 0.1467 | 0.1231 | +0.0582 |
| B2 · cohorte previa | 0.1357 | 0.1080 | +0.0170 |
| B3 · OLS | 0.1293 | 0.1022 | +0.0302 |

**Comprobación de B1.** La decisión 0003 anticipa un RMSE ≈ 0.150 y un sesgo ≈ +0.067. Observado: RMSE 0.1504 y sesgo +0.0671, dentro de la tolerancia de ±0.002 (`chequeo_B1.coincide = true`). Esto confirma que la partición de prueba es la que se documentó.

El modelo final tiene el menor RMSE y el menor MAE. Su RMSE es 17.3 % menor que el de B1, 8.3 % menor que el de B2 y 3.8 % menor que el de OLS. En validación, el mismo candidato tenía un RMSE de 0.1243 (S2-04), así que el desempeño se sostiene fuera de muestra y no hay señales de sobreajuste a validación.

**Tabla 8.2.** Clasificación de `y_bueno` con el umbral elegido en validación, en validación y en prueba (fuente: `06d_clasificacion_validacion.csv` y `09_resultados_prueba_clasificacion.csv`).

| Modelo | Conjunto | AUC | Precisión | Recall | Umbral | Prevalencia |
| --- | --- | --- | --- | --- | --- | --- |
| Clasificador final (HGB) | Validación | 0.735 | 0.398 | 0.685 | 0.2550 | 0.246 |
| Clasificador final (HGB) | **Prueba** | **0.738** | 0.426 | 0.680 | 0.2550 | 0.256 |
| Prevalencia constante | Prueba | 0.500 | 0.256 | 1.000 | 0.2501 | 0.256 |
| Prevalencia de la cohorte previa | Prueba | 0.511 | 0.272 | 0.285 | 0.2472 | 0.256 |

En validación, el clasificador se entrenó solo con train; en prueba, con train ∪ validación (D-025). El AUC y el recall se mantienen de un conjunto a otro, y la precisión sube un poco (de 0.398 a 0.426) porque la prevalencia de prueba también es algo mayor. Con el umbral 0.255, de cada 100 juegos que el modelo señala como «buenos», unos 43 lo son, frente a 26 si se escogieran al azar. El modelo recupera dos de cada tres juegos buenos. Los dos baselines quedan en un AUC cercano a 0.5: conocer la cohorte del año anterior no ayuda a ordenar los juegos.

![](../reports/figures/06d_curvas_roc.png){width=70%}

**Figura 8.3.** Curvas ROC de los clasificadores candidatos en validación (S2-09). La línea punteada es un clasificador al azar (AUC 0.5). Fuente: `reports/figures/06d_curvas_roc.png`.

![](../reports/figures/06d_curvas_pr.png){width=70%}

**Figura 8.4.** Curvas precisión–recall en validación, con el punto del umbral F1 de cada modelo y la prevalencia como referencia (S2-09). Fuente: `reports/figures/06d_curvas_pr.png`.

En las dos figuras, las variantes de HGB (base y ajustada) quedan por encima o empatadas con los demás modelos en casi todo el rango. La logística queda claramente abajo, sobre todo con tasas de falsos positivos entre 0.1 y 0.5 en la curva ROC y en casi toda la curva precisión–recall. La distancia entre HGB y el Random Forest es pequeña, en línea con el error estándar de 0.008 del AUC (S2-09). Con una clase positiva de un 25 %, la curva precisión–recall es más informativa que la ROC [@saito2015], porque muestra directamente cuántos falsos positivos cuesta cada juego bueno recuperado; la ROC resume la capacidad de ordenar los juegos, que es lo que mide el AUC [@fawcett2006]. Las curvas son de validación: en prueba solo se calcularon las métricas de la Tabla 8.2, con el modelo y el umbral congelados.

**Tabla 8.3.** Contraste de H0 contra B2 (fuente: `09_contraste_h0.csv`; bootstrap por desarrollador, 1,000 remuestras, 3,788 grupos).

| Métrica | Modelo | B2 | Δ | EE | IC 95 % | ¿Se rechaza H0? |
| --- | --- | --- | --- | --- | --- | --- |
| RMSE | 0.1244 | 0.1357 | −0.0113 | 0.0011 | [−0.0136, −0.0093] | **Sí** |
| MAE | 0.0970 | 0.1080 | −0.0110 | 0.0010 | [−0.0129, −0.0091] | (descriptivo) |

**Conclusión.** El IC al 95 % de ΔRMSE es negativo y no incluye 0, así que **se rechaza H0**. Con variables disponibles antes del lanzamiento, el modelo predice la proporción de reseñas positivas mejor que la media de la cohorte del año anterior. La mejora es de 0.011 en RMSE (8.3 %) y se ve igual en el MAE. Es una ganancia estadísticamente clara pero de tamaño modesto: el error típico sigue siendo de unos 12 puntos porcentuales de reseñas positivas.

## Importancia de variables

La interpretación completa está en §11 (S2-08), que usa el mismo modelo congelado (`models/09_modelo_final.joblib`) y verifica que sus predicciones coincidan con `09_predicciones_prueba.csv`. Aquí solo se resume lo necesario para leer el análisis de errores. Al permutar cada bloque de variables en prueba, el RMSE sube en los seis bloques del modelo, y en todos el IC excluye el cero (Tabla 8b.1, `08_importancia_grupos.csv`). Por orden, los bloques son categorías (+0.0067), géneros (+0.0053), publisher (+0.0036), idiomas (+0.0032), desarrollador (+0.0019) y precio (+0.0007). Ningún bloque por sí solo explica la ventaja del modelo: cada uno aporta menos de 0.007 de RMSE, mientras que la mejora total frente a B2 es de 0.011.

## Análisis de errores

Se reportan el RMSE, el MAE y el sesgo del modelo final y de B2 por subgrupo. Los subgrupos con menos de `MIN_JUEGOS_SUBGRUPO` (100) juegos quedan marcados con `n_suficiente = False` y no se interpretan. Las diferencias por subgrupo son descriptivas: no llevan IC.

**Tabla 8.4.** Por cohorte trimestral de la prueba (`09_errores_por_cohorte.csv`).

| Trimestre | n | RMSE modelo | RMSE B2 | Sesgo modelo |
| --- | --- | --- | --- | --- |
| 2023T3 (desde el 3 de ago) | 442 | 0.1236 | 0.1383 | +0.018 |
| 2023T4 | 712 | 0.1245 | 0.1391 | +0.019 |
| 2024T1 | 723 | 0.1219 | 0.1357 | +0.020 |
| 2024T2 | 789 | 0.1226 | 0.1340 | +0.026 |
| 2024T3 | 810 | 0.1241 | 0.1312 | +0.027 |
| 2024T4 | 823 | 0.1287 | 0.1372 | +0.033 |

El modelo supera a B2 en los seis trimestres. El RMSE se mantiene estable (0.122–0.125) hasta 2024T3 y sube a 0.129 en 2024T4. El **sesgo crece de forma monótona**, de +0.018 a +0.033: cuanto más lejos del periodo de entrenamiento, más subestima el modelo. Esto concuerda con la deriva temporal de `y_pct_pos` (ver Limitaciones). La ventaja sobre B2 también se reduce (de −0.015 a −0.007/−0.009 en 2024T3–T4), porque la cohorte previa de B2 incorpora 2023.

**Tabla 8.5.** Por género y etiqueta de mercado; solo grupos con al menos 100 juegos (`09_errores_por_genero.csv`).

| Grupo | n | RMSE modelo | RMSE B2 | Sesgo modelo |
| --- | --- | --- | --- | --- |
| Casual | 1,471 | 0.1175 | 0.1283 | +0.025 |
| Indie (mkt) | 3,008 | 0.1211 | 0.1307 | +0.028 |
| RPG | 1,176 | 0.1216 | 0.1301 | +0.015 |
| Adventure | 2,038 | 0.1228 | 0.1350 | +0.028 |
| Strategy | 998 | 0.1244 | 0.1310 | +0.021 |
| Action | 1,789 | 0.1313 | 0.1419 | +0.026 |
| Simulation | 1,230 | 0.1367 | 0.1447 | +0.022 |
| Sports | 164 | 0.1399 | 0.1490 | +0.032 |
| Early Access (mkt) | 394 | 0.1495 | 0.1474 | +0.051 |
| Free to Play (mkt) | 198 | 0.1517 | 0.1629 | +0.007 |
| Racing | 119 | 0.1568 | 0.1630 | +0.034 |

Los géneros se solapan, porque un juego puede tener varios. El modelo supera a B2 en todos los grupos salvo **Early Access**, donde queda ligeramente peor (0.1495 frente a 0.1474) y tiene el mayor sesgo (+0.051). Es razonable: en esos juegos el producto cambia después del lanzamiento y la ficha de la tienda no lo refleja. Los errores más altos aparecen en Racing, Free to Play y Early Access, y los más bajos en Casual e Indie.

**Tabla 8.6.** Por rango de precio, `precio_rango` (`09_errores_por_precio.csv`).

| Precio (USD) | n | RMSE modelo | RMSE B2 | Sesgo modelo |
| --- | --- | --- | --- | --- |
| Gratis | 259 | 0.1469 | 0.1653 | +0.003 |
| (0, 5] | 897 | 0.1280 | 0.1352 | +0.042 |
| (5, 10] | 973 | 0.1197 | 0.1256 | +0.029 |
| (10, 20] | 1,396 | 0.1179 | 0.1304 | +0.026 |
| (20, 40] | 593 | 0.1249 | 0.1390 | +0.005 |
| > 40 | 153 | 0.1424 | 0.1715 | −0.012 |
| Sin dato | 28 | 0.1355 | 0.1519 | (n < 100, no se interpreta) |

El modelo mejora a B2 en todos los rangos de precio. La mejora es mayor en los extremos (gratis y > 40 USD), justo donde la media de la cohorte se equivoca más. El error es menor entre 5 y 20 USD, el rango más común. La subestimación es mayor en los juegos baratos, de 0 a 5 USD (+0.042), y se invierte ligeramente en los de más de 40 USD (−0.012).

**Tabla 8.7.** Con y sin historial del desarrollador, `dev_sin_historial` (`09_errores_por_historial.csv`).

| Historial | n | RMSE modelo | RMSE B2 | Δ (modelo − B2) | Sesgo modelo |
| --- | --- | --- | --- | --- | --- |
| Con historial | 1,594 | 0.1147 | 0.1339 | −0.0192 | +0.013 |
| Sin historial | 2,705 | 0.1297 | 0.1367 | −0.0070 | +0.031 |

**Relación con H1.** La mejora sobre B2 es casi tres veces mayor cuando el desarrollador tiene historial calificado (−0.019 frente a −0.007), y el sesgo es menor. El historial sí es útil cuando existe, pero eso no basta para respaldar H1, que pedía que fuera el factor con más peso. En la importancia por permutación, el bloque del desarrollador queda en quinto lugar (Tabla 8b.1), y por la regla fijada antes de la corrida H1 queda **no respaldada** (§11, `08_contraste_hipotesis.csv`). Además, el 63 % de los juegos de prueba no tiene historial, y en ellos el modelo apenas mejora a la cohorte: es el caso de *cold start* (ver también S2-06).

![](../reports/figures/09_errores_subgrupos.png){width=85%}

**Figura 8.1.** RMSE por subgrupo, modelo final frente a B2 (`reports/figures/09_errores_subgrupos.png`). Resume las Tablas 8.4 a 8.7: el modelo queda por debajo de B2 en todos los subgrupos con al menos 100 juegos, salvo Early Access.

![](../reports/figures/09_calibracion.png){width=70%}

**Figura 8.2.** Calibración por deciles de la predicción (`09_calibracion.csv`, `reports/figures/09_calibracion.png`).

En los 10 deciles, la proporción observada supera a la predicha. La brecha es mayor en el decil más bajo (0.720 observado frente a 0.671 predicho, +0.049) y menor en el más alto (0.924 frente a 0.913, +0.012). El modelo **no comprime** las predicciones hacia la media: el rango de las medias predichas (0.67–0.91) es incluso un poco más amplio que el observado (0.72–0.92). El problema principal es un **desplazamiento hacia abajo**, que coincide con el sesgo de +0.024 de la Tabla 8.1. El orden de los deciles sí se respeta: las predicciones más altas corresponden a proporciones observadas más altas.

## Limitaciones

- **Sesgo por deriva temporal.** La media de `y_pct_pos` sube con el tiempo: 0.764 en train, 0.815 en validación y 0.831 en prueba. El reajuste con validación la atenúa, pero el modelo sigue subestimando en prueba (sesgo +0.024), más que B2 (+0.017), y el sesgo crece con cada trimestre (Tabla 8.4). El modelo gana en RMSE por discriminar mejor entre juegos, no por acertar el nivel. Una corrección por nivel de cohorte quedaría como trabajo futuro, y no se aplica aquí para no volver a mirar la prueba.
- **Pre\* (D-010, D-027).** Las variables de precio, categorías, idiomas y algunas de la ficha reflejan el valor **actual** de la tienda, no el del lanzamiento. En la ablación de S2-05, quitarlas sube el RMSE de validación de 0.1243 a 0.1372 (+10 %), y el modelo con «solo Pre\*» (0.1294) es mejor que sin ellas. Que aporten tanto es consistente con información útil antes del lanzamiento, pero también con fuga por cambios posteriores, y con estos datos no se pueden distinguir. Al quitar el grupo `ficha` (D-026) salen 4 de las Pre\* de D-027 (`ficha_logros_log`, `ficha_tiene_logros`, `ficha_tiene_sitio` y `ficha_tiene_correo_soporte`). Las de precio, categorías e idiomas se quedan, así que los resultados deben leerse como una cota optimista.
- **Selección de grupos al límite (D-026).** `fecha` y `ficha` salieron con ΔRMSE/EE de 0.99 (a menos de 2 % del umbral) y `desarrollador` se quedó con 1.05. La regla se fijó antes de ver los resultados y se aplicó tal cual, pero esas tres decisiones son frágiles: cambian con variaciones pequeñas, como la versión de scikit-learn o la semilla del bootstrap.
- **Umbral fijo (D-025, D-028).** El umbral del clasificador se eligió con el modelo ajustado solo con train. Al reajustar con train ∪ validación, las probabilidades pueden desplazarse. Aun así, la precisión y el recall en prueba (0.426 y 0.680) quedaron cerca de los de validación (0.398 y 0.685).
- **Bootstrap.** Se remuestreó por desarrollador (`remuestreo_bootstrap = "desarrollador"`, 3,788 grupos). Así se respeta que los juegos de un mismo desarrollador no son independientes. No hizo falta el respaldo por juego.
- **Subgrupos.** Las comparaciones por subgrupo no llevan IC ni corrección por comparaciones múltiples; son descriptivas. Los géneros se solapan.
- **Una sola corrida.** Si apareciera un error en el código después de la corrida, se corrige sin volver a mirar la prueba y se documenta aquí. Hasta el cierre de este documento no se ha detectado ninguno.
