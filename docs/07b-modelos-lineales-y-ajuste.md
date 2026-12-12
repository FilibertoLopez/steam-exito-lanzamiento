---
titulo: Metodología y modelos (§8) y resultados en validación (§10.1–10.2)
estado: borrador
secciones: 8, 10.1, 10.2
notebook: notebooks/06b_modelos_lineales.ipynb, notebooks/07_ajuste_hiperparametros.ipynb
---

# Metodología, modelos y resultados en validación

Este archivo contiene dos secciones del reporte final: **§8 Metodología y modelos** y **§10.1–10.2 Resultados y comparación en validación**. Después de ellas está el [anexo técnico](#anexo-técnico-modelos-lineales-y-ajuste-de-hiperparámetros), con el detalle completo de los modelos lineales (S2-02) y del ajuste de hiperparámetros (S2-04), que se integra en los anexos del reporte (§15). La estrategia de evaluación (partición, validación cruzada temporal, métricas y prevención de fuga) es la §9, en [07-exploracion-modelos.md](07-exploracion-modelos.md).

# 8. Metodología y modelos

## 8.1 Planteamiento del modelado

El problema se plantea como una **regresión supervisada**: predecir la proporción de reseñas positivas de un juego en Steam (`y_pct_pos`, decisión 0001) a partir de información disponible al momento de su lanzamiento. Como objetivo secundario se plantea una **clasificación binaria**: si el juego queda en el cuartil superior de su cohorte de lanzamiento (`y_bueno`), cuyos resultados se reportan en §10.4.

La unidad de análisis es el juego. La muestra son 28,708 juegos lanzados hasta 2024 con al menos 50 reseñas (decisiones 0002 y 0004), divididos por fecha de lanzamiento en entrenamiento (20,098 juegos, hasta el 2021-11-01), validación (4,311, hasta el 2023-08-02) y prueba (4,299). Cada modelo recibe las mismas **95 variables predictoras**, organizadas en ocho grupos por prefijo: precio (`precio_`), fecha de lanzamiento (`fecha_`, solo mes y día de la semana, sin año), ficha de la tienda (`ficha_`), géneros (`gen_`), categorías (`cat_`), idiomas (`idi_`), historial del desarrollador (`dev_`) e historial del publisher (`pub_`). No entran el año de lanzamiento, la antigüedad del juego ni variables posteriores al lanzamiento (D-012, D-013).

El protocolo es el mismo para todos los modelos (D-024): los hiperparámetros se eligen con validación cruzada temporal **dentro de entrenamiento**, los modelos se comparan en **validación** y el conjunto de prueba se usa **una sola vez**, con el modelo ya congelado (§10.4).

## 8.2 Modelos evaluados

Se evaluaron tres modelos de referencia y cinco modelos candidatos, en orden creciente de complejidad (Tabla 8.1).

**Tabla 8.1.** Modelos evaluados para `y_pct_pos`.

| Modelo | Familia | Hiperparámetros | Preprocesamiento | Razón de inclusión |
|---|---|---|---|---|
| B1 - Media de train | Referencia sin predictores | — | — | Piso mínimo: predecir siempre la media de entrenamiento |
| B2 - Cohorte previa | Referencia sin predictores | — | — | Captura la tendencia temporal del objetivo: media del año anterior, solo con conjuntos previos al evaluado |
| B3 - OLS | Lineal sin regularizar | — | Imputación por mediana con indicadores de ausencia y estandarización | Mide cuánto aportan las características de cada juego con el modelo más simple que las usa |
| Ridge | Lineal, penalización L2 | $\alpha$ (rejilla de 9 valores) | Igual que B3 | Estabiliza coeficientes de variables correlacionadas (géneros, categorías) |
| Lasso | Lineal, penalización L1 | $\alpha$ (rejilla de 7 valores) | Igual que B3 | Selecciona variables: lleva coeficientes a cero |
| ElasticNet | Lineal, L1 + L2 | $\alpha$, `l1_ratio` (35 combinaciones) | Igual que B3 | Selección de variables más estable ante correlaciones |
| RF - Bosque aleatorio | Ensamble de árboles (*bagging*) | `n_estimators` 300, `min_samples_leaf` 5, `max_features` 0.5 | Imputación por mediana con indicadores (sin escalar) | Capta no linealidades e interacciones sin especificarlas; robusto a variables binarias |
| HGB - Gradient boosting por histogramas | Ensamble de árboles (*boosting*) | `learning_rate` 0.05, `max_iter` 300, `max_leaf_nodes` 31, `min_samples_leaf` 50, `l2_regularization` 1 | Ninguno: maneja faltantes de forma nativa | Mismas ventajas que RF, con árboles secuenciales que corrigen los errores previos; rápido con 20 mil juegos |

Fuente: `config.PARAMS_BASE`, `config.ALPHAS_RIDGE`, `config.ALPHAS_LASSO` y `config.L1_RATIOS` en [config.py](../src/steam_exito/config.py); constructores en `baselines.py`, `modelos_lineales.py` y `modelos_arboles.py`. Los hiperparámetros de RF y HGB son los valores base de S2-03; el ajuste de HGB se describe en §8.4.

**Modelos lineales.** Ridge, Lasso y ElasticNet minimizan el error cuadrático más una penalización sobre los coeficientes estandarizados: la suma de cuadrados (L2) en Ridge, la suma de valores absolutos (L1) en Lasso y una combinación de ambas en ElasticNet. El parámetro $\alpha$ controla la fuerza de la penalización: valores grandes dan modelos más simples (más sesgo y menos varianza) y valores pequeños se acercan a OLS. Se incluyen porque el conjunto tiene muchas variables binarias correlacionadas entre sí y porque Lasso produce una lista explícita de variables relevantes, útil para la interpretación (§11).

**Modelos de árboles.** Un árbol de regresión divide a los juegos en grupos con reglas del tipo «precio menor que X y tiene Steam Cloud», lo que permite efectos no lineales (por ejemplo, que el precio importe de forma distinta en juegos gratuitos) e interacciones entre variables sin escribirlas a mano. Un árbol solo sobreajusta con facilidad, por eso se usan ensambles: el **bosque aleatorio** promedia 300 árboles entrenados con remuestras de los datos y subconjuntos de variables, lo que reduce la varianza; el **gradient boosting** entrena árboles pequeños uno tras otro, cada uno sobre los errores del anterior, con una tasa de aprendizaje que controla cuánto aporta cada árbol. La versión por histogramas (`HistGradientBoostingRegressor`) agrupa los valores de cada variable en intervalos, lo que la hace rápida y le permite tratar los faltantes sin imputar.

## 8.3 Preprocesamiento dentro del Pipeline

Cada modelo es un `Pipeline` de scikit-learn que encadena el preprocesamiento y el estimador. En los modelos lineales y en RF, los faltantes se imputan con la mediana y se agrega un indicador de ausencia por variable con faltantes (por ejemplo, `dev_pct_pos_previo` en los desarrolladores sin juegos previos, ≈ 67 % de la muestra); los lineales además estandarizan cada variable, porque la penalización actúa sobre la magnitud de los coeficientes y necesita una escala común. HGB recibe los datos sin transformar.

El preprocesamiento va **dentro** del `Pipeline` para que medianas, medias y desviaciones se calculen solo con los datos con que se ajusta el modelo: en la validación cruzada, con el entrenamiento de cada fold; en la evaluación, con todo el entrenamiento. Si se calcularan con toda la muestra, información de validación entraría al entrenamiento. Una prueba unitaria verifica que la media aprendida por el escalador coincide con la media de entrenamiento.

## 8.4 Selección de hiperparámetros y del modelo candidato

La selección se hizo en tres pasos, todos sin tocar el conjunto de prueba.

1. **Regularización de los modelos lineales (S2-02).** Para Ridge, Lasso y ElasticNet se evaluó una rejilla completa de valores con **validación cruzada temporal** dentro de entrenamiento: cinco folds en los que el modelo se entrena con los juegos más antiguos y se evalúa con los siguientes en el tiempo, como ocurriría al predecir lanzamientos futuros. Se eligió la combinación de menor RMSE medio y el modelo se reajustó con todo el entrenamiento.
2. **Regla de selección del candidato (S2-04).** Entre los candidatos que superan a B1 y B2 en validación gana el de menor RMSE, salvo que otro más simple (OLS < Ridge < Lasso = ElasticNet < RF < HGB) quede a menos de **1 error estándar** de la diferencia. El error estándar se estima con *bootstrap* pareado de los juegos de validación (200 remuestras, las mismas para los dos modelos que se comparan). Este criterio de parsimonia se fijó antes de ver los resultados.
3. **Búsqueda aleatoria del candidato (S2-04).** El modelo elegido se ajustó con `RandomizedSearchCV`: 40 combinaciones al azar de un espacio de cinco hiperparámetros (`learning_rate` log-uniforme entre 0.02 y 0.2; `max_iter` en {200, 400, 800}; `max_leaf_nodes` en {15, 31, 63}; `min_samples_leaf` en {20, 50, 100}; `l2_regularization` en {0, 0.1, 1, 10}), evaluadas con la misma validación cruzada temporal y con semilla fija. Se prefirió la búsqueda aleatoria a una rejilla porque el espacio combina 108 configuraciones discretas con una tasa de aprendizaje continua, y la búsqueda aleatoria cubre mejor los hiperparámetros que más importan con el mismo número de pruebas. La mejor combinación se acepta solo si mejora el RMSE de validación del modelo con parámetros base por más de 1 error estándar; si no, se conservan los parámetros base, para no sobreajustar a la validación cruzada.

Con el modelo y sus parámetros decididos, se congelan en `config.PARAMS_CANDIDATO` (etiqueta `candidato-v1`). Antes de la evaluación en prueba, el modelo se reajusta con entrenamiento y validación juntos (D-025).

## 8.5 Modelos que no se usaron

Los lineamientos del proyecto piden el modelo más sencillo que resuelva el problema («entre más minimalista, mejor», §6). Con ese criterio se descartaron:

- **K vecinos más cercanos (KNN):** depende de que la distancia entre juegos distinga a los parecidos de los diferentes, y eso se pierde al crecer la dimensión: bajo condiciones muy generales, la distancia al vecino más cercano se aproxima a la distancia al más lejano, y el efecto ya aparece con 10 a 15 dimensiones ([Beyer et al., 1999](https://doi.org/10.1007/3-540-49257-7_15)). Aquí hay 95 variables, en su mayoría binarias y de escalas distintas. Además, KNN no ofrece una interpretación por variable.
- **Máquinas de soporte vectorial (SVM):** con kernel no lineal, el tiempo de ajuste crece más que cuadráticamente con el número de observaciones, lo que según la documentación de scikit-learn dificulta usarlas con más de un par de decenas de miles de muestras ([scikit-learn, 2026a](https://scikit-learn.org/stable/modules/generated/sklearn.svm.SVR.html)); el entrenamiento tiene 20,098 juegos y cada configuración se ajusta cinco veces en la validación cruzada. También exigen elegir kernel y dos hiperparámetros más.
- **Redes neuronales:** en un banco de 45 conjuntos de datos tabulares, los modelos de árboles siguieron siendo los mejores en datos de tamaño medio (≈ 10 mil observaciones), aun sin contar su menor costo de cómputo ([Grinsztajn et al., 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/0378c7692da36807bdec87ab043cdadc-Abstract-Datasets_and_Benchmarks.html)); otra comparación encontró que XGBoost supera a modelos profundos propuestos para datos tabulares y necesita mucho menos ajuste de hiperparámetros ([Shwartz-Ziv y Armon, 2022](https://doi.org/10.1016/j.inffus.2021.11.011)). Con 20 mil juegos y variables tabulares, una red añadiría complejidad sin una ganancia esperada.
- **XGBoost y LightGBM:** son bibliotecas de gradient boosting de la misma familia que HGB. El `HistGradientBoostingRegressor` de scikit-learn está inspirado en LightGBM ([scikit-learn, 2026b](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html); [Ke et al., 2017](https://proceedings.neurips.cc/paper_files/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html)), maneja los faltantes de forma nativa y comparte la interfaz del resto del proyecto, así que no se agregan dependencias.
- **Métodos no supervisados (agrupamiento, reducción de dimensión):** el problema tiene un objetivo observado, así que no se necesitan; la estructura de variables ya está agrupada por prefijos.
- **Procesamiento de lenguaje natural:** se descartó desde el inicio (D-007); las descripciones y reseñas no se usan como variables.

### Referencias de §8

- Beyer, K., Goldstein, J., Ramakrishnan, R. y Shaft, U. (1999). When is "nearest neighbor" meaningful? En C. Beeri y P. Buneman (Eds.), *Database Theory — ICDT'99* (Lecture Notes in Computer Science, vol. 1540, pp. 217–235). Springer. https://doi.org/10.1007/3-540-49257-7_15
- Grinsztajn, L., Oyallon, E. y Varoquaux, G. (2022). Why do tree-based models still outperform deep learning on typical tabular data? En *Advances in Neural Information Processing Systems 35* (NeurIPS 2022, Datasets and Benchmarks Track, pp. 507–520). https://doi.org/10.52202/068431-0037
- Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q. y Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. En *Advances in Neural Information Processing Systems 30* (NIPS 2017). https://proceedings.neurips.cc/paper_files/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html
- scikit-learn. (2026a). *sklearn.svm.SVR* (versión 1.9.1). Consultado el 7 de diciembre de 2026. https://scikit-learn.org/stable/modules/generated/sklearn.svm.SVR.html
- scikit-learn. (2026b). *sklearn.ensemble.HistGradientBoostingRegressor* (versión 1.9.1). Consultado el 7 de diciembre de 2026. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html
- Shwartz-Ziv, R. y Armon, A. (2022). Tabular data: Deep learning is not all you need. *Information Fusion*, *81*, 84–90. https://doi.org/10.1016/j.inffus.2021.11.011

# 10. Resultados

## 10.1 Comparación de modelos en validación

La Tabla 10.1 resume el desempeño de todos los modelos en los 4,311 juegos de validación (lanzados entre el 2021-11-01 y el 2023-08-02), entrenados con los 20,098 juegos anteriores.

**Tabla 10.1.** Desempeño de los modelos de regresión en validación. Brecha = RMSE de validación − RMSE de entrenamiento. $\Delta$RMSE es la diferencia contra HGB y EE su error estándar (bootstrap pareado por juego; entre paréntesis, por desarrollador).

| Modelo | RMSE | MAE | Sesgo | Brecha | Supera B1 y B2 | $\Delta$RMSE vs. HGB (EE) |
|---|---:|---:|---:|---:|:---:|---:|
| **HGB - Gradient boosting** | **0.124297** | **0.096733** | +0.013067 | +0.004172 | Sí | — |
| RF - Bosque aleatorio | 0.126017 | 0.100089 | +0.020566 | +0.029168 | Sí | +0.00172 (0.00049; 0.00060) |
| B3 - OLS | 0.130139 | 0.104430 | +0.027666 | −0.011746 | Sí | +0.00584 (0.00071; 0.00102) |
| Lasso ($\alpha$ = 0.001) | 0.131309 | 0.105748 | +0.030055 | −0.011143 | Sí | +0.00701 (0.00071; 0.00105) |
| Ridge ($\alpha$ = 1000) | 0.131540 | 0.105809 | +0.030331 | −0.010668 | Sí | +0.00724 (0.00073; 0.00104) |
| ElasticNet ($\alpha$ = 0.003, `l1_ratio` = 0.5) | 0.132051 | 0.106484 | +0.030947 | −0.010887 | Sí | +0.00775 (0.00073; 0.00107) |
| B2 - Cohorte previa | 0.136461 | 0.108944 | +0.003659 | — | — | — |
| B1 - Media de train | 0.145354 | 0.122433 | +0.050301 | −0.015023 | — | — |

Fuente: [06_comparacion_validacion.csv](../reports/metrics/06_comparacion_validacion.csv) (RMSE, MAE, sesgo, brecha y `supera_baselines`) y [07_seleccion.csv](../reports/metrics/07_seleccion.csv) (diferencias y errores estándar). El sesgo es la media de $y - \hat{y}$: positivo significa que el modelo subestima.

Cuatro lecturas:

- **Todos los candidatos superan a las referencias.** Usar las características de cada juego reduce el error: el peor candidato (ElasticNet) baja el RMSE 9.2 % respecto a B1 y 3.2 % respecto a B2, y el mejor (HGB), 14.5 % y 8.9 %.
- **Los árboles superan a los modelos lineales.** HGB tiene un RMSE 4.5 % menor que OLS y RF, 3.2 %. La ventaja de HGB sobre OLS, el mejor modelo lineal, es de 5.7 errores estándar con el bootstrap por desarrollador, así que no se explica por el azar de la muestra de validación: las relaciones entre variables y recepción no son lineales o involucran interacciones que los modelos lineales no captan.
- **La regularización no mejora a OLS.** Ridge, Lasso y ElasticNet quedan entre 0.9 % y 1.5 % por encima de OLS, y esas diferencias también superan su error estándar. Con 20 mil juegos y 95 variables, OLS tiene poca varianza; el problema de los modelos lineales es el sesgo, no el sobreajuste. Lasso sí aporta a la interpretación: conserva 68 de 101 columnas y descarta casi todo el calendario de lanzamiento (anexo técnico, Tabla 7b.4).
- **Todos subestiman en validación, y HGB es el que menos.** La recepción promedio sube con el tiempo (0.764 en entrenamiento y 0.815 en validación), y un modelo entrenado con años anteriores tiende a quedarse corto. Los lineales subestiman ≈ 0.03, RF 0.021 y HGB 0.013; solo B2, que se construye con el año inmediato anterior, tiene menos sesgo, pero a costa de un error mucho mayor. Esto respalda reajustar el modelo final con entrenamiento y validación juntos antes de evaluarlo en prueba (D-025).

La **brecha** confirma el diagnóstico. En los modelos lineales es negativa, porque validación es un periodo con menor dispersión del objetivo, y es prácticamente la misma que la de OLS. RF tiene la brecha más grande (+0.029): sus árboles profundos memorizan parte del entrenamiento, aunque el promedio de 300 árboles mantiene un buen error de validación. HGB generaliza casi sin brecha (+0.004).

Con la regla de §8.4, **HGB es el modelo seleccionado**: ningún modelo más simple queda a menos de 1 error estándar de su RMSE (RF queda a 3.5 errores estándar, y a 2.9 con el bootstrap por desarrollador), así que no aplica la preferencia por el más simple. La conclusión se sostiene al remuestrear desarrolladores completos en lugar de juegos, lo que toma en cuenta que los juegos de un mismo estudio no son independientes.

## 10.2 Ajuste de hiperparámetros del modelo seleccionado

La búsqueda aleatoria de §8.4 probó 40 combinaciones de hiperparámetros de HGB. La superficie de error resultó plana: el RMSE medio de la validación cruzada va de 0.1404 a 0.1550, y las cinco mejores combinaciones quedan en un intervalo de 0.0005, muy por debajo de la variación entre folds (≈ 0.008). La mejor combinación (`learning_rate` 0.026, `max_iter` 200, `max_leaf_nodes` 63, `min_samples_leaf` 100, `l2_regularization` 1) aprende más despacio que la configuración base y con hojas más grandes.

**Tabla 10.2.** Confirmación del ajuste de HGB en validación.

| | RMSE de validación |
|---|---:|
| HGB con parámetros base | 0.124297 |
| HGB con la mejor combinación de la búsqueda | 0.124077 |
| Mejora | 0.00022 |
| Error estándar de la mejora (por juego; por desarrollador) | 0.00027; 0.00045 |
| ¿Se acepta el ajuste? | **No**: la mejora es menor que 1 error estándar |

Fuente: [07_candidato.csv](../reports/metrics/07_candidato.csv); bitácora completa de las 40 combinaciones en [07_bitacora_busqueda.csv](../reports/metrics/07_bitacora_busqueda.csv) (anexos, §15).

La mejora de la búsqueda (0.2 milésimas de RMSE) no se distingue del ruido de muestreo de validación, así que **se conservan los parámetros base**. Es el mismo resultado que en el clasificador (§10.4): HGB con su configuración base ya está cerca del óptimo para estos datos.

**Figura 10.1.** Curva de validación de HGB según el número de árboles (`max_iter`), con los demás hiperparámetros en sus valores congelados. Puntos: RMSE medio de los cinco folds de la validación cruzada temporal; barras: ±1 desviación estándar entre folds; línea punteada: valor congelado (300).

![Curva de validación de HGB](../reports/figures/07_curva_validacion.png)

Fuente: [07_curva_validacion.csv](../reports/metrics/07_curva_validacion.csv).

La curva ilustra el compromiso entre sesgo y varianza. Con 50 árboles, el error de entrenamiento (0.139) casi iguala al de validación cruzada (0.142): el modelo es demasiado simple (sesgo). Con más árboles, el error de entrenamiento baja sin parar (0.069 con 1,600), pero el de validación cruzada deja de mejorar hacia los 100 árboles (0.1407) y luego sube (0.147 con 1,600): el modelo empieza a memorizar el entrenamiento (varianza). El valor congelado, 300 árboles, queda a 0.001 del mínimo, dentro de la variación entre folds (≈ 0.009); como los folds entrenan con menos datos que el modelo final, el número óptimo de árboles del modelo completo tiende a ser mayor que el de la curva.

El modelo candidato queda congelado como **HGB con sus parámetros base** (`config.PARAMS_CANDIDATO = {"modelo": "hgb", "params": {}}`, etiqueta `candidato-v1`). Con él se hacen la ablación de variables (§10.3), la evaluación final en prueba (§10.4) y la interpretación (§11).

# Anexo técnico: modelos lineales y ajuste de hiperparámetros

Este anexo documenta con detalle los modelos lineales regularizados del Sprint 2 (S2-02) y el ajuste de hiperparámetros del modelo candidato (S2-04); el resumen para el reporte está en §8 y §10.1–10.2, arriba. Sus tablas conservan la numeración 7b.x. Todos los modelos se evalúan con el marco común descrito en [07-exploracion-modelos.md](07-exploracion-modelos.md): la misma muestra, la misma partición temporal, las mismas métricas y los mismos modelos base.

## Modelos lineales

### Objetivo

Los modelos base de S2-01 muestran que una regresión lineal sin regularizar (B3, OLS) reduce el error respecto a las referencias que solo usan la media del objetivo. Esta etapa evalúa si **penalizar la magnitud de los coeficientes** mejora la generalización hacia juegos lanzados después del periodo de entrenamiento y, en el caso de Lasso y ElasticNet, si permite identificar un subconjunto reducido de variables relevantes.

Se ajustan cuatro modelos:

- Ridge (penalización L2) para `y_pct_pos`.
- Lasso (penalización L1) para `y_pct_pos`.
- ElasticNet (combinación de L1 y L2) para `y_pct_pos`.
- Regresión logística con penalización L2 para `y_bueno`.

### Datos y protocolo

Los modelos usan los datos que devuelve `prepararDatos(incluirPrueba=False)`: los conjuntos de entrenamiento y validación, con las mismas variables predictoras que B3 (ver la sección *Partición de evaluación* de [07-exploracion-modelos.md](07-exploracion-modelos.md)). Las variables Pre\* se conservan; su efecto se evalúa en la ablación (S2-05 y S2-06).

De acuerdo con D-024, toda elección de hiperparámetros y toda comparación entre modelos se hace dentro de entrenamiento (validación cruzada temporal) o en validación. El conjunto de prueba no existe en los objetos de datos y se abre una sola vez en S2-07.

### Preprocesamiento dentro del Pipeline

Cada modelo se construye como un `Pipeline` de scikit-learn con tres pasos, igual que B3:

1. `SimpleImputer(strategy="median", add_indicator=True)`: imputa los faltantes con la mediana y agrega un indicador de ausencia por variable con faltantes (por ejemplo, `dev_pct_pos_previo` en desarrolladores sin juegos previos).
2. `StandardScaler()`: estandariza cada variable con media 0 y desviación estándar 1.
3. El modelo lineal.

La imputación y la estandarización van **dentro** del `Pipeline` para que sus parámetros (medianas, medias y desviaciones) se calculen solo con los datos con los que se ajusta el modelo. Si se calcularan con toda la muestra, información de validación entraría al entrenamiento. Una prueba unitaria verifica que la media aprendida por el escalador coincide con la media de entrenamiento.

La estandarización es además necesaria para la regularización: la penalización actúa sobre la magnitud de los coeficientes, y sin una escala común las variables medidas en unidades grandes quedarían penalizadas de forma distinta a las demás.

Las funciones `construirRidge()`, `construirLasso()`, `construirElasticNet()` y `construirLogistica()` de `modelos_lineales.py` devuelven estos `Pipeline` sin ajustar, con los parámetros base de `config.PARAMS_BASE`.

### Formulación

Para la regresión, los tres modelos minimizan el error cuadrático más una penalización sobre los coeficientes estandarizados $\beta_1, \dots, \beta_p$ (el intercepto no se penaliza).

**Ridge:**

$$
\min_{\beta}\ \sum_{i=1}^{n}(y_i-\hat{y}_i)^2 + \alpha\sum_{j=1}^{p}\beta_j^2
$$

La penalización L2 reduce todos los coeficientes hacia cero sin anularlos, lo que estabiliza la estimación cuando hay variables correlacionadas (por ejemplo, entre bloques de géneros y categorías).

**Lasso:**

$$
\min_{\beta}\ \frac{1}{2n}\sum_{i=1}^{n}(y_i-\hat{y}_i)^2 + \alpha\sum_{j=1}^{p}|\beta_j|
$$

La penalización L1 puede llevar coeficientes exactamente a cero, por lo que el modelo realiza una selección de variables.

**ElasticNet:**

$$
\min_{\beta}\ \frac{1}{2n}\sum_{i=1}^{n}(y_i-\hat{y}_i)^2 + \alpha\,\rho\sum_{j=1}^{p}|\beta_j| + \frac{\alpha(1-\rho)}{2}\sum_{j=1}^{p}\beta_j^2
$$

Donde $\rho$ corresponde al parámetro `l1_ratio`. Con $\rho = 1$ el modelo equivale a Lasso y con $\rho = 0$, a una penalización solo L2 (como Ridge, aunque en otra escala de $\alpha$). La combinación conserva la selección de variables de Lasso y reparte mejor el peso entre variables correlacionadas.

Las expresiones siguen la parametrización de scikit-learn. Ridge no divide la suma de cuadrados entre $2n$, mientras que Lasso y ElasticNet sí; por eso un mismo valor de $\alpha$ no representa la misma fuerza de regularización en ambos casos y las rejillas de la Tabla 7b.1 son distintas.

En los tres casos, $\alpha$ controla la fuerza de la regularización: valores grandes producen modelos más simples (más sesgo, menos varianza) y valores pequeños se acercan a OLS.

**Regresión logística (L2):**

Para el objetivo binario `y_bueno` se estima

$$
\hat{p}_i = \frac{1}{1+e^{-(\beta_0+\sum_{j}\beta_j x_{ij})}}
$$

minimizando la log-verosimilitud negativa con penalización L2. En scikit-learn la fuerza de la penalización se expresa como $C = 1/\lambda$: valores pequeños de $C$ implican más regularización.

### Elección de la regularización

El valor de $\alpha$ (y de `l1_ratio` en ElasticNet) se elige con validación cruzada temporal **dentro de entrenamiento**, mediante `cvTemporal()` con `config.CV_TEMPORAL_SPLITS` divisiones (cinco ventanas de entrenamiento crecientes). Los cortes de `cvTemporal()` caen al final de un día, así que los juegos lanzados la misma fecha quedan del mismo lado (D-020, #85). Para cada combinación de la rejilla se calcula el RMSE medio de los cinco folds y se elige la de menor RMSE medio.

**Tabla 7b.1. Rejillas de hiperparámetros de los modelos lineales.**

| Modelo | Hiperparámetro | Valores evaluados | Valor base |
|---|---|---|---:|
| Ridge | `alpha` | 0.001, 0.01, 0.1, 1, 10, 100, 1000, 10000, 100000 | 1.0 |
| Lasso | `alpha` | 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1 | 0.001 |
| ElasticNet | `alpha` | 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1 | 0.001 |
| ElasticNet | `l1_ratio` | 0.1, 0.3, 0.5, 0.7, 0.9 | 0.5 |
| Logística | `C` | 0.001, 0.01, 0.1, 1, 10, 100 | 1.0 |

Fuente: `config.ALPHAS_RIDGE`, `config.ALPHAS_LASSO`, `config.L1_RATIOS`, `config.CS_LOGISTICA` y `config.PARAMS_BASE` en [config.py](../src/steam_exito/config.py).

La rejilla original de Ridge terminaba en 1000 y la validación cruzada elegía justo ese extremo, señal de que el óptimo podía estar fuera de la rejilla. Se amplió en saltos de una década hasta $10^5$: el RMSE medio vuelve a subir desde $10^4$ (Figura 7b.1), así que el valor elegido queda en el interior. Lasso y ElasticNet usan `max_iter = 10000` para que el descenso por coordenadas converja con los valores pequeños de $\alpha$.

Para la regresión logística, $C$ se elige con el mismo esquema de validación cruzada temporal, pero con el criterio `config.SCORING_LOGISTICA` (AUC medio de los folds), que es la métrica de discriminación de D-028. La rejilla `config.CS_LOGISTICA` tiene seis valores en escala logarítmica, de 0.001 a 100, e incluye el valor base $C = 1$: los valores pequeños imponen una regularización fuerte y los grandes se acercan a una logística sin penalizar. La precisión y el recall no se usan para elegir $C$ porque dependen del umbral, que se fija después en validación con F1.

Una vez elegidos los hiperparámetros, cada modelo se reajusta con **todo el conjunto de entrenamiento** y se evalúa en entrenamiento y validación.

### Métricas y brecha de generalización

Se reportan las métricas definidas en [07-exploracion-modelos.md](07-exploracion-modelos.md): RMSE, MAE y sesgo (media de $y - \hat{y}$) para regresión; AUC, precisión, recall, umbral y prevalencia para clasificación. El umbral de la regresión logística se elige maximizando F1 en validación (D-028).

Además, para cada modelo de regresión se reporta la **brecha de generalización**:

$$
\text{Brecha} = RMSE_{valid} - RMSE_{train}
$$

Una brecha positiva y grande indica sobreajuste. Debe interpretarse con cuidado: en los modelos base, el RMSE de validación es menor que el de entrenamiento (Tabla 7.2 de [07-exploracion-modelos.md](07-exploracion-modelos.md)) porque ambos conjuntos corresponden a periodos distintos, con distinta distribución del objetivo. Por eso la brecha de los modelos regularizados se compara contra la de B3 (OLS) y no contra cero.

### Comparación con los modelos base

Cada modelo se compara con los modelos base de S2-01 en validación:

**Tabla 7b.2. Referencias de los modelos base en validación.**

| Modelo base | RMSE | MAE | Sesgo |
|---|---:|---:|---:|
| B1 - Media de train | 0.145354 | 0.122433 | +0.050301 |
| B2 - Cohorte previa | 0.136461 | 0.108944 | +0.003659 |
| B3 - OLS | 0.130139 | 0.104430 | +0.027666 |

Fuente: [06a_baselines.csv](../reports/metrics/06a_baselines.csv).

La columna `supera_baselines` indica si el modelo obtiene un RMSE de validación menor que **B1 y B2**, las dos referencias que no usan las características individuales de los juegos (el mismo criterio que S2-04 exige al candidato). La comparación contra B3 se reporta por separado, porque mide el beneficio específico de la regularización frente a OLS.

### Resultados de regresión

**Tabla 7b.3. Desempeño de los modelos lineales regularizados.**

| Modelo | Hiperparámetros elegidos | Conjunto | RMSE | MAE | Sesgo | Brecha | Supera B1 y B2 | Supera B3 |
|---|---|---|---:|---:|---:|---:|---|---|
| Ridge | $\alpha = 1000$ | Train | 0.142208 | 0.111405 | 0.000000 | | | |
| Ridge | $\alpha = 1000$ | Valid | 0.131540 | 0.105809 | +0.030331 | −0.010668 | Sí | No |
| Lasso | $\alpha = 0.001$ | Train | 0.142451 | 0.111621 | 0.000000 | | | |
| Lasso | $\alpha = 0.001$ | Valid | 0.131309 | 0.105748 | +0.030055 | −0.011143 | Sí | No |
| ElasticNet | $\alpha = 0.003$, `l1_ratio` $= 0.5$ | Train | 0.142938 | 0.112032 | 0.000000 | | | |
| ElasticNet | $\alpha = 0.003$, `l1_ratio` $= 0.5$ | Valid | 0.132051 | 0.106484 | +0.030947 | −0.010887 | Sí | No |
| B3 - OLS (referencia) | — | Valid | 0.130139 | 0.104430 | +0.027666 | −0.011746 | Sí | — |

Fuente: [06b_lineales_validacion.csv](../reports/metrics/06b_lineales_validacion.csv) y [06a_baselines.csv](../reports/metrics/06a_baselines.csv). Brecha = RMSE de validación − RMSE de train.

**Figura 7b.1. RMSE medio de la validación cruzada temporal según $\alpha$.**

![RMSE de la validación cruzada temporal según alpha](../reports/figures/06b_lineales_alpha.png)

Cada punto es el RMSE medio de los cinco folds de `cvTemporal` dentro de train; las barras marcan ±1 error estándar entre folds. ElasticNet se muestra con el `l1_ratio` elegido. Ridge y Lasso/ElasticNet usan escalas de $\alpha$ distintas (ver *Formulación*), por lo que las curvas no se comparan punto a punto. Fuente: [06b_lineales_cv.csv](../reports/metrics/06b_lineales_cv.csv).

Lectura de los resultados:

- **Los tres modelos superan a B1 y B2, pero ninguno mejora a OLS.** En validación, Lasso queda 0.90 % por encima del RMSE de B3, Ridge 1.08 % y ElasticNet 1.47 %. Con bootstrap pareado de los juegos de validación, las tres diferencias son mayores que un error estándar (Tabla 7b.6).
- **La curva de $\alpha$ es casi plana.** En Ridge, el RMSE de la CV apenas cambia entre $\alpha = 0.001$ y $\alpha = 1000$ (de 0.143539 a 0.142495, menos que un error estándar entre folds) y crece a partir de $10^4$. En Lasso y ElasticNet el error sube con claridad desde $\alpha = 0.01$, cuando la penalización empieza a eliminar variables útiles. La regularización elegida por la CV mejora a OLS dentro de train por muy poco, y esa ventaja no se traslada al periodo de validación.
- **El sesgo no se corrige.** Todos los modelos subestiman en validación (sesgo ≈ +0.03, un poco más que B3). La regularización encoge los coeficientes hacia la media de train, que es menor que la de validación (0.764 frente a 0.815), así que no ayuda con el cambio de nivel del objetivo en el tiempo, que es el problema principal.
- **No hay sobreajuste que corregir.** Las brechas son negativas, como la de B3, porque validación es un periodo con menor dispersión del objetivo; la de los modelos regularizados es entre 0.0006 y 0.0011 menos negativa que la de OLS. Con 95 variables (101 con los indicadores de ausencia) y 20 098 juegos de entrenamiento, OLS tiene poca varianza y la penalización solo añade sesgo.

### Variables seleccionadas por Lasso y ElasticNet

La tabla de coeficientes reporta, para Lasso y ElasticNet con sus hiperparámetros elegidos, el coeficiente estandarizado de cada variable y si sobrevive (coeficiente distinto de cero). Los coeficientes están en la escala estandarizada, por lo que su magnitud indica el cambio en `y_pct_pos` asociado a una desviación estándar de la variable, manteniendo las demás constantes.

Lasso conserva 68 de las 101 columnas de entrada (las 95 variables más 6 indicadores de ausencia) y ElasticNet, 63. Por grupo, sobreviven en Lasso 27 de 44 categorías, 12 de 15 géneros, 7 de 9 variables de ficha, 7 de 8 de idiomas, 5 de 8 de precio, 5 de 7 de publisher, 4 de 5 de desarrollador y 1 de 5 de fecha. Las variables de calendario (mes, día de la semana, fin de semana) prácticamente desaparecen: el mes de lanzamiento no aporta información una vez consideradas las demás.

**Tabla 7b.4. Las 15 variables con mayor coeficiente en Lasso.**

| Variable | Grupo | Coeficiente Lasso | Coeficiente ElasticNet |
|---|---|---:|---:|
| `precio_pct_cohorte` | precio | +0.036238 | +0.021951 |
| `pub_pct_pos_previo` | publisher | +0.025333 | +0.025400 |
| `precio_es_gratis` | precio | +0.017931 | +0.018757 |
| `cat_steam_cloud` | categorias | +0.013676 | +0.013019 |
| `dev_pct_pos_previo` | desarrollador | +0.012464 | +0.012175 |
| `gen_mkt_EarlyAccess` | generos | −0.011553 | −0.011040 |
| `gen_Casual` | generos | +0.010690 | +0.010151 |
| `precio_log` | precio | −0.010438 | 0 |
| `gen_n_generos` | generos | −0.009488 | −0.008609 |
| `cat_multi_player` | categorias | −0.009337 | −0.008491 |
| `ficha_mac` | ficha | +0.008210 | +0.007823 |
| `ficha_aviso_adulto` | ficha | +0.007759 | +0.007550 |
| `idi_tiene_chino` | idiomas | +0.007640 | +0.007739 |
| `precio_rango` | precio | −0.007635 | −0.003006 |
| `cat_n_otras` | categorias | +0.007604 | +0.006491 |

Fuente: [06b_lasso_coeficientes.csv](../reports/metrics/06b_lasso_coeficientes.csv) (todas las variables, con grupo y si sobreviven en cada modelo).

Las variables de precio relativo a la cohorte y el historial de reseñas del publisher y del desarrollador encabezan la lista; también pesan la gratuidad, Steam Cloud y, en sentido negativo, el acceso anticipado y el modo multijugador. `precio_log` y `precio_pct_cohorte` están correlacionadas: Lasso conserva ambas y ElasticNet anula `precio_log` y reparte el peso en `precio_pct_cohorte`, un ejemplo de lo inestable que es la selección entre variables correlacionadas.

Esta tabla alimenta la interpretación de S2-08. Sus coeficientes describen asociaciones condicionales dentro del modelo y no deben leerse como efectos causales; además, cuando dos variables están correlacionadas, Lasso puede conservar una y descartar la otra de forma arbitraria.

### Resultados de clasificación

**Tabla 7b.5. Desempeño de la regresión logística L2 ($C = 0.1$).**

| Modelo | Conjunto | AUC | Precisión | Recall | Umbral | Prevalencia |
|---|---|---:|---:|---:|---:|---:|
| Logística L2 | Train | 0.735925 | 0.376374 | 0.742340 | 0.228128 | 0.250075 |
| Logística L2 | Valid | 0.711792 | 0.361800 | 0.743396 | 0.228128 | 0.245883 |

Fuente: [06b_lineales_clasificacion.csv](../reports/metrics/06b_lineales_clasificacion.csv) (mismas columnas del contrato de clasificación).

Referencias: la prevalencia constante obtiene un AUC de 0.5 y la cohorte previa, 0.505265 en validación ([06a_baselines_clasificacion.csv](../reports/metrics/06a_baselines_clasificacion.csv)).

La CV temporal eligió $C = 0.1$ (AUC medio 0.711632), aunque la curva es plana entre $C = 0.01$ y $C = 100$; solo $C = 0.001$ empeora con claridad. En validación, la logística alcanza un AUC de 0.712, muy por encima de las dos referencias. El umbral que maximiza F1 (0.228) queda por debajo de la prevalencia, por lo que el clasificador favorece el recall: identifica 74 % de los juegos del cuartil superior con una precisión de 36 %. La brecha de AUC entre train y validación (0.024) es pequeña.

El umbral de F1 se eligió con los mismos juegos de validación en los que se miden la precisión, el recall y el F1 de la fila `valid`, así que esas tres cifras son optimistas: es lo acordado en D-028, y la estimación sin ese sesgo es la de prueba (S2-07), con el umbral ya fijo. El AUC no depende del umbral y no tiene este sesgo.

Como en las referencias, la prevalencia de `y_bueno` es 0.25 en cada año por construcción (cuartil superior de la cohorte), así que la cohorte previa no aporta información sobre la prevalencia; la comparación útil es contra el AUC de 0.5.

### Comparación conjunta en validación

**Tabla 7b.6. Comparación de los modelos en validación.**

| Modelo | RMSE | MAE | Sesgo | Brecha | Supera B1 y B2 | Simplicidad | Seleccionado |
|---|---:|---:|---:|---:|---|---:|---|
| HGB - Gradient boosting | 0.124297 | 0.096733 | +0.013067 | +0.004172 | Sí | 4 | **Sí** |
| RF - Bosque aleatorio | 0.126017 | 0.100089 | +0.020566 | +0.029168 | Sí | 3 | No |
| B3 - OLS | 0.130139 | 0.104430 | +0.027666 | −0.011746 | Sí | 0 | No |
| Lasso | 0.131309 | 0.105748 | +0.030055 | −0.011143 | Sí | 2 | No |
| Ridge | 0.131540 | 0.105809 | +0.030331 | −0.010668 | Sí | 1 | No |
| ElasticNet | 0.132051 | 0.106484 | +0.030947 | −0.010887 | Sí | 2 | No |
| B2 - Cohorte previa | 0.136461 | 0.108944 | +0.003659 | — | No | — | — |
| B1 - Media de train | 0.145354 | 0.122433 | +0.050301 | −0.015023 | No | — | — |

Fuente: [06_comparacion_validacion.csv](../reports/metrics/06_comparacion_validacion.csv), que junta [06a_baselines.csv](../reports/metrics/06a_baselines.csv), [06b_lineales_validacion.csv](../reports/metrics/06b_lineales_validacion.csv) y [06c_arboles_validacion.csv](../reports/metrics/06c_arboles_validacion.csv) (S2-03, parámetros base).

`s2_comparar.py` aplica la regla de selección de S2-04: entre los candidatos de `config.MODELOS_CANDIDATOS` gana el de menor RMSE en validación, salvo que otro más simple (`config.ORDEN_SIMPLICIDAD`: OLS < Ridge < Lasso = ElasticNet < bosque aleatorio < gradient boosting) quede a menos de 1 error estándar. Solo compiten los candidatos que superan a B1 y B2 (columna `supera_baselines`); si ninguno los supera, el script se detiene con un error en vez de elegir uno. El error estándar es el de la diferencia de RMSE contra el mejor modelo, con bootstrap pareado de los 4 311 juegos de validación (`config.N_BOOTSTRAP_ABLACION` = 200 remuestras, las mismas para ambos modelos).

El seleccionado es **HGB**, con un RMSE 4.5 % menor que el de OLS y un sesgo menor que el de cualquier modelo lineal. Por ahora `06c` no trae predicciones de validación, así que la tabla publicada no calcula el error estándar contra HGB. Una estimación aparte, reajustando los dos modelos de árboles con los parámetros base de S2-03, da para RF una diferencia de +0.00172 con un error estándar de 0.00049, y para OLS +0.00584 con un error estándar de 0.00071. Ninguno queda a menos de 1 error estándar, por lo que la selección no cambia. Cuando S2-03 publique `06c_predicciones_valid.csv`, la tabla incluirá estas columnas. Mientras tanto, la tabla publicada se generó con `--provisional` (columna `provisional` = True) y no sirve para congelar `candidato-v1`: sin esa bandera, `s2_comparar.py` se detiene si falta `06c_arboles_validacion.csv` o si algún candidato no tiene predicciones de validación.

Si dos familias quedan a menos de 1 error estándar del mejor, la regla de S2-04 ajusta las dos con `config.N_ITER_BUSQUEDA // 2` iteraciones cada una; ese reparto lo hace `s2_04_ajuste.py` a partir de la columna `dentro_1ee`.

Entre los modelos lineales, las diferencias de Lasso, Ridge y ElasticNet contra OLS (+0.00117, +0.00140 y +0.00191) también superan un error estándar (0.00023, 0.00018 y 0.00031). El error estándar pareado es pequeño porque los modelos lineales hacen predicciones muy parecidas.

### Conclusiones de los modelos lineales

- Con esta muestra y estas variables, **la regularización no mejora la generalización**: OLS sigue siendo el mejor modelo lineal en validación, y Ridge, Lasso y ElasticNet quedan entre 0.9 % y 1.5 % por encima de su RMSE.
- El límite de los modelos lineales es el sesgo, no la varianza: todos subestiman en validación (≈ +0.03) porque el nivel de `y_pct_pos` sube con el tiempo. Esto apoya reajustar el modelo final con train ∪ validación (D-025) y probar modelos no lineales (S2-03).
- Lasso aporta interpretación más que precisión: conserva 68 de 101 columnas, descarta el calendario de lanzamiento y destaca el precio relativo, el historial del publisher y del desarrollador, la gratuidad y Steam Cloud. Esto alimenta S2-08.
- La logística L2 discrimina bien el cuartil superior (AUC 0.712 en validación) y es la referencia para el clasificador de S2-09.
- En la comparación conjunta, los árboles superan a todos los modelos lineales y HGB pasa a S2-04 como modelo por ajustar.

### Reproducibilidad

Los resultados de esta sección se generan desde la raíz del repositorio con:

```bash
python scripts/s2_02_lineales.py
python scripts/s2_comparar.py                 # definitiva: exige 06c y predicciones de todos los candidatos
python scripts/s2_comparar.py --provisional   # mientras 06c no traiga predicciones de validación
```

Archivos generados:

- `reports/metrics/06b_lineales_validacion.csv`: métricas de regresión, hiperparámetros, brecha y comparación con los baselines.
- `reports/metrics/06b_lineales_clasificacion.csv`: métricas de la logística.
- `reports/metrics/06b_lineales_cv.csv`: bitácora de la validación cruzada temporal (todas las combinaciones, con el valor de cada fold).
- `reports/metrics/06b_lasso_coeficientes.csv`: coeficientes de Lasso y ElasticNet.
- `reports/metrics/06b_predicciones_valid.csv`: predicciones de validación de OLS y de los modelos regularizados (para el bootstrap de `s2_comparar.py`).
- `reports/metrics/06_comparacion_validacion.csv`: comparación conjunta y regla de selección.
- `reports/figures/06b_lineales_alpha.png`: Figura 7b.1.

`s2_02_lineales.py` tarda alrededor de 100 segundos con la muestra real (criterio de aceptación: menos de 5 minutos). `s2_comparar.py` necesita que antes se haya corrido `s2_01_baselines.py`.

La presentación de los resultados está en el notebook [06b_modelos_lineales.ipynb](../notebooks/06b_modelos_lineales.ipynb).

## Ajuste de hiperparámetros

### Objetivo

Convertir la comparación de modelos en un **modelo candidato** con hiperparámetros congelados (`config.PARAMS_CANDIDATO`, etiqueta `candidato-v1`), que usan la ablación (S2-05, S2-06), la evaluación final en prueba (S2-07) y la interpretación (S2-08). Todo se decide con train y validación; la prueba no se abre (D-024).

### Elección del modelo que se ajusta

`s2_04_ajuste.py` aplica la regla de selección de S2-04 a los candidatos de `config.MODELOS_CANDIDATOS` que superan a B1 y B2: gana el de menor RMSE en validación, salvo que otro más simple quede a menos de 1 error estándar de la diferencia (bootstrap pareado con las mismas `config.N_BOOTSTRAP_ABLACION` = 200 remuestras para ambos modelos). Como `06c` todavía no publica predicciones de validación, el script reajusta RF y HGB con `config.PARAMS_BASE` en train y comprueba que reproducen el RMSE de `06c_arboles_validacion.csv` (diferencia menor que $10^{-9}$) antes de usarlas. Así, a diferencia de la tabla provisional de `06_comparacion_validacion.csv`, todos los candidatos tienen su error estándar.

**Tabla 7b.7.** Regla de selección en validación (4,311 juegos). $\Delta$RMSE es la diferencia contra HGB; EE es su error estándar con bootstrap por juego (el de la regla) y EE dev, con bootstrap por desarrollador (robustez).

| Modelo | RMSE valid | Supera B1 y B2 | $\Delta$RMSE vs. HGB | EE | EE dev | Dentro de 1 EE |
|---|---:|:---:|---:|---:|---:|:---:|
| HGB - Gradient boosting | 0.124297 | Sí | 0 | — | — | **Seleccionado** |
| RF - Bosque aleatorio | 0.126017 | Sí | +0.00172 | 0.00049 | 0.00060 | No |
| B3 - OLS | 0.130139 | Sí | +0.00584 | 0.00071 | 0.00102 | No |
| Lasso | 0.131309 | Sí | +0.00701 | 0.00071 | 0.00105 | No |
| Ridge | 0.131540 | Sí | +0.00724 | 0.00073 | 0.00104 | No |
| ElasticNet | 0.132051 | Sí | +0.00775 | 0.00073 | 0.00107 | No |
| B2 - Cohorte previa | 0.136461 | — | — | — | — | — |
| B1 - Media de train | 0.145354 | — | — | — | — | — |

Fuente: [07_seleccion.csv](../reports/metrics/07_seleccion.csv).

**Robustez con bootstrap por desarrollador.** La regla usa el bootstrap por juego, pero los juegos de un mismo desarrollador no son independientes. Con `grupos_desarrollador.parquet` (S2-00; 3,633 desarrolladores en validación) el mismo contraste remuestrea desarrolladores completos (`errorEstandarDiferencia(..., grupos=...)`, columna `ee_delta_dev`). Los errores estándar suben entre 20 % y 50 %, pero ningún candidato entra en la franja de 1 EE (columna `dentro_1ee_dev`): RF queda a 2.9 EE y OLS a 5.7 EE. La selección de HGB se sostiene, igual que la conclusión de S2-02 de que ninguna regularización mejora a OLS (revisión de #79).

HGB queda por delante de RF por 3.5 errores estándar y de OLS por 8, así que ningún modelo más simple entra en la franja de 1 EE y no hay empate entre familias: HGB recibe las `config.N_ITER_BUSQUEDA` = 40 iteraciones completas (con empate entre Lasso y ElasticNet, la única pareja con la misma simplicidad, cada uno recibiría 20; `ajuste.modelosPorAjustar`).

### Búsqueda aleatoria

`ajuste.buscarHiperparametros` usa `RandomizedSearchCV` (búsqueda aleatoria, porque el espacio de cinco hiperparámetros es demasiado grande para una rejilla) con el espacio `config.ESPACIO_BUSQUEDA["hgb"]`: `learning_rate` log-uniforme entre 0.02 y 0.2, `max_iter` en {200, 400, 800}, `max_leaf_nodes` en {15, 31, 63}, `min_samples_leaf` en {20, 50, 100} y `l2_regularization` en {0, 0.1, 1, 10}. Cada combinación se evalúa con los cinco folds de `cvTemporal` **solo dentro de train** (la función falla si recibe filas de validación o de prueba), con `scoring="neg_root_mean_squared_error"` y `random_state = config.SEMILLA`. La bitácora guarda las 40 combinaciones, con el RMSE de cada fold, su media y desviación, el RMSE de train y el tiempo de ajuste.

**Tabla 7b.8.** Las cinco mejores combinaciones de la búsqueda (RMSE medio de la CV temporal en train).

| Rango | `learning_rate` | `max_iter` | `max_leaf_nodes` | `min_samples_leaf` | `l2_regularization` | RMSE CV | DE entre folds |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.0258 | 200 | 63 | 100 | 1.0 | 0.14038 | 0.00796 |
| 2 | 0.0660 | 200 | 15 | 50 | 10.0 | 0.14058 | 0.00824 |
| 3 | 0.0396 | 200 | 15 | 20 | 0.0 | 0.14064 | 0.00729 |
| 4 | 0.0207 | 400 | 63 | 100 | 0.0 | 0.14073 | 0.00858 |
| 5 | 0.0255 | 400 | 31 | 100 | 0.0 | 0.14090 | 0.00854 |

Fuente: [07_bitacora_busqueda.csv](../reports/metrics/07_bitacora_busqueda.csv) (40 filas).

La superficie es plana: las 40 combinaciones van de 0.1404 a 0.1550 y las mejores cinco caben en 0.0005, una fracción pequeña de la desviación entre folds (≈ 0.008). Las mejores comparten un aprendizaje más lento que la base (`learning_rate` de 0.02 a 0.07, contra 0.05) con 200 o 400 iteraciones y, en tres de las cinco, hojas de al menos 100 juegos (`min_samples_leaf` = 100). El RMSE de la CV temporal (≈ 0.14) es mayor que el de validación (0.124) porque los primeros folds entrenan con pocos años antiguos y predicen años con otra distribución; sirve para ordenar combinaciones, no como estimación del error.

### Confirmación en validación

La mejor combinación se reajusta con todo train y se compara en validación contra HGB con `config.PARAMS_BASE["hgb"]` (`learning_rate` = 0.05, `max_iter` = 300, `max_leaf_nodes` = 31, `min_samples_leaf` = 50, `l2_regularization` = 1). Para no sobreajustar a la validación cruzada, el ajuste solo se acepta si mejora el RMSE de validación por más de 1 error estándar de la diferencia (`ajuste.compararAjuste`).

**Tabla 7b.9.** Confirmación del ajuste de HGB en validación.

| | RMSE valid |
|---|---:|
| HGB base (`PARAMS_BASE`) | 0.124297 |
| HGB con la mejor combinación de la búsqueda | 0.124077 |
| Mejora | 0.00022 |
| Error estándar de la mejora (por juego, el de la regla) | 0.00027 |
| Error estándar de la mejora (por desarrollador) | 0.00045 |
| ¿Se acepta el ajuste? | **No** (0.00022 < 1 EE con ambos) |

Fuente: [07_candidato.csv](../reports/metrics/07_candidato.csv).

La búsqueda no mejora al modelo base de forma distinguible del ruido de muestreo de validación, así que **se congelan los parámetros base**. Es el mismo resultado que obtuvo S2-09 con el clasificador (el ajuste no mejoró el AUC de HGB; ver `docs/07d-clasificacion.md`, #80). El candidato supera con holgura a B1 (0.145) y B2 (0.136) en validación, que es el criterio de aceptación de S2-04.

### Curva de validación

**Figura 7b.2.** RMSE medio de los cinco folds de `cvTemporal` según `max_iter`, con los demás hiperparámetros fijos en los congelados (barras: ±1 desviación estándar entre folds; línea punteada: valor congelado, 300).

![Curva de validación de HGB](../reports/figures/07_curva_validacion.png)

Fuente: [07_curva_validacion.csv](../reports/metrics/07_curva_validacion.csv).

`max_iter` (número de árboles del boosting) es el hiperparámetro que controla la complejidad (`config.CURVA_VALIDACION`). La curva muestra el compromiso sesgo–varianza:

- **Sesgo.** Con 50 árboles el RMSE de train (0.139) casi iguala al de la CV (0.142): el modelo es demasiado simple y no aprovecha lo que hay en los datos.
- **Varianza.** Con más árboles el RMSE de train baja sin parar (0.113 con 300, 0.069 con 1,600), pero el de la CV deja de bajar hacia los 100 árboles (0.1407) y luego sube (0.147 con 1,600): a partir de ahí el modelo memoriza train.
- **Valor congelado.** Con 300 árboles la CV da 0.1417, apenas 0.001 por encima del mínimo, una diferencia muy menor que la desviación entre folds (≈ 0.009). Los folds de la CV entrenan con menos datos que el modelo final (que usa todo train), y con más datos el óptimo se desplaza hacia más iteraciones; por eso en validación el modelo base no pierde contra las combinaciones con menos árboles.

### Modelo congelado

```python
PARAMS_CANDIDATO = {"modelo": "hgb", "params": {}}   # {} = PARAMS_BASE["hgb"]
PARAMS_CLASIFICADOR = {"modelo": "hgb", "params": {}, "umbral": 0.25498891091928716}   # S2-09 (#80)
```

`params` sustituye a `config.PARAMS_BASE[modelo]`; un diccionario vacío significa los parámetros base. `PARAMS_CLASIFICADOR` es la propuesta de S2-09 (HGB base, umbral que maximiza F1 en validación, D-028). A partir de la etiqueta `candidato-v1` nadie cambia parámetros; según D-025, el modelo final se reajusta con train ∪ validación antes de evaluarse una sola vez en prueba (S2-07).

### Sensibilidad a la CV temporal sin días partidos (#85)

La versión de `cvTemporal` con la que se congeló `candidato-v1` cortaba los folds por posición (`TimeSeriesSplit`), y en la muestra real cuatro de los cinco cortes partían un día: 43 juegos lanzados la misma fecha quedaban unos en el train del fold y otros en su validación (2015-02-23, 2017-12-08, 2019-03-28 y 2020-08-03). La versión corregida mueve cada corte al final del día; los folds cambian en 13 juegos como máximo y ya no comparten ninguna fecha.

Para medir el efecto, `s2_04_ajuste.py` se corrió dos veces en la misma máquina, con la `cvTemporal` anterior y con la corregida, sin cambiar nada más (misma semilla, mismo espacio de búsqueda y 40 combinaciones). Las dos corridas se comparan entre sí y no contra los archivos de `reports/metrics/`: en esa máquina el reajuste de RF y HGB base difiere de `06c` en 0.000024 y 0.000003 de RMSE por la versión de scikit-learn (1.10.0; D-037), una diferencia ajena a la CV.

**Tabla 7b.10.** S2-04 con la `cvTemporal` anterior y con la corregida (misma máquina).

| | CV anterior | CV corregida |
|---|---:|---:|
| Modelo seleccionado | HGB | HGB |
| Mejor combinación de la búsqueda | la de la Tabla 7b.8 | la misma |
| RMSE de CV de la mejor combinación | 0.140385 | 0.140321 |
| RMSE valid, HGB base | 0.124293 | 0.124293 |
| RMSE valid, HGB con la búsqueda | 0.124077 | 0.124077 |
| Mejora / error estándar | 0.000216 / 0.000268 | 0.000216 / 0.000268 |
| ¿Se usa el ajuste? | No | No |
| RMSE de CV del candidato (`max_iter` = 300) | 0.141673 | 0.141835 |
| Mínimo de la curva de `max_iter` | 100 (0.140713) | 100 (0.140676) |

La decisión no cambia: el candidato sigue siendo HGB con `PARAMS_BASE` y `candidato-v1` no se toca. Las cinco mejores combinaciones son las mismas en ambas corridas (solo se reordenan del tercer al quinto lugar, con diferencias menores a 0.0003), el RMSE de CV del candidato sube 0.00016 (alrededor de 1/60 de la desviación entre folds, ≈ 0.0096) y la curva de `max_iter` conserva su forma, con diferencias menores a 0.0005 en cada punto. El RMSE de validación no cambia porque no depende de la CV.

Los archivos de `reports/metrics/07_*.csv` y la Figura 7b.2 siguen siendo los de la corrida congelada. La elección de la regularización de S2-02 (`06b_lineales_cv.csv`) y el ajuste reducido del clasificador de S2-09 también usan `cvTemporal`; no se volvieron a correr, y dado el tamaño del efecto en S2-04 no se espera que cambien sus decisiones.

### Reproducibilidad del ajuste

```bash
python scripts/s2_04_ajuste.py
```

Necesita antes `s2_01_baselines.py`, `s2_02_lineales.py`, `s2_03_arboles.py` y `python -m steam_exito.pipeline` (para `grupos_desarrollador.parquet`). Tarda unos 10 minutos con la muestra real en dos núcleos (la búsqueda son 200 ajustes de HGB). Dos corridas con la misma semilla dan la misma bitácora (las 40 combinaciones y sus RMSE) y los mismos parámetros.

Archivos generados:

- `reports/metrics/07_seleccion.csv`: regla de selección con error estándar para todos los candidatos (por juego y por desarrollador).
- `reports/metrics/07_bitacora_busqueda.csv`: todas las combinaciones de la búsqueda.
- `reports/metrics/07_candidato.csv`: confirmación en validación y parámetros congelados.
- `reports/metrics/07_curva_validacion.csv` y `reports/figures/07_curva_validacion.png`: Figura 7b.2.
- `reports/metrics/07_predicciones_valid.csv`: predicciones de validación de HGB base y ajustado.

La presentación está en el notebook [07_ajuste_hiperparametros.ipynb](../notebooks/07_ajuste_hiperparametros.ipynb).
