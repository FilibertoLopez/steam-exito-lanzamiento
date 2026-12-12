---
titulo: Sprint 2 — Modelado baseline, modelos, ajuste, ablación, evaluación final e interpretación
ubicacion: docs/equipo/sprint-2-tareas.md
periodo: 2026-12-01 a 2026-12-10
actualizado: 2026-12-01
---

# Sprint 2: modelado

**Meta:** que el jueves 10 de diciembre existan, en `main`, un modelo candidato congelado, su comparación contra los dos baselines, las ablaciones (con y sin Pre\*, con y sin historial de desarrollador y publisher), la evaluación final en prueba (una sola vez) y la interpretación de H1 a H6, con todo el código reproducible. El Sprint 3 (reporte, repositorio y presentación) arranca el viernes 11.

> **Cierre previo del Sprint 1.** Este sprint depende de que `main` tenga S1-07, S1-08 y la integración S1-14. Ver S2-00 y los riesgos.
>
> **Fechas.** La entrega del reporte, del repositorio y del archivo `.pptx` de la presentación es el **domingo 13 de diciembre, a más tardar a las 11:59 p. m.** (D-032, confirmada el 2026-12-03; los lineamientos decían martes 8). La presentación es el martes 15 de diciembre, de 10:00 a 12:45, en el salón 111 de Río Hondo (A-022). Para que el reporte no espere al final, cada quien redacta su sección en `docs/` al terminar su tarea.

## 1. Principios (no se negocian)

1. **El conjunto de prueba se usa una sola vez**, con el modelo ya congelado. Todo el ajuste se hace en validación. En el código, la prueba ni siquiera existe en los objetos de datos hasta S2-07 (`prepararDatos(incluirPrueba=False)`).
2. **Todo modelo debe superar los dos baselines:** la media del entrenamiento (RMSE 0.150 y sesgo +0.067 en prueba, según la decisión 0003; se reconfirma en S2-07) y la media de la cohorte del año anterior (D-023).
3. **Métricas fijas para todos:** `y_pct_pos` → RMSE, MAE y sesgo (media de y − ŷ); `y_bueno` → AUC, precisión y recall.
4. **Un dueño por archivo, misma semilla (`config.SEMILLA`) y parámetros en `config.py`**, igual que en el Sprint 1.
5. **Ni el año ni la antigüedad son variables** (D-013) y la lista de predictores se arma solo por prefijo (`gen_`, `cat_`, …). `name`, `app_id`, `release_date` y cualquier `y_*` nunca entran a X.
6. **Estandarización e imputación dentro de un `Pipeline`**, nunca antes de separar los conjuntos.

## 2. Calendario

| Fecha | Tareas |
| --- | --- |
| **Mar 1 dic (hoy)** | Subir la planeación a GitHub · revisión de #28 y #33 (Luis) · arrancan S2-00 y S2-01 |
| **Mié 2 dic** | S2-00 cerrado (parche de `config.py` y tablas de `data/processed/`) · S2-01 en PR · reunión de arranque (aprobar A-014 y D-023 a D-028) |
| **Jue 3 dic** | S2-01 fusionado · arrancan S2-02 y S2-03 |
| **Vie 4 dic** | Arranca S2-04 · se programan con datos sintéticos S2-05, S2-07 y S2-08 |
| **Sáb 5 dic** | S2-02 y S2-03 en PR · comparación de modelos en validación · primera corrida de S2-05 con el mejor modelo base · arranca S2-09 |
| **Dom 6 dic** | S2-04 (búsqueda de hiperparámetros) · arranca S2-06 |
| **Lun 7 dic** | **Se congelan `candidato-v1` (S2-04) y `PARAMS_CLASIFICADOR` (S2-09)** · S2-05 se repite con el candidato |
| **Mar 8 dic** | S2-05 y S2-06 en PR · se decide `GRUPOS_FINALES` (D-026) |
| **Mié 9 dic** | S2-07: evaluación final en prueba, **una sola vez** · arranca la corrida real de S2-08 |
| **Jue 10 dic** | S2-08 en PR · todo fusionado · revisión del sprint · **cierre del Sprint 2** |

## 3. Orden de trabajo

El orden es Luis → Filiberto → Diana → Alejandra, y las tareas que dependen una de otra viven en la misma persona:

| Persona | Cadena | Por qué van juntas |
| --- | --- | --- |
| **Luis** (primero) | S2-01 … S2-08 | Es dueño del marco de métricas y datos (`metricas.py`, `datos_modelo.py`) que usa la interpretación; escribe S2-08 con datos sintéticos y la corre al final |
| **Filiberto** | S2-00; S2-02 → S2-04 | Quien compara los modelos lineales y de árboles es quien ajusta el mejor |
| **Diana** | S2-03 → S2-05 → S2-06 | La ablación se corre con los modelos de árboles y comparte función y escenarios |
| **Alejandra** (al final) | S2-09 → S2-07 | El clasificador congelado es insumo de la evaluación final |

La única dependencia entre personas fuera de esas cadenas es S2-08 (Luis) sobre el modelo y las predicciones congelados de S2-07 (Alejandra).

Para que quien va al final no se quede esperando, **todos escriben y prueban su código desde el primer día con `tests/datos_sinteticos.py`**; lo único que espera al candidato es la corrida con datos reales.

Revisiones (reglas de integración §6): Luis → revisa Filiberto · Filiberto → revisa Alejandra · Alejandra → revisa Diana · Diana → revisa Luis.

## 4. Dependencias

```
S1: #28 → #33 → #45 (S1-14)  ─►  S2-00 (config + tablas)
                                    │
                                    ▼
                          S2-01 Luis (marco, métricas, baselines)
                           ├────────────────┬
                           ▼                ▼
                   S2-03 Diana (árboles)  S2-02 Filiberto (lineales)
                           │                │
                           ├──► S2-09 Alejandra (clasificación y_bueno)
                           └────────┬───────┘
                                    ▼
                    comparación + S2-04 Filiberto ─► candidato-v1
                                    │
                                    ▼
              S2-05 → S2-06 Diana (ablación y partición agrupada) ─► D-026: GRUPOS_FINALES
                                    │
                                    ▼
          S2-07 Alejandra (prueba, una vez; necesita S2-09) ─► S2-08 Luis (interpretación H1–H6)
```

## 5. Reglas de integración para este sprint

Valen **todas** las [reglas de integración](reglas-de-integracion.md) del Sprint 1. Lo nuevo:

**Archivos y dueños**

| Archivo | Dueño | Tarea |
| --- | --- | --- |
| `config.py`, `pipeline.py`, `requirements.txt` | Filiberto | S2-00 (el parche cubre todo el sprint; si falta algo, issue a Filiberto con respuesta en menos de 12 h) |
| `metricas.py`, `datos_modelo.py`, `baselines.py`, `tests/datos_sinteticos.py` | Luis | S2-01 |
| `interpretacion.py` | Luis | S2-08 |
| `modelos_lineales.py`, `ajuste.py`, `scripts/s2_comparar.py` | Filiberto | S2-02, S2-04 |
| `modelos_arboles.py`, `ablacion.py` (incluye `particionAgrupada`) | Diana | S2-03, S2-05, S2-06 |
| `modelos_clasificacion.py`, `evaluacion_final.py` | Alejandra | S2-09, S2-07 |
| `evaluacion.py` (`particionTemporal`) | Alejandra | solo cambia si hay un error |

Notebooks: `06a` Luis · `06b` Filiberto · `06c` Diana · `06d` Alejandra · `07` Filiberto · `05` Diana · `08` Luis · `09` Alejandra. Documentos: `docs/07` Luis · `docs/07b` Filiberto · `docs/06` Diana · `docs/08` Alejandra · `docs/08b` Luis · `docs/09` Filiberto y `docs/09b` Diana (Sprint 3).

**Contratos**

- **Datos:** todos los modelos reciben lo que devuelve `prepararDatos()` (`X`, `y`, `yBueno`, `conjunto`, `fechas`, `anio`). Nadie lee los parquet por su cuenta.
- **Modelo:** objeto de scikit-learn con `fit` y `predict` (o `predict_proba`), construido por `construir<Modelo>(**params)`, con imputación y escalado **dentro** del `Pipeline` y `random_state=config.SEMILLA`.
- **Resultados:** CSV con las columnas `modelo, conjunto, rmse, mae, sesgo` (regresión) o `modelo, conjunto, auc, precision, recall, umbral, prevalencia` (clasificación), para que `s2_comparar.py` los junte sin adaptar nada.
- **Las funciones de `src/` no leen ni escriben archivos ni imprimen;** los `scripts/` sí. Los scripts son lo que reproduce los números del reporte.
- **Prueba de arquitectura:** un test falla si `incluirPrueba=True` aparece fuera de S2-07 y S2-08.
- **Datos:** `data/processed/*.parquet` no se versiona; se regenera con `python -m steam_exito.pipeline`.
- **Ramas:** `nombre/s2-XX-tema`; un PR por tarea.

