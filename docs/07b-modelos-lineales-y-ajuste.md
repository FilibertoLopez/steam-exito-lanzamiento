---
titulo: Modelos lineales y ajuste de hiperparámetros
estado: borrador
notebook: notebooks/06b_modelos_lineales.ipynb
---

# Modelos lineales y ajuste de hiperparámetros

Esta sección documenta los modelos lineales regularizados del Sprint 2 (S2-02) y, más adelante, el ajuste de hiperparámetros del modelo candidato (S2-04). Todos los modelos se evalúan con el marco común descrito en [07-exploracion-modelos.md](07-exploracion-modelos.md): la misma muestra, la misma partición temporal, las mismas métricas y los mismos modelos base.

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

El valor de $\alpha$ (y de `l1_ratio` en ElasticNet) se elige con validación cruzada temporal **dentro de entrenamiento**, mediante `cvTemporal()` con `config.CV_TEMPORAL_SPLITS` divisiones (cinco ventanas de entrenamiento crecientes). Para cada combinación de la rejilla se calcula el RMSE medio de los cinco folds y se elige la de menor RMSE medio.

**Tabla 7b.1. Rejillas de hiperparámetros de los modelos lineales.**

| Modelo | Hiperparámetro | Valores evaluados | Valor base |
|---|---|---|---:|
| Ridge | `alpha` | 0.001, 0.01, 0.1, 1, 10, 100, 1000 | 1.0 |
| Lasso | `alpha` | 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1 | 0.001 |
| ElasticNet | `alpha` | 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1 | 0.001 |
| ElasticNet | `l1_ratio` | 0.1, 0.3, 0.5, 0.7, 0.9 | 0.5 |
| Logística | `C` | 0.001, 0.01, 0.1, 1, 10, 100 | 1.0 |

Fuente: `config.ALPHAS_RIDGE`, `config.ALPHAS_LASSO`, `config.L1_RATIOS`, `config.CS_LOGISTICA` y `config.PARAMS_BASE` en [config.py](../src/steam_exito/config.py).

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

> [!todo] Pendiente
> Completar con `reports/metrics/06b_lineales_validacion.csv`, generado por `python scripts/s2_02_lineales.py`.

**Tabla 7b.3. Desempeño de los modelos lineales regularizados.**

| Modelo | Hiperparámetros elegidos | Conjunto | RMSE | MAE | Sesgo | Brecha | Supera B1 y B2 | Supera B3 |
|---|---|---|---:|---:|---:|---:|---|---|
| Ridge | Pendiente | Train | | | | | | |
| Ridge | Pendiente | Valid | | | | | | |
| Lasso | Pendiente | Train | | | | | | |
| Lasso | Pendiente | Valid | | | | | | |
| ElasticNet | Pendiente | Train | | | | | | |
| ElasticNet | Pendiente | Valid | | | | | | |

Fuente: [06b_lineales_validacion.csv](../reports/metrics/06b_lineales_validacion.csv).

**Figura 7b.1. RMSE medio de la validación cruzada temporal según $\alpha$.**

Pendiente (figura propuesta): `reports/figures/06b_lineales_alpha.png`.

Puntos a discutir cuando estén los resultados:

- Si algún modelo regularizado mejora a OLS en validación o si las diferencias son marginales.
- La forma de la curva de $\alpha$: dónde empieza a crecer el error por exceso de regularización.
- El sesgo en validación: si la regularización corrige o acentúa la subestimación observada en B1 y B3.
- La brecha train–validación de cada modelo frente a la de OLS.

### Variables seleccionadas por Lasso y ElasticNet

> [!todo] Pendiente
> Completar con `reports/metrics/06b_lasso_coeficientes.csv`.

La tabla de coeficientes reporta, para Lasso y ElasticNet con sus hiperparámetros elegidos, el coeficiente estandarizado de cada variable y si sobrevive (coeficiente distinto de cero). Los coeficientes están en la escala estandarizada, por lo que su magnitud indica el cambio en `y_pct_pos` asociado a una desviación estándar de la variable, manteniendo las demás constantes.

**Tabla 7b.4. Variables con coeficiente distinto de cero.**

| Variable | Grupo | Coeficiente Lasso | Coeficiente ElasticNet |
|---|---|---:|---:|
| Pendiente | | | |

Fuente: [06b_lasso_coeficientes.csv](../reports/metrics/06b_lasso_coeficientes.csv).

Esta tabla alimenta la interpretación de S2-08. Sus coeficientes describen asociaciones condicionales dentro del modelo y no deben leerse como efectos causales; además, cuando dos variables están correlacionadas, Lasso puede conservar una y descartar la otra de forma arbitraria.

### Resultados de clasificación

> [!todo] Pendiente
> Completar con las filas de la regresión logística en `06b_lineales_validacion.csv` (o en un CSV de clasificación con las columnas del contrato).

**Tabla 7b.5. Desempeño de la regresión logística.**

| Modelo | Conjunto | AUC | Precisión | Recall | Umbral | Prevalencia |
|---|---|---:|---:|---:|---:|---:|
| Logística L2 | Train | | | | | |
| Logística L2 | Valid | | | | | |

Fuente: Pendiente.

Referencias: la prevalencia constante obtiene un AUC de 0.5 y la cohorte previa, 0.505265 en validación ([06a_baselines_clasificacion.csv](../reports/metrics/06a_baselines_clasificacion.csv)).

### Comparación conjunta en validación

> [!todo] Pendiente
> Completar con `reports/metrics/06_comparacion_validacion.csv`, generado por `python scripts/s2_comparar.py` una vez que existan `06a`, `06b` y `06c` (modelos de árboles, S2-03).

**Tabla 7b.6. Comparación de todos los modelos en validación.**

| Modelo | RMSE | MAE | Sesgo | Brecha | Supera B1 y B2 |
|---|---:|---:|---:|---:|---|
| Pendiente | | | | | |

Fuente: [06_comparacion_validacion.csv](../reports/metrics/06_comparacion_validacion.csv).

La regla de selección que aplica `s2_comparar.py` se describe en la sección de ajuste de hiperparámetros.

### Conclusiones de los modelos lineales

Pendiente.

### Reproducibilidad

Los resultados de esta sección se generan desde la raíz del repositorio con:

```bash
python scripts/s2_02_lineales.py
python scripts/s2_comparar.py
```

Archivos generados:

- `reports/metrics/06b_lineales_validacion.csv`
- `reports/metrics/06b_lasso_coeficientes.csv`
- `reports/metrics/06_comparacion_validacion.csv`
- `reports/figures/06b_lineales_alpha.png`

La presentación de los resultados está en el notebook [06b_modelos_lineales.ipynb](../notebooks/06b_modelos_lineales.ipynb).

## Ajuste de hiperparámetros

_Pendiente (S2-04)._
