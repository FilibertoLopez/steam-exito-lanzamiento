---
titulo: Clasificación secundaria (y_bueno)
estado: borrador
responsable: Alejandra
tarea: S2-09 (issue #55)
notebook: notebooks/06d_clasificacion.ipynb
script: scripts/s2_09_clasificacion.py
---

# Clasificación secundaria: `y_bueno`

> Borrador para el reporte (sección de metodología y resultados, objetivo secundario). Toda cifra sale de `reports/metrics/06d_*`; si se vuelve a correr el script, se actualiza aquí.

## Planteamiento

El objetivo secundario es `y_bueno`: vale 1 si el juego queda en el cuartil superior de `y_pct_pos` de su cohorte de lanzamiento (`config.CUANTIL_BUENO` = 0.75; D-003). Es una pregunta más fácil de explicar a un inversionista que la regresión: *¿qué probabilidad tiene este juego de quedar entre el 25 % mejor valorado de su año?* En validación la prevalencia es 0.246.

Las métricas son fijas (D-028): AUC, precisión y recall, con el umbral de decisión que maximiza F1 **en validación**. Todo se ajusta con train; la partición de prueba no existe en esta etapa (`prepararDatos(incluirPrueba=False)`, D-024).

## Modelos

- **Baselines (S2-01, D-023):** prevalencia constante de train (AUC = 0.5) y prevalencia de la cohorte del año anterior calculada solo con train.
- **Regresión logística L2** (`modelos_lineales.construirLogistica`, S2-02): imputación por mediana con indicador y estandarización dentro del `Pipeline`.
- **Bosque aleatorio** (`RandomForestClassifier`) con imputación dentro del `Pipeline`, y **gradient boosting por histogramas** (`HistGradientBoostingClassifier`, NaN nativos, `early_stopping=False`). Ambos con `config.PARAMS_BASE` y `random_state=config.SEMILLA`; los árboles no se escalan porque son invariantes a la escala.

**Regla de elección (fijada antes de ver resultados):** mayor AUC de validación entre los modelos que superan a ambos baselines; si otro modelo queda a ≤ 1 error estándar de la diferencia pareada de AUC, gana el más simple (logística < RF < HGB). El error estándar se estima con `config.N_BOOTSTRAP_ABLACION` = 200 remuestras bootstrap de juegos, las mismas para todos los modelos.

**Ajuste reducido:** búsqueda aleatoria de `config.N_ITER_BUSQUEDA_CLASIF` = 20 combinaciones sobre `config.ESPACIO_BUSQUEDA` (el mismo espacio que S2-04), con validación temporal hacia adelante **dentro de train** (`cvTemporal`, 5 cortes) y `scoring="roc_auc"`. Los parámetros ajustados solo sustituyen a los base si mejoran el AUC de validación por más de 1 error estándar.

## Resultados en validación

**Tabla 7d.1.** Clasificadores de `y_bueno` en validación (n = 4,311; prevalencia 0.246). Umbral = máximo F1 en validación. Fuente: `06d_clasificacion_validacion.csv` y `06d_clasificacion_diagnostico.csv`.

| Modelo | AUC | EE AUC | Precisión | Recall | F1 | Umbral | AUC train − valid |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Prevalencia constante | 0.500 | — | 0.246 | 1.000 | 0.395 | 0.250 | — |
| Prevalencia cohorte previa | 0.505 | — | 0.246 | 1.000 | 0.395 | 0.247 | — |
| Logística L2 ¹ | 0.712 | 0.008 | 0.368 | 0.726 | 0.488 | 0.236 | 0.024 |
| Random Forest | 0.716 | 0.009 | 0.383 | 0.681 | 0.490 | 0.278 | 0.273 |
| **HGB (base, elegido)** | **0.735** | 0.008 | 0.398 | 0.685 | 0.503 | 0.255 | 0.155 |
| HGB ajustado | 0.731 | 0.008 | 0.424 | 0.607 | 0.499 | 0.300 | 0.171 |

¹ La logística se evaluó con la rama del PR #79 (S2-02), que aún no está en `main`; su fila entra al CSV cuando ese PR se fusione y se vuelva a correr el script. No cambia la elección.

**Figura 7d.1** (`reports/figures/06d_curvas_roc.png`): curvas ROC en validación. **Figura 7d.2** (`reports/figures/06d_curvas_pr.png`): curvas precisión–recall, con el punto del umbral F1 de cada modelo y la prevalencia como referencia.

## Interpretación

1. **Las variables previas al lanzamiento sí separan a los juegos del cuartil superior.** Los tres modelos superan con holgura a ambos baselines (AUC 0.71–0.73 contra 0.50).
2. **HGB es el clasificador elegido.** Su ventaja sobre RF (0.018) y sobre la logística (0.022) es mayor que el error estándar de la diferencia pareada (≈ 0.005), así que la regla de simplicidad no lo cambia.
3. **El ajuste no mejoró al modelo base.** La mejor combinación de la búsqueda alcanzó AUC ≈ 0.719 en la validación temporal dentro de train, pero en validación quedó en 0.731, por debajo del base. Se conservan los parámetros base, lo que también evita sobreajustar a la CV.
4. **Sesgo y varianza.** RF casi memoriza train (AUC 0.99) y tiene la brecha más grande; la logística casi no tiene brecha pero tiene menor AUC; HGB queda en medio.
5. **Lectura de negocio.** Con el umbral elegido, el modelo marca como "prometedores" a un grupo en el que ≈ 40 % sí llega al cuartil superior (contra 25 % al azar), y recupera ≈ 68 % de los juegos que sí llegan.

## Propuesta para `config.PARAMS_CLASIFICADOR`

Fuente: `reports/metrics/06d_params_clasificador.json`.

```python
PARAMS_CLASIFICADOR = {"modelo": "hgb", "params": {}, "umbral": 0.25498891091928716}
```

`params` vacío = `config.PARAMS_BASE["hgb"]`. S2-07 reconstruye el modelo con `modelos_clasificacion.construirClasificador(modelo, **params)`, lo reajusta con train ∪ validación (D-025) y usa este umbral sin volver a elegirlo.

## Limitaciones

- La precisión, el recall y el F1 de validación son **optimistas**, porque el umbral se eligió en ese mismo conjunto (D-028). La cifra no sesgada saldrá de la prueba (S2-07).
- El umbral queda fijo al reajustar con train ∪ validación (D-025), aunque la prevalencia y la calibración pueden moverse con el tiempo.
- El error estándar del AUC remuestrea juegos, no desarrolladores (`grupos_desarrollador.parquet` aún no está en `main`), por lo que puede subestimar la incertidumbre.
- Este análisis incluye las variables Pre\* (D-010, D-027); su ablación es S2-05.