## 6. Decisiones del protocolo de modelado (nota 0005)

Aprobadas el 2026-12-06 por consulta al equipo, con las precisiones de Alejandra en D-025 y D-026; el texto completo está en la [nota 0005](../decisiones/0005-protocolo-de-modelado.md) y en [acuerdos](acuerdos.md#decisiones-vigentes).


| ID | Decisión | Por qué |
| --- | --- | --- |
| **D-023** | **Aceptada el 2026-12-06.** **Baseline de cohorte previa:** la predicción para un juego del año *Y* es la media de `y_pct_pos` de los juegos del año *Y*−1 usando **solo juegos de conjuntos anteriores al evaluado** (train para evaluar en validación; train ∪ validación para la prueba). Si ese año no tiene juegos permitidos, se usa el último año disponible. | Usar todos los juegos de *Y*−1 metería objetivos de la prueba (desde 2023-08-03) en el baseline de los juegos de 2024. Es una fuga menor, pero un baseline no debe tenerla. |
| **D-024** | **Aceptada el 2026-12-06.** **Protocolo de selección:** todo ajuste y toda comparación se hacen en validación (y en validación hacia adelante dentro de train); la partición de prueba **no existe** en los objetos de datos (`incluirPrueba=False`) y se abre una sola vez en S2-07. | Es el principio rector del equipo y lo exige §3.5 de los lineamientos. |
| **D-025** | **Aceptada el 2026-12-06.** **Modelo final:** con los hiperparámetros y las variables congelados, se reajusta con train ∪ validación antes de evaluar en prueba. **El umbral de clasificación queda fijo como salió en validación** (`PARAMS_CLASIFICADOR`) y no se vuelve a elegir; se menciona como limitación en el reporte. | La media de `y_pct_pos` sube con el tiempo (0.764 → 0.815 → 0.831); incluir validación acerca el modelo al periodo de prueba. |
| **D-026** | **Aceptada el 2026-12-06.** **Regla de ablación:** un grupo de variables se elimina del modelo final si ΔRMSE = RMSE sin el grupo − RMSE del modelo completo ≤ 1 error estándar de esa diferencia, con las **mismas remuestras** para ambos modelos (`N_BOOTSTRAP_ABLACION` = 200) y **bootstrap por desarrollador** (`grupos_desarrollador.parquet`; si no está en `main` el lunes 7 a las 12:00, por juego, como limitación). Se decide el lunes 7 dic a las 14:00 y queda en `config.GRUPOS_FINALES`; la ablación completa se reporta siempre. | Criterio de parsimonia (§6 de los lineamientos: «entre más minimalista, mejor») fijado antes de ver resultados. |
| **D-027** | **Aceptada el 2026-12-03.** **Definición de Pre\* para modelar:** prefijos `precio_`, `cat_`, `idi_` más `ficha_logros_log`, `ficha_tiene_logros`, `ficha_tiene_sitio` y `ficha_tiene_correo_soporte`. | La auditoría S1-09 muestra deriva por año en logros, sitio web y correo de soporte; el PR #38 señaló que no estaban en `VARIABLES_PRE_ASTERISCO`. |
| **D-028** | **Aceptada el 2026-12-06.** **Clasificación (`y_bueno`):** umbral de decisión = el que maximiza F1 en validación; se reportan AUC, precisión y recall; baseline = prevalencia (AUC 0.5). | Métricas fijas para todos los modelos de clasificación. |

## 7. Definición de terminado del Sprint 2

- [ ] `pytest` en verde en `main` y `python -m steam_exito.pipeline` sin pendientes.
- [ ] `reports/metrics/` contiene `06a` a `06d`, `06_comparacion_validacion`, `05_*`, `07_*`, `08_*` y `09_*`, y cada archivo lo genera un script.
- [ ] Todos los modelos de la tabla de validación traen RMSE, MAE y sesgo (o AUC, precisión y recall) y dicen si superan ambos baselines.
- [ ] `config.PARAMS_CANDIDATO`, `GRUPOS_FINALES` y `PARAMS_CLASIFICADOR` están fusionados; existe la etiqueta `candidato-v1`; `09_prueba_ejecutada.json` existe y la prueba se corrió una sola vez.
- [ ] Contraste de H1–H6 con estado y evidencia; análisis de errores por cohorte, género y precio.
- [ ] Cada tarea dejó su borrador de sección en `docs/`.
- [ ] Todos los issues del milestone cerrados con `status: cumplido`; `acuerdos.md` y `sesiones/README.md` actualizados.

## 8. Riesgos y contingencias

| Riesgo | Efecto | Qué hacer |
| --- | --- | --- |
| #28/#33 no llegan a `main` el miércoles 2 | Sin `dev_`/`pub_` en la tabla | Arrancar con `permitirPendientes=True`; las columnas aparecen solas al entrar |
| S2-07 y S2-08 quedan al final | Poco margen antes del Sprint 3 | El código de ambas se escribe y prueba desde el viernes 4 con datos sintéticos; las corridas reales son el 9 y el 10 |
| El ajuste del bosque tarda demasiado | S2-04 se atrasa | Reducir `n_estimators` y `N_ITER_BUSQUEDA`; el boosting con histogramas es rápido |
| El modelo no supera a la cohorte previa | Resultado negativo | Se reporta como hallazgo con IC; **no** se vuelve a mirar la prueba |
| Reseñas acumuladas hasta 2026 en el historial del desarrollador | Fuga posterior leve | Sensibilidad 12 vs 24 meses (S2-06) y limitación explícita |
| El cierre del 10 deja 3 días al reporte | Presión en el Sprint 3 | Secciones redactadas durante el Sprint 2. La entrega es el domingo 13 (D-032) |

## 9. Tareas

### S2-00 · Cierre del Sprint 1 y preparación del Sprint 2

**Responsable:** Filiberto · **Revisa:** Alejandra · **Rama:** `filiberto/s2-00-preparacion`

**Inicio:** Mar 1 dic (hoy) · **Fecha límite:** Mié 2 dic · **Depende de:** ninguna (arranca de inmediato)

**Archivos de los que eres dueño/a:** config.py, pipeline.py, requirements.txt, docs/decisiones/0005-protocolo-de-modelado.md, docs/equipo/acuerdos.md · **Acuerdos:** A-010, A-014, D-023 a D-028

**Por qué esta tarea y por qué tú:** Todo el Sprint 2 lee `steam_modelo.parquet` y `particion.parquet`. Hoy `main` todavía no tiene S1-07/S1-08 (PR #28 y #33 abiertos) ni la integración S1-14 (PR #45 en borrador con base vieja). Esta tarea desbloquea al equipo y deja listos los parámetros del Sprint 2 para que nadie dependa de nadie para editar `config.py`.

**Qué se te pide (requisitos):**
- **Desbloqueo del Sprint 1 (en este orden):** Luis revisa #28 y #33 → Diana atiende comentarios → merge de #28 → cambiar la base de #33 a `main` y merge → merge de #36 y #44 cuando sus revisores aprueben → actualizar #45 con `main`, conectar `dev_`, `pub_`, objetivo, muestra y partición, y pasarlo a listo para revisión (revisa Alejandra).
- `python -m steam_exito.pipeline` corre sin pendientes y deja `data/processed/steam_modelo.parquet`, `data/processed/particion.parquet` y `data/processed/grupos_desarrollador.parquet` (columnas `app_id`, `grupo_dev`: primer desarrollador de `parsers.aLista`, con `casefold()` y `strip()`; si no hay, `sin_dev_<app_id>`). Se agrega a `pipeline.py` (tu archivo).
- Verificar y anotar en el PR las cifras de aceptación: muestra de **28,708** juegos; partición **20,098 / 4,311 / 4,299** con cortes **2021-11-01 y 2023-08-02**; `dev_pct_pos_previo` con Spearman ≈ 0.47–0.48 y cobertura ≈ 32–33 %; `pub_` con Spearman ≈ 0.45; ≈ 63 % autopublicados.
- Regenerar `reports/metrics/03_particion_cortes.csv` y `03_sensibilidad_muestra.csv`: hoy `main` trae la versión previa a S1-04 (29,043 juegos; cortes 2021-10-27 y 2023-07-28).
- PR del **parche de `config.py` del Sprint 2** (Anexo A de `sprint-2-tareas.md`, listo para pegar) **el miércoles 2 de diciembre**. Con eso Luis, Diana y Alejandra no necesitan tocar `config.py`.
- `requirements.txt`: `pandas>=3` y `scikit-learn>=1.4` (acordado en la agenda del 30-nov).
- Redactar `docs/decisiones/0005-protocolo-de-modelado.md` con D-023 a D-028 (texto en `sprint-2-tareas.md`) y registrar A-021 a A-026 en `acuerdos.md`.

**Entregables:**
- `steam_modelo.parquet`, `particion.parquet`, `grupos_desarrollador.parquet` en `data/processed/` (no se versionan; se avisa por el canal)
- PR del parche de `config.py` y de `requirements.txt` fusionado
- Nota de decisión 0005 y acuerdos actualizados
- `03_particion_cortes.csv` y `03_sensibilidad_muestra.csv` regenerados

**Criterios de aceptación específicos:**
- [ ] `pytest` en verde sobre `main`
- [ ] Pipeline sin pendientes y con las cifras de aceptación
- [ ] Todos los miembros confirman que `verificarVersion()` pasa (A-008)
- [ ] Issues #9, #10, #16, #18, #19 y #20 cerrados o con fecha y responsable
- [ ] Milestone *Sprint 1* cerrado

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Rama `nombre/s2-XX-tema` creada desde `main` actualizado; PR a `main` con la plantilla del repo y `Closes #N`.
- [ ] `pytest` en verde, incluidas las pruebas nuevas (usan `tests/datos_sinteticos.py`, no el parquet).
- [ ] Sin números mágicos: todo parámetro sale de `config.py`; aleatoriedad con `config.SEMILLA`.
- [ ] Funciones puras (no leen ni escriben archivos, no imprimen) con docstring: qué hacen, entradas, salidas y reglas. Nombres en lowerCamelCase.
- [ ] Un script `scripts/s2_XX_*.py` reproduce todas las tablas y figuras con un solo comando y las guarda en `reports/metrics/` y `reports/figures/` con el prefijo del notebook.
- [ ] Notebook delgado (solo importa, orquesta, grafica y comenta) ejecutado y guardado con salidas.
- [ ] Borrador de la sección del reporte en `docs/`: tablas y figuras numeradas, tituladas y explicadas; cada cifra sale de un archivo de `reports/metrics/`.
- [ ] Ninguna decisión se tomó mirando el conjunto de prueba (`incluirPrueba=False` en todo lo que no sea S2-07/S2-08).
- [ ] Revisión cruzada aprobada; merge con *Create a merge commit*; rama borrada; issue en `status: cumplido`.

**Notas y contingencias:**
- **Contingencia:** si #28/#33 no están en `main` el miércoles 23:59, el Sprint 2 arranca con la tabla generada con `permitirPendientes=True` (sin `dev_`/`pub_`). Todo el código del Sprint 2 selecciona columnas por prefijo, así que las columnas aparecen solas cuando entren.

### S2-01 · Marco de evaluación y baselines (regresión y clasificación)

**Responsable:** Luis · **Revisa:** Filiberto · **Rama:** `luis/s2-01-marco-evaluacion`

**Inicio:** Mar 1 dic (hoy) · **Fecha límite:** PR el Mié 2 dic · fusionado el Jue 3 dic · **Depende de:** ninguna (arranca de inmediato)

**Archivos de los que eres dueño/a:** src/steam_exito/metricas.py, datos_modelo.py, baselines.py, tests/datos_sinteticos.py, scripts/s2_01_baselines.py, notebooks/06a_baselines.ipynb, docs/07-exploracion-modelos.md · **Acuerdos:** D-015, D-020, D-023, D-024

**Por qué esta tarea y por qué tú:** Es la base de todo el Sprint 2: define cómo se cargan los datos, qué métricas se calculan y qué referencias debe superar cualquier modelo. Lo hace Luis primero porque Filiberto, Diana y Alejandra programan sobre estos contratos. Puede empezar con una tabla provisional (`correrPipeline(permitirPendientes=True)`) y con `tests/datos_sinteticos.py`.

**Qué se te pide (requisitos):**
- **`datos_modelo.py`:** `cargarTablaModelo()`, `cargarParticion()`, `columnasPredictoras(tabla, grupos=None, excluirGrupos=())` (selecciona por prefijo con `config.GRUPOS_VARIABLES`; **falla** si aparece `app_id`, `name`, `release_date`, un `y_*` o una columna de `config.COLUMNAS_POST`), `prepararDatos(grupos=None, excluirGrupos=(), incluirPrueba=False, columnasExcluir=())` que devuelve un `DatosModelo` con `X`, `y` (`y_pct_pos`), `yBueno`, `conjunto`, `fechas`, `anio` y el método `.subconjunto('train'|'valid')`. **Con `incluirPrueba=False` las filas de prueba no existen en el objeto** (así nadie puede usarlas sin querer). Verifica que `y` y `yBueno` no tengan NaN en la muestra.
- **`cvTemporal(fechas, nSplits=config.CV_TEMPORAL_SPLITS)`:** validación hacia adelante (*forward chaining*, `TimeSeriesSplit` sobre filas ordenadas por fecha) solo dentro de train. Devuelve índices posicionales.
- **`metricas.py`:** `rmse`, `mae`, `sesgo` (**definido como media de y − ŷ**, igual que el residuo de la Tarea 3: positivo = el modelo subestima), `metricasRegresion(y, yhat)`, `metricasClasificacion(y, p, umbral)` (AUC, precisión, recall, prevalencia), `umbralF1(y, p)` (solo se calcula en validación) y `tablaResultados(...)`.
- **`baselines.py`:** (B1) `baselineMediaTrain`; (B2) `baselineCohortePrevia` con la regla D-023 (media de `y_pct_pos` del año Y−1 usando solo juegos de conjuntos previos al evaluado; si no hay datos, el último año disponible); (B3) `baselineOLS`: regresión lineal sin regularizar con imputación por mediana + indicadores y estandarización dentro de un `Pipeline`; para `y_bueno`: prevalencia constante (AUC = 0.5) y la cohorte previa.
- **`tests/datos_sinteticos.py`:** `tablaSintetica(n=400, semilla=config.SEMILLA)` devuelve una tabla y una partición con **el mismo esquema** que `steam_modelo.parquet` (prefijos, NaN en `dev_pct_pos_previo`, `y_pct_pos`, `y_bueno`, `release_date` ordenable). Todos los demás lo usarán para probar sin datos reales.
- Pruebas: sesgo con signo correcto; `columnasPredictoras` falla ante columnas prohibidas; `prepararDatos(incluirPrueba=False)` no contiene filas `test`; B2 no usa objetivos del conjunto evaluado; `cvTemporal` nunca pone filas posteriores en el entrenamiento de un fold.
- Prueba de arquitectura: un test que recorre `src/` y `scripts/` y falla si `incluirPrueba=True` aparece fuera de `evaluacion_final.py`, `interpretacion.py` y sus scripts.
- Tabla de baselines en **train y validación** (la prueba se evalúa solo en S2-07).

**Entregables:**
- Módulos `metricas.py`, `datos_modelo.py`, `baselines.py` y `tests/datos_sinteticos.py` con pruebas
- `reports/metrics/06a_baselines.csv` (regresión) y `06a_baselines_clasificacion.csv`
- Notebook `06a_baselines.ipynb`
- Secciones *Partición de evaluación*, *Métricas* y *Modelos base* de `docs/07-exploracion-modelos.md`

**Criterios de aceptación específicos:**
- [ ] La media de entrenamiento da ≈ 0.764 y su sesgo en validación es ≈ **+0.051** (diferencia de medias de la Tabla 4.1: 0.815 − 0.764). Si difiere en más de 0.002, investigar antes de seguir (S2-07 comprobará RMSE 0.150 y sesgo +0.067 en prueba).
- [ ] Filiberto, Diana y Alejandra pueden hacer `from steam_exito.datos_modelo import prepararDatos` sobre `tablaSintetica` el jueves 3 (publica una rama borrador con las firmas el miércoles 2 para desbloquearlos).

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Rama `nombre/s2-XX-tema` creada desde `main` actualizado; PR a `main` con la plantilla del repo y `Closes #N`.
- [ ] `pytest` en verde, incluidas las pruebas nuevas (usan `tests/datos_sinteticos.py`, no el parquet).
- [ ] Sin números mágicos: todo parámetro sale de `config.py`; aleatoriedad con `config.SEMILLA`.
- [ ] Funciones puras (no leen ni escriben archivos, no imprimen) con docstring: qué hacen, entradas, salidas y reglas. Nombres en lowerCamelCase.
- [ ] Un script `scripts/s2_XX_*.py` reproduce todas las tablas y figuras con un solo comando y las guarda en `reports/metrics/` y `reports/figures/` con el prefijo del notebook.
- [ ] Notebook delgado (solo importa, orquesta, grafica y comenta) ejecutado y guardado con salidas.
- [ ] Borrador de la sección del reporte en `docs/`: tablas y figuras numeradas, tituladas y explicadas; cada cifra sale de un archivo de `reports/metrics/`.
- [ ] Ninguna decisión se tomó mirando el conjunto de prueba (`incluirPrueba=False` en todo lo que no sea S2-07/S2-08).
- [ ] Revisión cruzada aprobada; merge con *Create a merge commit*; rama borrada; issue en `status: cumplido`.

**Notas y contingencias:**
- Publica las firmas vacías (`raise NotImplementedError`) en una rama el miércoles 2: así los demás pueden programar contra el contrato mientras terminas.

### S2-02 · Modelos lineales regularizados (Ridge, Lasso, ElasticNet) y regresión logística

**Responsable:** Filiberto · **Revisa:** Alejandra · **Rama:** `filiberto/s2-02-lineales`

**Inicio:** Jue 3 dic (tras el merge de S2-01) · **Fecha límite:** Sáb 5 dic · **Depende de:** S2-01

**Archivos de los que eres dueño/a:** src/steam_exito/modelos_lineales.py, scripts/s2_02_lineales.py, notebooks/06b_modelos_lineales.ipynb, docs/07b-modelos-lineales-y-ajuste.md · **Acuerdos:** D-024

**Por qué esta tarea y por qué tú:** Primer bloque de modelos con regularización (clase 4: Ridge, Lasso y estandarización). Se corre en paralelo con S2-03 de Diana. Es de Filiberto porque su resultado alimenta S2-04 (ajuste del mejor modelo): quien compara modelos es quien los ajusta.

**Qué se te pide (requisitos):**
- `construirRidge(**params)`, `construirLasso(**params)`, `construirElasticNet(**params)`: cada uno devuelve un `Pipeline` con `SimpleImputer(strategy='median', add_indicator=True)` → `StandardScaler` → modelo. **La estandarización y la imputación van dentro del Pipeline** (si no, hay fuga: lección de la clase 5). Parámetros base de `config.PARAMS_BASE`.
- `construirLogistica(**params)` (L2, `config.PARAMS_BASE['logistica']`) para `y_bueno`.
- Elegir `alpha` (y `l1_ratio`) con la rejilla de `config.ALPHAS_*` y `cvTemporal` dentro de train; reportar el valor elegido, RMSE/MAE/sesgo en train y en validación, y la brecha train–validación (discusión de generalización, lineamientos §3.5).
- Tabla de coeficientes de Lasso y ElasticNet (variables que sobreviven) en `06b_lasso_coeficientes.csv`: sirve a S2-08.
- Comparar contra B1, B2 y B3 de S2-01 y marcar si cada modelo **supera ambos baselines** en validación (columna `supera_baselines`).
- Al terminar, correr `scripts/s2_comparar.py` (nuevo, tuyo) que junta `06a`, `06b` y `06c` en `06_comparacion_validacion.csv` y aplica la regla de selección de S2-04.

**Entregables:**
- `modelos_lineales.py` con pruebas
- `06b_lineales_validacion.csv`, `06b_lasso_coeficientes.csv`, `06_comparacion_validacion.csv`
- Notebook `06b_modelos_lineales.ipynb`
- Sección de modelos lineales en `docs/07b-modelos-lineales-y-ajuste.md`

**Criterios de aceptación específicos:**
- [ ] Las cuatro variantes lineales corren en menos de 5 minutos con la muestra real
- [ ] Pruebas: el Pipeline no filtra información entre train y validación (media del escalador = media de train)
- [ ] Todos los modelos de la tabla traen sesgo y brecha train–validación

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Rama `nombre/s2-XX-tema` creada desde `main` actualizado; PR a `main` con la plantilla del repo y `Closes #N`.
- [ ] `pytest` en verde, incluidas las pruebas nuevas (usan `tests/datos_sinteticos.py`, no el parquet).
- [ ] Sin números mágicos: todo parámetro sale de `config.py`; aleatoriedad con `config.SEMILLA`.
- [ ] Funciones puras (no leen ni escriben archivos, no imprimen) con docstring: qué hacen, entradas, salidas y reglas. Nombres en lowerCamelCase.
- [ ] Un script `scripts/s2_XX_*.py` reproduce todas las tablas y figuras con un solo comando y las guarda en `reports/metrics/` y `reports/figures/` con el prefijo del notebook.
- [ ] Notebook delgado (solo importa, orquesta, grafica y comenta) ejecutado y guardado con salidas.
- [ ] Borrador de la sección del reporte en `docs/`: tablas y figuras numeradas, tituladas y explicadas; cada cifra sale de un archivo de `reports/metrics/`.
- [ ] Ninguna decisión se tomó mirando el conjunto de prueba (`incluirPrueba=False` en todo lo que no sea S2-07/S2-08).
- [ ] Revisión cruzada aprobada; merge con *Create a merge commit*; rama borrada; issue en `status: cumplido`.

### S2-03 · Modelos de árboles: bosque aleatorio y gradient boosting (parámetros base)

**Responsable:** Diana · **Revisa:** Luis · **Rama:** `diana/s2-03-arboles`

**Inicio:** Jue 3 dic (tras el merge de S2-01) · **Fecha límite:** Sáb 5 dic · **Depende de:** S2-01

**Archivos de los que eres dueño/a:** src/steam_exito/modelos_arboles.py, scripts/s2_03_arboles.py, notebooks/06c_modelos_arboles.ipynb · **Acuerdos:** D-024

**Por qué esta tarea y por qué tú:** Segundo bloque de modelos (clase 10: ensambles, Random Forest y boosting). Lo hace Diana porque la ablación (S2-05 y S2-06) se corre con estos modelos: quien los construye es quien mejor interpreta cómo cambian al quitar grupos de variables. S2-09 (clasificación, Alejandra) reutiliza sus constructores.

**Qué se te pide (requisitos):**
- `construirRandomForest(**params)` y `construirGradientBoosting(**params)`; este último es `HistGradientBoostingRegressor` (maneja NaN de forma nativa, `early_stopping=False` para reproducibilidad). El bosque lleva imputación por mediana con indicador. `random_state=config.SEMILLA`.
- Parámetros base de `config.PARAMS_BASE['rf']` y `['hgb']`. **No se ajusta nada aquí:** el ajuste es S2-04.
- Resultados en train y validación (RMSE, MAE, sesgo), brecha train–validación, tiempo de ajuste y comparación con B1/B2/B3 y con los modelos lineales de S2-02 (columna `supera_baselines`).
- Curva de complejidad sencilla (RMSE de train y validación contra `max_iter` o `n_estimators`) en `06c_curva_complejidad.png`, con interpretación de sobreajuste.
- Justificación breve en el notebook de por qué no se incluyen KNN, SVM ni redes (maldición de la dimensionalidad con ≈ 90 variables, costo y poca interpretabilidad; criterio de minimalismo de los lineamientos §6).

**Entregables:**
- `modelos_arboles.py` con pruebas
- `reports/metrics/06c_arboles_validacion.csv` y `06c_curva_complejidad.png`
- Notebook `06c_modelos_arboles.ipynb`

**Criterios de aceptación específicos:**
- [ ] Ambos modelos corren en menos de 10 minutos con la muestra real
- [ ] La predicción es determinista con la misma semilla (prueba: dos ajustes dan el mismo RMSE)
- [ ] La tabla `06c` tiene el mismo esquema que `06a` y `06b` (lo consume `s2_comparar.py`)

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Rama `nombre/s2-XX-tema` creada desde `main` actualizado; PR a `main` con la plantilla del repo y `Closes #N`.
- [ ] `pytest` en verde, incluidas las pruebas nuevas (usan `tests/datos_sinteticos.py`, no el parquet).
- [ ] Sin números mágicos: todo parámetro sale de `config.py`; aleatoriedad con `config.SEMILLA`.
- [ ] Funciones puras (no leen ni escriben archivos, no imprimen) con docstring: qué hacen, entradas, salidas y reglas. Nombres en lowerCamelCase.
- [ ] Un script `scripts/s2_XX_*.py` reproduce todas las tablas y figuras con un solo comando y las guarda en `reports/metrics/` y `reports/figures/` con el prefijo del notebook.
- [ ] Notebook delgado (solo importa, orquesta, grafica y comenta) ejecutado y guardado con salidas.
- [ ] Borrador de la sección del reporte en `docs/`: tablas y figuras numeradas, tituladas y explicadas; cada cifra sale de un archivo de `reports/metrics/`.
- [ ] Ninguna decisión se tomó mirando el conjunto de prueba (`incluirPrueba=False` en todo lo que no sea S2-07/S2-08).
- [ ] Revisión cruzada aprobada; merge con *Create a merge commit*; rama borrada; issue en `status: cumplido`.

### S2-04 · Ajuste de hiperparámetros del mejor modelo con validación temporal

**Responsable:** Filiberto · **Revisa:** Alejandra · **Rama:** `filiberto/s2-04-ajuste`

**Inicio:** Vie 4 dic · **Fecha límite:** Lun 7 dic: se congela `candidato-v1` · **Depende de:** S2-02, S2-03

**Archivos de los que eres dueño/a:** src/steam_exito/ajuste.py, config.py (PARAMS_CANDIDATO), scripts/s2_04_ajuste.py, notebooks/07_ajuste_hiperparametros.ipynb · **Acuerdos:** D-024, D-025

**Por qué esta tarea y por qué tú:** Convierte la comparación de modelos en un **modelo candidato**. Es el cuello de botella del Sprint 2: Diana lo usa para la ablación y Alejandra para la evaluación final. Lo hace Filiberto porque ya produjo la tabla comparativa de S2-02 y conoce los resultados de ambos grupos de modelos.

**Qué se te pide (requisitos):**
- **Regla de selección (en `s2_comparar.py`):** mejor RMSE en validación entre {OLS, Ridge, Lasso, ElasticNet, RF, HGB}; si hay modelos a menos de 1 error estándar del mejor, gana el más simple (Ridge < Lasso/EN < RF < HGB). Si dos familias empatan, se ajustan las dos con `config.N_ITER_BUSQUEDA // 2` iteraciones cada una.
- `buscarHiperparametros(nombreModelo, datos, nIter, semilla)` con `RandomizedSearchCV` (clase 6: búsqueda aleatoria porque el espacio es grande), `cv=cvTemporal(...)` **solo sobre train**, `scoring='neg_root_mean_squared_error'`, espacios de `config.ESPACIO_BUSQUEDA`. Devuelve los mejores parámetros y la **bitácora completa** (todas las pruebas: parámetros, RMSE medio y desviación por fold, tiempo).
- Confirmar el ganador en **validación** (ajuste en train completo). Si el ajuste no mejora al modelo base en validación por más de 1 error estándar, se queda con los parámetros base (evita sobreajustar a la CV).
- Curva de validación del hiperparámetro principal (`07_curva_validacion.png`) con interpretación sesgo–varianza.
- Mismo procedimiento reducido (`config.N_ITER_BUSQUEDA_CLASIF`) para el clasificador que escoja S2-09; coordínate con Alejandra (S2-09).
- **Congelar el candidato:** PR que escribe `config.PARAMS_CANDIDATO` (modelo y parámetros), etiqueta de git `candidato-v1` y aviso al equipo. A partir de ahí nadie cambia parámetros.
- `buscarHiperparametros` **no recibe ni puede recibir filas de prueba** (`prepararDatos` con `incluirPrueba=False`).

**Entregables:**
- `ajuste.py` con pruebas
- `reports/metrics/07_bitacora_busqueda.csv`, `07_candidato.csv`, `07_curva_validacion.png`
- `config.PARAMS_CANDIDATO` fusionado y etiqueta `candidato-v1`
- Notebook `07_ajuste_hiperparametros.ipynb` y sección de ajuste en `docs/07b-modelos-lineales-y-ajuste.md`

**Criterios de aceptación específicos:**
- [ ] La bitácora contiene todas las combinaciones probadas (no solo la ganadora)
- [ ] Dos corridas del script con la misma semilla dan los mismos parámetros
- [ ] El candidato supera B1 y B2 en validación (si no, se documenta como resultado honesto y se avisa al equipo el mismo día)

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Rama `nombre/s2-XX-tema` creada desde `main` actualizado; PR a `main` con la plantilla del repo y `Closes #N`.
- [ ] `pytest` en verde, incluidas las pruebas nuevas (usan `tests/datos_sinteticos.py`, no el parquet).
- [ ] Sin números mágicos: todo parámetro sale de `config.py`; aleatoriedad con `config.SEMILLA`.
- [ ] Funciones puras (no leen ni escriben archivos, no imprimen) con docstring: qué hacen, entradas, salidas y reglas. Nombres en lowerCamelCase.
- [ ] Un script `scripts/s2_XX_*.py` reproduce todas las tablas y figuras con un solo comando y las guarda en `reports/metrics/` y `reports/figures/` con el prefijo del notebook.
- [ ] Notebook delgado (solo importa, orquesta, grafica y comenta) ejecutado y guardado con salidas.
- [ ] Borrador de la sección del reporte en `docs/`: tablas y figuras numeradas, tituladas y explicadas; cada cifra sale de un archivo de `reports/metrics/`.
- [ ] Ninguna decisión se tomó mirando el conjunto de prueba (`incluirPrueba=False` en todo lo que no sea S2-07/S2-08).
- [ ] Revisión cruzada aprobada; merge con *Create a merge commit*; rama borrada; issue en `status: cumplido`.

**Notas y contingencias:**
- El tiempo de cómputo es el riesgo: si el bosque tarda demasiado, reducir `n_estimators` en el espacio de búsqueda y fijar `n_jobs=-1`; el boosting histogramas es rápido.

### S2-05 · Ablación con y sin variables Pre* (D-010)

**Responsable:** Diana · **Revisa:** Luis · **Rama:** `diana/s2-05-ablacion-pre`

**Inicio:** Vie 4 dic (código con datos sintéticos); primera corrida real Sáb 5 dic · **Fecha límite:** Mar 8 dic · **Depende de:** S2-01, S2-02, S2-03

**Archivos de los que eres dueño/a:** src/steam_exito/ablacion.py, scripts/s2_05_ablacion.py, notebooks/05_seleccion_variables.ipynb, docs/06-seleccion-variables.md · **Acuerdos:** D-010, D-026, D-027

**Por qué esta tarea y por qué tú:** Las variables Pre* (precio, categorías, idiomas, logros, sitio web) son los valores **actuales** de la tienda, no los del lanzamiento (auditoría S1-09). Esta ablación responde si el modelo depende de ellas. Diana la hace porque escribió la auditoría Pre*. Empieza el sábado 5 con el mejor modelo base de la comparación y repite la corrida con `candidato-v1` apenas se congele el lunes 7 (un solo comando).

**Qué se te pide (requisitos):**
- `ablacion(datos, fabricaModelo, escenarios, nBootstrap=config.N_BOOTSTRAP_ABLACION)`: `escenarios` es un diccionario `nombre → lista de columnas a excluir`; devuelve una fila por escenario con RMSE, MAE y sesgo en validación, **ΔRMSE contra el modelo completo** y su error estándar (bootstrap pareado de validación por desarrollador, con `grupos_desarrollador`: el mismo remuestreo para ambos modelos; D-026).
- Escenarios: `completo`; `sin_pre_asterisco` y `solo_pre_asterisco` (definición D-027: prefijos y columnas de `config.PRE_ASTERISCO_*`); y para cada grupo de `config.GRUPOS_VARIABLES`: `sin_<grupo>` y `solo_<grupo>`.
- Tabla de ΔRMSE de `sin_pre_asterisco` **por año de lanzamiento de validación** (2021, 2022, 2023): si Pre* ayuda sobre todo en años viejos, es señal de acumulación posterior al lanzamiento.
- Figura de ΔRMSE por grupo con barras de error (`05_ablacion_grupos.png`).
- Aplicar la regla D-026 y escribir la recomendación por grupo (se queda / se va / no concluyente) en `reports/metrics/05_decision_grupos.csv`.
- Párrafo de limitaciones de Pre* en `docs/06-seleccion-variables.md` (retoma el de S1-09 con los resultados).

**Entregables:**
- `ablacion.py` (parte Pre*) con pruebas
- `05_ablacion_grupos.csv`, `05_ablacion_pre_asterisco_por_anio.csv`, `05_decision_grupos.csv`, `05_ablacion_grupos.png`
- Notebook `05_seleccion_variables.ipynb` y `docs/06-seleccion-variables.md`

**Criterios de aceptación específicos:**
- [ ] La corrida con `candidato-v1` reemplaza a la corrida provisional (se indica cuál es cuál en la tabla)
- [ ] Un escenario sin columnas en común con el modelo falla con mensaje claro
- [ ] La ablación se evalúa **solo en validación**

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Rama `nombre/s2-XX-tema` creada desde `main` actualizado; PR a `main` con la plantilla del repo y `Closes #N`.
- [ ] `pytest` en verde, incluidas las pruebas nuevas (usan `tests/datos_sinteticos.py`, no el parquet).
- [ ] Sin números mágicos: todo parámetro sale de `config.py`; aleatoriedad con `config.SEMILLA`.
- [ ] Funciones puras (no leen ni escriben archivos, no imprimen) con docstring: qué hacen, entradas, salidas y reglas. Nombres en lowerCamelCase.
- [ ] Un script `scripts/s2_XX_*.py` reproduce todas las tablas y figuras con un solo comando y las guarda en `reports/metrics/` y `reports/figures/` con el prefijo del notebook.
- [ ] Notebook delgado (solo importa, orquesta, grafica y comenta) ejecutado y guardado con salidas.
- [ ] Borrador de la sección del reporte en `docs/`: tablas y figuras numeradas, tituladas y explicadas; cada cifra sale de un archivo de `reports/metrics/`.
- [ ] Ninguna decisión se tomó mirando el conjunto de prueba (`incluirPrueba=False` en todo lo que no sea S2-07/S2-08).
- [ ] Revisión cruzada aprobada; merge con *Create a merge commit*; rama borrada; issue en `status: cumplido`.

### S2-06 · Ablación del historial de desarrollador y publisher (D-009) y partición agrupada por desarrollador

**Responsable:** Diana · **Revisa:** Luis · **Rama:** `diana/s2-06-ablacion-historial`

**Inicio:** Dom 6 dic · **Fecha límite:** Mar 8 dic · **Depende de:** S2-05

**Archivos de los que eres dueño/a:** src/steam_exito/ablacion.py, scripts/s2_06_historial.py, notebooks/05_seleccion_variables.ipynb, docs/06-seleccion-variables.md · **Acuerdos:** D-006, D-009, D-011, D-020, D-026

**Por qué esta tarea y por qué tú:** H1 sostiene que el historial del desarrollador es el factor más fuerte (Spearman 0.475, cobertura ≈ 33 %). Hay dos riesgos: que el modelo memorice estudios y que el historial use reseñas acumuladas hasta 2026 (Diana lo señaló en #28). Esta tarea los mide. Va con S2-05 en la misma persona porque comparten `ablacion.py` y el mismo marco de escenarios.

**Qué se te pide (requisitos):**
- Escenarios con `ablacion(...)`: `sin_dev`, `sin_pub`, `sin_dev_ni_pub` (al quitar un bloque se quitan también sus indicadores `*_sin_historial`) y el modelo completo.
- **`particionAgrupada(grupos, nFolds=5, semilla=config.SEMILLA)`:** devuelve una Serie `fold` indexada por `app_id` donde **ningún grupo aparece en dos folds**, es determinista con la semilla y cubre todos los juegos. Los grupos vienen de `data/processed/grupos_desarrollador.parquet` (S2-00). Prueba obligatoria de estas tres propiedades.
- `evaluarAgrupada(...)`: dentro de **train ∪ validación** (nunca prueba) compara RMSE con CV aleatoria por juego contra CV agrupada por desarrollador, con y sin variables `dev_`/`pub_`. La brecha entre ambas mide la memorización de estudios (se interpreta de forma relativa: la CV aleatoria mezcla épocas).
- RMSE de validación **con historial vs. sin historial** (*cold start*): ≈ 67 % de los juegos no tiene historial calificado.
- Sensibilidad de la madurez del historial: `mesesMinimos` = 12 (D-011) frente a 24, para acotar la fuga por reseñas acumuladas hasta 2026. Se reconstruye `variablesDesarrollador(df, mesesMinimos=24)` con la limpieza de `pipeline.PASOS_LIMPIEZA`.
- Aplicar la regla D-026 a dev/pub y dejar la decisión en `05_decision_grupos.csv`. **Al cerrar S2-06 (martes 8) Filiberto fusiona `config.GRUPOS_FINALES` con esa decisión.**
- Párrafo de resultados y limitaciones (H1, reseñas acumuladas) en `docs/06-seleccion-variables.md`.

**Entregables:**
- `ablacion.py` (parte historial) y `particionAgrupada` con pruebas
- `05_ablacion_historial.csv`, `05_agrupada_vs_aleatoria.csv`, `05_cold_start.csv`, `05_sensibilidad_madurez.csv` y figura
- Actualización del notebook 05 y de `docs/06-seleccion-variables.md`

**Criterios de aceptación específicos:**
- [ ] `particionAgrupada` pasa sus tres propiedades con `tablaSintetica` y con la muestra real
- [ ] La corrida final usa `candidato-v1`
- [ ] Toda la tarea evalúa sin tocar prueba

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Rama `nombre/s2-XX-tema` creada desde `main` actualizado; PR a `main` con la plantilla del repo y `Closes #N`.
- [ ] `pytest` en verde, incluidas las pruebas nuevas (usan `tests/datos_sinteticos.py`, no el parquet).
- [ ] Sin números mágicos: todo parámetro sale de `config.py`; aleatoriedad con `config.SEMILLA`.
- [ ] Funciones puras (no leen ni escriben archivos, no imprimen) con docstring: qué hacen, entradas, salidas y reglas. Nombres en lowerCamelCase.
- [ ] Un script `scripts/s2_XX_*.py` reproduce todas las tablas y figuras con un solo comando y las guarda en `reports/metrics/` y `reports/figures/` con el prefijo del notebook.
- [ ] Notebook delgado (solo importa, orquesta, grafica y comenta) ejecutado y guardado con salidas.
- [ ] Borrador de la sección del reporte en `docs/`: tablas y figuras numeradas, tituladas y explicadas; cada cifra sale de un archivo de `reports/metrics/`.
- [ ] Ninguna decisión se tomó mirando el conjunto de prueba (`incluirPrueba=False` en todo lo que no sea S2-07/S2-08).
- [ ] Revisión cruzada aprobada; merge con *Create a merge commit*; rama borrada; issue en `status: cumplido`.

### S2-07 · Evaluación final en prueba (una sola vez) y análisis de errores

**Responsable:** Alejandra · **Revisa:** Diana · **Rama:** `alejandra/s2-07-evaluacion-final`

**Inicio:** Código: desde Vie 4 dic (con datos sintéticos). Corrida real: Mié 9 dic · **Fecha límite:** Mié 9 dic · **Depende de:** S2-04, S2-05, S2-06, S2-09

**Archivos de los que eres dueño/a:** src/steam_exito/evaluacion_final.py, scripts/s2_07_evaluacion_final.py, notebooks/09_evaluacion_final.ipynb, docs/08-evaluacion-interpretacion.md · **Acuerdos:** D-020, D-024, D-025, D-026, D-028

**Por qué esta tarea y por qué tú:** Es el único momento en que se abre la partición de prueba. Va al final de la cadena porque necesita el candidato congelado (S2-04), el conjunto de variables decidido por la ablación (S2-05/S2-06) y el clasificador (S2-09). Alejandra escribe y prueba el código desde el viernes con `tablaSintetica` y los modelos base; el miércoles 9 solo se ejecuta.

**Qué se te pide (requisitos):**
- **Lista de verificación previa (en el script, falla si algo no se cumple):** existen la etiqueta `candidato-v1`, `config.PARAMS_CANDIDATO`, `config.GRUPOS_FINALES` y `config.PARAMS_CLASIFICADOR`; el árbol de git está limpio; no existe `reports/metrics/09_prueba_ejecutada.json`.
- Ajustar el modelo congelado con **train ∪ validación** (D-025) y los parámetros fijos; predecir la prueba **una vez**.
- Métricas en prueba para el modelo y los baselines B1, B2 y B3: RMSE, MAE y sesgo (regresión); AUC, precisión y recall con el umbral fijado en validación (clasificación, D-028). Comprobar que B1 da RMSE ≈ **0.150** y sesgo ≈ **+0.067** (decisión 0003); si no, investigar antes de continuar.
- Contraste de la hipótesis nula general (§4.6): ΔRMSE y ΔMAE contra B2, con **intervalo de confianza del 95 %** por *bootstrap* de `config.N_BOOTSTRAP` remuestras (remuestreo por desarrollador, con `grupos_desarrollador`). Regla fijada de antemano: se rechaza H0 si el IC de ΔRMSE no incluye 0.
- **Análisis de errores** (clase 12, desempeño por subgrupos): por cohorte (trimestre de la prueba), género (`gen_*`, mínimo `config.MIN_JUEGOS_SUBGRUPO` juegos), rango de precio (`precio_rango`) y con/sin historial: RMSE, MAE y sesgo por subgrupo, y gráfica de calibración (predicho vs observado por deciles).
- Guardar `09_prueba_ejecutada.json` con fecha, hash del commit y semilla. **Prohibido repetir la corrida** (si hay un error, se corrige el código sin volver a mirar la prueba y se documenta).

**Entregables:**
- `evaluacion_final.py` con pruebas (sobre datos sintéticos)
- `09_resultados_prueba.csv`, `09_contraste_h0.csv`, `09_errores_por_cohorte.csv`, `09_errores_por_genero.csv`, `09_errores_por_precio.csv`, `09_errores_por_historial.csv`, `09_prueba_ejecutada.json` y figuras
- Notebook `09_evaluacion_final.ipynb` y sección de resultados en `docs/08-evaluacion-interpretacion.md`

**Criterios de aceptación específicos:**
- [ ] La prueba de arquitectura de S2-01 confirma que solo este módulo y S2-08 usan `incluirPrueba=True`
- [ ] Las cifras de la prueba se citan en el reporte exactamente como salen del CSV
- [ ] Tabla final y figuras de error listas para §10.4

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Rama `nombre/s2-XX-tema` creada desde `main` actualizado; PR a `main` con la plantilla del repo y `Closes #N`.
- [ ] `pytest` en verde, incluidas las pruebas nuevas (usan `tests/datos_sinteticos.py`, no el parquet).
- [ ] Sin números mágicos: todo parámetro sale de `config.py`; aleatoriedad con `config.SEMILLA`.
- [ ] Funciones puras (no leen ni escriben archivos, no imprimen) con docstring: qué hacen, entradas, salidas y reglas. Nombres en lowerCamelCase.
- [ ] Un script `scripts/s2_XX_*.py` reproduce todas las tablas y figuras con un solo comando y las guarda en `reports/metrics/` y `reports/figures/` con el prefijo del notebook.
- [ ] Notebook delgado (solo importa, orquesta, grafica y comenta) ejecutado y guardado con salidas.
- [ ] Borrador de la sección del reporte en `docs/`: tablas y figuras numeradas, tituladas y explicadas; cada cifra sale de un archivo de `reports/metrics/`.
- [ ] Ninguna decisión se tomó mirando el conjunto de prueba (`incluirPrueba=False` en todo lo que no sea S2-07/S2-08).
- [ ] Revisión cruzada aprobada; merge con *Create a merge commit*; rama borrada; issue en `status: cumplido`.

**Notas y contingencias:**
- Si el candidato **no** supera a B2 de forma significativa, no se vuelve a ajustar: es el resultado y se redacta como tal (los lineamientos premian la interpretación y las limitaciones, no solo el desempeño).

### S2-08 · Interpretación: importancia por permutación, dependencia parcial y contraste de H1 a H6

**Responsable:** Luis · **Revisa:** Filiberto · **Rama:** `luis/s2-08-interpretacion`

**Inicio:** Código: desde Vie 4 dic (con datos sintéticos). Corrida real: Mié 9 dic, tras S2-07 · **Fecha límite:** Jue 10 dic · **Depende de:** S2-07

**Archivos de los que eres dueño/a:** src/steam_exito/interpretacion.py, scripts/s2_08_interpretacion.py, notebooks/08_interpretacion.ipynb, docs/08b-interpretacion.md · **Acuerdos:** H1–H6 (docs/01 §4.6), D-024

**Por qué esta tarea y por qué tú:** Responde a lineamientos §3.6: no solo cuánto predice el modelo, sino qué variables importan y qué hipótesis se sostienen. La hace Luis porque ya es dueño de `metricas.py` y `datos_modelo.py`, que esta tarea usa de punta a punta, y porque queda libre tras S2-01. Escribe y prueba el código con modelos sintéticos mientras se congela el candidato; la corrida real espera el modelo y las predicciones congelados de S2-07 (Alejandra).

**Qué se te pide (requisitos):**
- `importanciaPermutacion(modelo, X, y, grupos=None, nRepeticiones=config.N_REPETICIONES_PERMUTACION, semilla)`: ΔRMSE al permutar cada variable y cada **grupo** completo (se permutan juntas las columnas del grupo con la misma permutación de filas). Devuelve media, desviación e IC.
- `dependenciaParcial(modelo, X, columna, rejilla)` para `precio_log`, `idi_n_idiomas`, `gen_n_generos` y `dev_pct_pos_previo` (H3, H4, H2, H1).
- **Tabla de contraste H1–H6 con reglas de decisión escritas antes de correr** (`08_contraste_hipotesis.csv`): hipótesis, métrica, regla (p. ej. H6 se sostiene si la permutación de plataforma tiene ΔRMSE < 0.001 o su IC incluye 0), resultado y estado (*respaldada / no respaldada / no concluyente*), con la evidencia del EDA al lado.
- Importancia en **prueba** con el modelo congelado (como indica `docs/01` §4.6); las curvas de dependencia parcial en validación. Esto no usa la prueba para decidir nada.
- Redacción de los párrafos de resultados con la advertencia explícita de la clase 12: **importancia no implica causalidad**; y los dos matices del proyecto (Pre* y reseñas acumuladas del historial).
- Incluir la tabla de coeficientes de Lasso (S2-02) como segunda fuente de importancia.

**Entregables:**
- `interpretacion.py` con pruebas
- `08_importancia_permutacion.csv`, `08_importancia_grupos.csv`, `08_contraste_hipotesis.csv` y figuras (`08_*.png`)
- Notebook `08_interpretacion.ipynb` y párrafos en `docs/08b-interpretacion.md`

**Criterios de aceptación específicos:**
- [ ] Importancia por permutación con un modelo sintético donde se conoce la variable relevante: la recupera como la más importante (prueba)
- [ ] Cada una de las seis hipótesis tiene estado y evidencia
- [ ] Opcional si sobra tiempo: intervalos conformales para el modelo final (clase 11) como figura extra; **no** es parte de la definición de completo

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Rama `nombre/s2-XX-tema` creada desde `main` actualizado; PR a `main` con la plantilla del repo y `Closes #N`.
- [ ] `pytest` en verde, incluidas las pruebas nuevas (usan `tests/datos_sinteticos.py`, no el parquet).
- [ ] Sin números mágicos: todo parámetro sale de `config.py`; aleatoriedad con `config.SEMILLA`.
- [ ] Funciones puras (no leen ni escriben archivos, no imprimen) con docstring: qué hacen, entradas, salidas y reglas. Nombres en lowerCamelCase.
- [ ] Un script `scripts/s2_XX_*.py` reproduce todas las tablas y figuras con un solo comando y las guarda en `reports/metrics/` y `reports/figures/` con el prefijo del notebook.
- [ ] Notebook delgado (solo importa, orquesta, grafica y comenta) ejecutado y guardado con salidas.
- [ ] Borrador de la sección del reporte en `docs/`: tablas y figuras numeradas, tituladas y explicadas; cada cifra sale de un archivo de `reports/metrics/`.
- [ ] Ninguna decisión se tomó mirando el conjunto de prueba (`incluirPrueba=False` en todo lo que no sea S2-07/S2-08).
- [ ] Revisión cruzada aprobada; merge con *Create a merge commit*; rama borrada; issue en `status: cumplido`.

**Notas y contingencias:**
- Dependencia entre personas: esta tarea necesita el modelo congelado y las predicciones de prueba de S2-07. Alejandra avisa en el canal al terminar su corrida.

### S2-09 · Clasificación secundaria: y_bueno (cuartil superior de la cohorte)

**Responsable:** Alejandra · **Revisa:** Diana · **Rama:** `alejandra/s2-09-clasificacion`

**Inicio:** Sáb 5 dic · **Fecha límite:** Lun 7 dic: se congela `PARAMS_CLASIFICADOR` · **Depende de:** S2-01, S2-03

**Archivos de los que eres dueño/a:** src/steam_exito/modelos_clasificacion.py, scripts/s2_09_clasificacion.py, notebooks/06d_clasificacion.ipynb · **Acuerdos:** D-003, D-028

**Por qué esta tarea y por qué tú:** El objetivo secundario `y_bueno` es más fácil de explicar a inversionistas y lleva sus propias métricas (AUC, precisión y recall). Lo hace Alejandra porque el clasificador congelado es insumo directo de su evaluación final (S2-07): dos tareas dependientes, una persona. Reutiliza el marco de S2-01 y los constructores de árboles de S2-03.

**Qué se te pide (requisitos):**
- Baselines de clasificación de S2-01: prevalencia constante (AUC = 0.5) y cohorte previa.
- Modelos: regresión logística (de S2-02), `RandomForestClassifier` y `HistGradientBoostingClassifier` con parámetros base. Pipelines con imputación y estandarización dentro.
- Métricas en train y **validación**: AUC, precisión, recall, F1 y prevalencia. El **umbral** de decisión es el que maximiza F1 en validación (D-028); se reporta también la curva precisión–recall.
- Elección del clasificador (mayor AUC en validación; empate dentro de 1 error estándar → el más simple) y ajuste reducido con S2-04 (`N_ITER_BUSQUEDA_CLASIF`).
- Congelar `config.PARAMS_CLASIFICADOR` (modelo, parámetros y umbral) en un PR a Filiberto el **lunes 7**.

**Entregables:**
- `modelos_clasificacion.py` con pruebas
- `06d_clasificacion_validacion.csv`, curvas ROC y precisión–recall
- Notebook `06d_clasificacion.ipynb`
- `config.PARAMS_CLASIFICADOR` fusionado

**Criterios de aceptación específicos:**
- [ ] El AUC del clasificador es mayor que 0.5 en validación (si no, se documenta)
- [ ] El umbral se calcula solo con validación (prueba: la función no acepta prueba)
- [ ] Tabla comparable con las de regresión

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Rama `nombre/s2-XX-tema` creada desde `main` actualizado; PR a `main` con la plantilla del repo y `Closes #N`.
- [ ] `pytest` en verde, incluidas las pruebas nuevas (usan `tests/datos_sinteticos.py`, no el parquet).
- [ ] Sin números mágicos: todo parámetro sale de `config.py`; aleatoriedad con `config.SEMILLA`.
- [ ] Funciones puras (no leen ni escriben archivos, no imprimen) con docstring: qué hacen, entradas, salidas y reglas. Nombres en lowerCamelCase.
- [ ] Un script `scripts/s2_XX_*.py` reproduce todas las tablas y figuras con un solo comando y las guarda en `reports/metrics/` y `reports/figures/` con el prefijo del notebook.
- [ ] Notebook delgado (solo importa, orquesta, grafica y comenta) ejecutado y guardado con salidas.
- [ ] Borrador de la sección del reporte en `docs/`: tablas y figuras numeradas, tituladas y explicadas; cada cifra sale de un archivo de `reports/metrics/`.
- [ ] Ninguna decisión se tomó mirando el conjunto de prueba (`incluirPrueba=False` en todo lo que no sea S2-07/S2-08).
- [ ] Revisión cruzada aprobada; merge con *Create a merge commit*; rama borrada; issue en `status: cumplido`.

## Anexo A. Parche de `config.py` (S2-00)

Pegar tal cual al final de `config.py`. Los valores `None` se llenan al congelar.

```python
# ===================== Sprint 2 (parche S2-00, lo fusiona Filiberto el mié 2 dic 12:00) =====================
# Predictores y grupos (ablación). Se selecciona SIEMPRE por prefijo; nunca por nombre de columna suelto.
PREDICTORES_PREFIJOS = ("precio_", "fecha_", "ficha_", "gen_", "cat_", "idi_", "dev_", "pub_")
GRUPOS_VARIABLES = {
    "precio": ("precio_",), "fecha": ("fecha_",), "ficha": ("ficha_",), "generos": ("gen_",),
    "categorias": ("cat_",), "idiomas": ("idi_",), "desarrollador": ("dev_",), "publisher": ("pub_",),
}
# Pre* a nivel de modelo (D-027): D-010 ampliada con la auditoría S1-09 (logros y sitio web derivan por año)
PRE_ASTERISCO_PREFIJOS = ("precio_", "cat_", "idi_")
PRE_ASTERISCO_COLUMNAS = ("ficha_logros_log", "ficha_tiene_logros", "ficha_tiene_sitio", "ficha_tiene_correo_soporte")

OBJETIVO_CLASIFICACION = "y_bueno"
NOMBRE_TABLA_MODELO = "steam_modelo"
NOMBRE_PARTICION = "particion"
NOMBRE_GRUPOS_DEV = "grupos_desarrollador"

# Validación y remuestreo
CV_TEMPORAL_SPLITS = 5            # validación hacia adelante dentro de train
N_ITER_BUSQUEDA = 40              # búsqueda aleatoria (regresión)
N_ITER_BUSQUEDA_CLASIF = 20
N_BOOTSTRAP = 1000                # contraste final (S2-07)
N_BOOTSTRAP_ABLACION = 200        # errores estándar de la ablación (S2-05, S2-06)
N_REPETICIONES_PERMUTACION = 10   # S2-08
MIN_JUEGOS_SUBGRUPO = 100         # análisis de errores por subgrupo (S2-07)
MESES_SENSIBILIDAD_HISTORIAL = 24 # S2-06: sensibilidad de la madurez del historial

# Rejillas para elegir la regularización (S2-02)
ALPHAS_RIDGE = (0.001, 0.01, 0.1, 1, 10, 100, 1000)
ALPHAS_LASSO = (0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1)
L1_RATIOS = (0.1, 0.3, 0.5, 0.7, 0.9)

# Parámetros base ("sin ajustar"): S2-02, S2-03, S2-09
PARAMS_BASE = {
    "ridge": {"alpha": 1.0},
    "lasso": {"alpha": 0.001},
    "elasticnet": {"alpha": 0.001, "l1_ratio": 0.5},
    "logistica": {"C": 1.0, "max_iter": 1000},
    "rf": {"n_estimators": 300, "min_samples_leaf": 5, "max_features": 0.5, "n_jobs": -1},
    "hgb": {"learning_rate": 0.05, "max_iter": 300, "max_leaf_nodes": 31,
            "min_samples_leaf": 50, "l2_regularization": 1.0, "early_stopping": False},
}
# Espacios de búsqueda (S2-04). Lista = categórico; ("log", a, b) = log-uniforme; ("int", a, b) = entero uniforme.
ESPACIO_BUSQUEDA = {
    "rf": {"n_estimators": [300, 600], "max_depth": [None, 8, 12, 16], "min_samples_leaf": [1, 3, 5, 10, 20],
           "max_features": [0.2, 0.33, 0.5, 0.8, 1.0]},
    "hgb": {"learning_rate": ("log", 0.02, 0.2), "max_iter": [200, 400, 800], "max_leaf_nodes": [15, 31, 63],
            "min_samples_leaf": [20, 50, 100], "l2_regularization": [0.0, 0.1, 1.0, 10.0]},
}

# --- Se llenan al congelar (NO editar a mano fuera de los PR indicados) ---
PARAMS_CANDIDATO = {"modelo": None, "params": {}}                     # S2-04, dom 6 dic -> etiqueta candidato-v1
PARAMS_CLASIFICADOR = {"modelo": None, "params": {}, "umbral": None}  # S2-09, lun 7 dic 12:00
GRUPOS_FINALES = None   # tupla de grupos que se quedan (regla D-026); lun 7 dic 14:00
```
