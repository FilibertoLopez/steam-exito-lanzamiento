---
id: 0005
estado: aceptada
fecha: 2026-12-06
sesiones: []
acuerdos: [D-023, D-024, D-025, D-026, D-028]
---

# 0005 Protocolo de modelado

## Contexto

El [plan del Sprint 2](../equipo/sprint-2-tareas.md#6-decisiones-del-protocolo-de-modelado-nota-0005) propuso cinco reglas para que todos los modelos se construyan, se comparen y se evalúen igual: D-023, D-024, D-025, D-026 y D-028 (D-027, la definición de Pre\*, se aprobó aparte el 2026-12-03). Debían confirmarse en la reunión de arranque del 2026-12-02, que no se hizo; S2-01, S2-02 y S2-03 ya las aplicaban como propuesta.

Se aprobaron el 2026-12-06 por consulta escrita al equipo. Alejandra aprobó con dos precisiones (umbral fijo en D-025 y error estándar de la diferencia, por desarrollador, en D-026); Diana y Luis aprobaron la versión con esas precisiones.

## Decisión

### D-023. Baseline de cohorte previa (B2)

La predicción para un juego del año *Y* es la media de `y_pct_pos` de los juegos del año *Y*−1, usando **solo juegos de conjuntos anteriores al evaluado**: train para evaluar en validación; train ∪ validación para evaluar en prueba. Si ese año no tiene juegos permitidos, se usa el último año disponible.

Por qué: usar todos los juegos de *Y*−1 metería objetivos de la prueba (desde 2023-08-03) en el baseline de los juegos de 2024.

Consecuencia conocida: los juegos de 2023 en validación (35 %) usan la media de 2021, porque train no tiene juegos de 2022. Implementado en `baselines.baselineCohortePrevia` (S2-01, #77).

### D-024. Protocolo de selección

Todo ajuste y toda comparación se hacen en validación (y en validación hacia adelante dentro de train, con `cvTemporal`). La partición de prueba **no existe** en los objetos de datos (`prepararDatos(incluirPrueba=False)`) y se abre una sola vez en S2-07.

Por qué: es el principio rector del equipo y lo exige §3.5 de los lineamientos. Una prueba de arquitectura falla si `incluirPrueba=True` aparece fuera de S2-07 y S2-08.

### D-025. Modelo final

Con los hiperparámetros y las variables congelados (`PARAMS_CANDIDATO`, `GRUPOS_FINALES`), el modelo se **reajusta con train ∪ validación** antes de evaluarlo en prueba.

**El umbral de clasificación queda fijo como salió en validación** (`config.PARAMS_CLASIFICADOR["umbral"]`) y no se vuelve a elegir después del reajuste.

Por qué: la media de `y_pct_pos` sube con el tiempo (0.764 en train, 0.815 en validación, 0.831 en prueba) y todos los modelos subestiman en validación (sesgo de +0.013 a +0.031, ver [07b](../07b-modelos-lineales-y-ajuste.md)); incluir validación acerca el modelo al periodo de prueba. El umbral no puede volver a elegirse sin usar datos con los que ya se ajustó el modelo.

Limitación para el reporte: el umbral se eligió con el modelo ajustado solo con train; al reajustar, las probabilidades pueden desplazarse y la precisión y el recall en prueba pueden diferir de los de validación.

### D-026. Regla de ablación

Un grupo de variables se **elimina** del modelo final si quitarlo no empeora el RMSE de validación en más de 1 error estándar:

$$
\Delta RMSE = RMSE_{\text{sin el grupo}} - RMSE_{\text{modelo completo}}, \qquad \text{se elimina si } \Delta RMSE \le EE(\Delta RMSE)
$$

- $EE(\Delta RMSE)$ es la desviación estándar de $\Delta RMSE$ en `config.N_BOOTSTRAP_ABLACION` (200) remuestras de validación, **las mismas remuestras para ambos modelos** (bootstrap pareado).
- El bootstrap es **por desarrollador**, como en S2-07: se remuestrean desarrolladores con reemplazo y entran todos sus juegos de validación. El grupo de un juego es su primer desarrollador listado; un juego sin desarrollador forma su propio grupo. Los grupos están en `data/processed/grupos_desarrollador.parquet` (S2-00).
- Si `grupos_desarrollador.parquet` no está en `main` el lunes 7 a las 12:00, la ablación usa bootstrap por juego y se reporta como limitación.
- La decisión se toma el lunes 7 de diciembre a las 14:00 y queda en `config.GRUPOS_FINALES`. La ablación completa se reporta siempre.

Por qué: criterio de parsimonia (§6 de los lineamientos: «entre más minimalista, mejor») fijado antes de ver los resultados. El error estándar de la diferencia pareada es mucho menor que el de cada RMSE por separado, porque ambos modelos se evalúan con los mismos juegos; remuestrear por desarrollador respeta que sus juegos no son independientes.

### D-028. Clasificación (`y_bueno`)

El umbral de decisión es el que maximiza F1 en validación (`metricas.umbralF1`). Se reportan AUC, precisión y recall; el baseline es la prevalencia (AUC 0.5).

Por qué: métricas fijas para todos los modelos de clasificación.

Limitación para el reporte: como el umbral se elige en validación, la precisión y el recall de validación son optimistas; la medición sin ese sesgo es la de prueba (S2-07), con el umbral fijo de D-025.

## Consecuencias

- `config.PARAMS_CLASIFICADOR` (S2-09) guarda el umbral, y S2-07 lo usa sin cambiarlo.
- `ajuste.errorEstandarDiferencia` (S2-02, #79) calcula el bootstrap pareado y debe aceptar grupos para el remuestreo por desarrollador; `ablacion()` de S2-05 y S2-06 lo usa.
- S2-00 debe generar `grupos_desarrollador.parquet` en el pipeline antes del lunes 7 a las 12:00.
- El reporte (§8 y §10) describe B2, el protocolo de validación, el reajuste final y las dos limitaciones de umbral.
