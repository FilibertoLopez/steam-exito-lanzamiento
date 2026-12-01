---
titulo: Revisión del estado del proyecto y criterios para el Sprint 2 (con plan de revisión)
ubicacion: docs/equipo/revision-estado-2026-12-01.md
actualizado: 2026-12-01
---

# Revisión del estado del proyecto (1 de diciembre de 2026)

Corte: repositorio `main` y PR/issues al **1-dic 04:13 UTC (30-nov 22:13, hora de CDMX)**.

## 1. Alcance de esta revisión

| Revisado | No revisado (hay que hacerlo localmente) |
| --- | --- |
| `sprint-1-tareas.md`, `reglas-de-integracion.md`, `acuerdos.md`, `CONTRIBUTING.md`, agenda del 30-nov, registro de sesiones | Contenido de los notebooks (`02_eda.ipynb` pesa 1.2 MB; solo revisé nombres, tamaños y las notas de los PR) |
| `config.py`, `pipeline.py`, `carga.py`, `muestra.py`, `evaluacion.py` en `main`; `variables_desarrollador.py` de la rama de #33 | Resultados de `pytest` y tiempos del pipeline (no tengo los datos; las cifras de pruebas salen de las descripciones de los PR) |
| Metadatos de los 45 PR y de los issues; milestone y etiquetas | Diffs completos de #28, #33, #36, #44 y #45 |
| Decisión 0003, hallazgos del EDA, `docs/01-planteamiento.md` | Transcripciones de las sesiones |
| Lineamientos del proyecto (PDF), temario, notas de clase (índice, §4.8 buenas prácticas, §2.12 y §2.17, Tarea 3) | Tareas 1 y 2, notebooks de clase, `docs/03` completo |

## 2. Plan de revisión (qué, cómo y quién)

Cada bloque dice cómo revisarlo y el estado: ✔ hecho en esta revisión, ☐ falta correrlo en una máquina con los datos.

| # | Qué revisar | Cómo | Estado |
| --- | --- | --- | --- |
| 1 | **Estado del sprint y dependencias** | `gh pr list --state all`, `gh issue list --milestone "Sprint 1"`; cruzar con la tabla de seguimiento de `sprint-1-tareas.md` | ✔ (§3) |
| 2 | **Estructura del repositorio** | Árbol de `main`: `src/`, `tests/`, `scripts/`, `notebooks/`, `docs/`, `reports/`, `references/` | ✔ (§4) |
| 3 | **Contrato y reglas de integración** | Leer `config.py`, `contrato.py`, `pipeline.py`; verificar prefijos, un dueño por archivo y firmas | ✔ parcial; ☐ ejecutar `pytest -q` |
| 4 | **Pipeline de punta a punta** | `git lfs pull && python -m steam_exito.pipeline`; debe terminar sin pendientes, en < 2 min por bloque, con 28,708 juegos y la partición 20,098 / 4,311 / 4,299 | ☐ (depende de #28 y #33) |
| 5 | **Fuga de información** | Las tres pruebas obligatorias de S1-07 (futuro, mismo día, madurez de 12 meses); revisar que `positive`/`negative` solo se usan en `y_`; revisar ventanas en `precio_pct_cohorte` | ✔ lectura de #33; ☐ ejecutar las pruebas |
| 6 | **EDA y decisiones** | Coherencia entre `docs/03`, `02_eda_hallazgos.md`, decisiones 0001–0004 y D-001 a D-022 | ✔ (§5) |
| 7 | **Notebooks** | `jupyter nbconvert --to notebook --execute` sobre 02a–02d, 03 y 04 con la versión congelada; confirmar salidas guardadas y figuras con prefijo | ☐ |
| 8 | **Reporte** | Mapear los 15 apartados de §4.1.1 contra `docs/` y los PR de reporte | ✔ (§6) |
| 9 | **Contra los lineamientos** | Tabla de §6 | ✔ |
| 10 | **Contra las notas de clase** | Tabla de §7 | ✔ |
| 11 | **Reproducibilidad por un tercero** | Clon limpio, entorno nuevo, `git lfs pull`, comando único | ☐ (S3-12) |
| 12 | **Privacidad, licencias y tamaño del repo público** | Revisar `docs/equipo/sesiones/`, `por-clasificar/`, `references/articulos/`, cuota de Git LFS | ✔ (§4, H-04); ☐ confirmar tamaño de `data/raw` |

## 3. Estado del Sprint 1

| Tarea | Responsable | PR | Estado real (1-dic) |
| --- | --- | --- | --- |
| S1-01 a S1-03 | Filiberto | #25, #37, #38 | ✔ en `main` |
| S1-04 a S1-06 | Luis | #30, #41, #42 | ✔ en `main` (el 30-nov) |
| **S1-07** historial del desarrollador | Diana | **#28** | ⏳ abierto; `mergeable: clean`; **sin revisor asignado** (el cuerpo dice «Revisor: Luis» pero GitHub no lo tiene solicitado) |
| **S1-08** historial del publisher | Diana | **#33** | ⏳ abierto; Luis solicitado; **su base es la rama de #28, no `main`** (la misma trampa que ya ocurrió con #27) |
| S1-09 auditoría Pre\* | Diana | #35 | ✔ fusionado el 1-dic 02:37 UTC |
| S1-10 a S1-13 | Alejandra | #29, #31, #32, #34 | ✔ fusionados el 1-dic entre 02:13 y 03:06 UTC (durante la reunión) |
| **S1-14** integración y notebooks 03/04 | Filiberto | **#45** | ⏳ borrador; su base (`f59b66b`) es anterior a los merges de Alejandra y Diana; falta conectar `dev_`, `pub_`, objetivo, muestra y partición |
| S1-R1 | Filiberto | #40 | ✔ |
| **S1-R2** fuentes de datos | Luis | **#44** | ⏳ abierto, sin revisor |
| **S1-R3** análisis exploratorio | Diana | — | ✗ sin PR |
| **S1-R4** preparación e ingeniería | Alejandra | **#36** | ⏳ abierto, revisor Diana |
| A-012 | Filiberto | #39, #43 | ✔ |

Milestone *Sprint 1*: 12 issues cerrados y **6 abiertos (#9, #10, #16, #18, #19, #20)**, con fecha de vencimiento 30-nov. La tabla de seguimiento de `sprint-1-tareas.md` está desactualizada (muestra como pendientes tareas que ya están fusionadas).

**Ruta crítica:** revisión de Luis a #28/#33 → Diana atiende comentarios → merge de #28, cambio de base de #33 y merge → Filiberto actualiza #45 y cierra S1-14 → tablas `steam_modelo.parquet` y `particion.parquet`. Todo el Sprint 2 cuelga de eso.

## 4. Hallazgos priorizados

| ID | Severidad | Hallazgo | Acción |
| --- | --- | --- | --- |
| H-01 | **Alta** | Sprint 1 sin cerrar: ver §3. El `dev_`/`pub_` (la señal más fuerte según el EDA) aún no está en `main` | S2-00, con contingencia de arrancar sin esas columnas |
| H-02 | **Alta** | **Artefactos desactualizados en `main`:** `reports/metrics/03_particion_cortes.csv` muestra 29,043 juegos (20,333 / 4,356 / 4,354; cortes 2021-10-27 y 2023-07-28), es decir, la versión previa a S1-04. La decisión 0003 dice 28,708 (20,098 / 4,311 / 4,299; cortes 2021-11-01 y 2023-08-02). La diferencia (335 juegos) es el filtro de no-juegos. Lo mismo puede ocurrir con `03_sensibilidad_muestra.csv` | Regenerar con el pipeline completo (S2-00); revisar la Tabla 4.1 del reporte |
| H-03 | **Alta (metodológica)** | **Las reseñas están acumuladas hasta la fecha de descarga (2026).** `dev_pct_pos_previo` usa el `pct_pos` final de los juegos previos, no el que se conocía el día del lanzamiento (Diana lo señaló en #28). La regla de 12 meses lo mitiga pero no lo elimina | Declararlo como limitación y medirlo: sensibilidad 12 vs 24 meses en S2-06 |
| H-04 | **Alta (privacidad)** | El repo **ya es público**, pero `docs/equipo/sesiones/README.md` sigue diciendo que es privado y trae **enlaces de grabación de Zoom con sus códigos de acceso**; además están las transcripciones completas (≈ 140 KB y 80 KB), `por-clasificar/` con archivos personales y `references/articulos/*.pdf` (aunque el PR #40 dice que los PDF no se suben) | Quitar enlaces y códigos (A-023), decidir si las transcripciones deben seguir públicas, vaciar `por-clasificar/`, revisar licencias de los PDF. Si ya se compartieron, **cambiar los códigos o borrar las grabaciones en Zoom** |
| H-05 | Media | `requirements.txt` sin versiones (`pandas` a secas, aunque el código necesita pandas ≥ 3) y con librerías que el plan no usa (`xgboost`, `lightgbm`, `shap`) | S2-00 fija `pandas>=3` y `scikit-learn>=1.4`; S3-10 elimina lo que no se use |
| H-06 | Media | **Fechas:** el PDF de lineamientos fija reporte y repo el martes 8 de diciembre 11:59 p. m.; `sprint-1-tareas.md` repite el 8; el equipo trabaja con reporte el 13 y presentación el 15. El calendario del curso marca la sesión 34 como «7–19 dic» | A-022: confirmar por escrito. El plan congela código y resultados el 8, así que cubre ambos casos |
| H-07 | Media | Los destinos del reporte (`docs/05` a `docs/09`) son *stubs* de 200–330 bytes; `07-exploracion-modelos.md` dice «Pendiente» en todo | Cada tarea del Sprint 2 deja su sección escrita |
| H-08 | Media | Reproducibilidad por terceros: los datos viven en 8 archivos de Git LFS y en un dataset privado de Kaggle; la cuota gratuita de LFS es limitada y quien califique no tiene acceso al dataset privado | Confirmar tamaño de `data/raw`, documentar un plan B en `data/README.md` y probar con S3-12 |
| H-09 | Baja | `acuerdos.md` (actualizado el 30-nov) mantiene abiertos A-003, A-004, A-010, A-013 y A-014; A-013 (formato del reporte y `referencias.bib`) lleva atrasado desde el 27-nov y bloquea el Sprint 3 | Cerrar en la reunión de arranque; S3-08 publica el formato el 9-dic |
| H-10 | Baja | No hay integración continua: `pytest` solo corre localmente | Opcional en S3-10: GitHub Action con las pruebas que no necesitan datos |
| H-11 | Baja | #33 trae una columna `valor` que no se usa y un ciclo en Python para juegos con varios publishers; la regla 8 pide < 2 min en 151,023 juegos | Que Luis mida el tiempo al revisar; solo optimizar si excede |

**Fortalezas** (para el reporte): contrato `@pasoLimpieza`/`@bloqueVariables` con verificación automática, un dueño por archivo, `verificarVersion()` con huella de `app_id`, bitácora de filas del pipeline, decisiones y acuerdos trazables, PR con plantilla y revisión cruzada, y reglas anti-fuga escritas y probadas.

## 5. Coherencia entre decisiones y datos

- La partición 70/15/15 (D-020) y el baseline de la decisión 0003 (RMSE 0.150, sesgo +0.067) son coherentes: la media de entrenamiento 0.764 frente a 0.831 en prueba da +0.067. Esa cifra se calculó con el EDA mirando la prueba; es un valor de referencia, y S2-07 la reproducirá con el pipeline final.
- **Cifra a vigilar:** la muestra pasa de 29,043 a 28,708 juegos al quitar los no-juegos (S1-04). Toda tabla que cite 29,043 o 20,333 debe regenerarse.
- La evidencia de H1–H6 en `docs/01` §4.6 es preliminar porque el EDA usó toda la muestra, incluido el periodo de prueba. El contraste formal es de S2-07 y S2-08.
- Preguntas abiertas del registro de sesiones: 0004 (periodo), si D-009 entra al modelo final (se decide con S2-06), plataformas (Mac y Linux entran; Windows no) y duplicados de contenido (propuesta: conservar todos). Deben quedar registradas en `acuerdos.md`.

## 6. Contraste con los lineamientos del proyecto final

| Lineamiento | Qué exige | Estado | Brecha y acción |
| --- | --- | --- | --- |
| §3.1 Formulación | Contexto, relevancia, objetivos, preguntas, justificación de ML | ✔ borrador en `docs/01` (PR #40 fusionado) | Quitar `[PENDIENTE]` (0002, 0004) en S3-06 |
| §3.2 Datos | Fuentes, variables, calidad, faltantes, inconsistencias, justificación de transformaciones | Parcial: `docs/04` completo; `docs/02` en #44 sin revisión; `docs/05` es un *stub* | Cerrar #44 y #36 |
| §3.3 EDA e ingeniería | EDA y variables justificadas | EDA ✔ (`02` y `02a`–`02d`); ingeniería: bloques en `main` salvo `dev_`/`pub_`; notebooks 03/04 en borrador | S2-00 |
| §3.4 Modelos | Baseline, alternativas, justificación, hiperparámetros, comparación | ✗ no iniciado | S2-01 a S2-04, S2-09 |
| §3.5 Evaluación | Métricas, partición justificada, validación, **fuga**, comparación, generalización | Partición y reglas anti-fuga ✔; faltan validación temporal, métricas y comparación | S2-01, S2-04; H-03 |
| §3.6 Interpretación | Hallazgos, diferencias, variables relevantes, limitaciones, implicaciones | ✗ | S2-07, S2-08 |
| §3.7 Conclusiones | Síntesis, recomendaciones, extensiones | ✗ | S3-06, S3-04 |
| §4.1 Reporte (15 apartados) | Estructura, calidad, autocontenido | §3–§5 y §7 en borrador; §1–2, §6 y §8–15 pendientes; formato sin decidir (A-013) | Sprint 3 |
| §4.2 Repositorio | README, dependencias, preparación, entrenamiento y evaluación, fuentes, semillas, consistencia con el reporte | README y semilla ✔; dependencias sin versiones; entrenamiento y evaluación ✗ | S2, S3-09 a S3-12 |
| §4.3 Presentación | 15 + 5 minutos, todos participan | ✗ | S3-13 a S3-17 |
| §5 Evaluación | 33.3 % reporte, 33.3 % repositorio, 33.3 % presentación | — | El repositorio pesa lo mismo que el reporte: de ahí S3-10 a S3-12 |
| §6 Criterio rector | Rigor, claridad, minimalismo, reproducibilidad | — | Modelos mínimos (OLS, Ridge/Lasso/ElasticNet, RF, HGB), sin KNN/SVM/redes (justificado); regla de parsimonia D-026 |

## 7. Contraste con lo visto en clase

| Tema de clase | Cómo se aplica | Riesgo o brecha |
| --- | --- | --- |
| Regresión lineal, residuos y error (Tareas 1–3) | Sesgo = media(y − ŷ) (residuo positivo = subestima); OLS como primer modelo | Mantener la misma convención de signo en todo el reporte |
| Generalización, sobreajuste, sesgo–varianza (clase 3) | Brecha train–validación en cada modelo; curvas de complejidad | — |
| Regularización: Ridge y Lasso, estandarización (clase 4) | S2-02, con escalado dentro del `Pipeline` | Escalar antes de partir es fuga (clase 5) |
| Transformaciones y *data leakage* (clase 5, §4.8.5) | Pipelines; prueba ausente de los objetos de datos; reglas anti-fuga | Reseñas acumuladas (H-03) |
| Validación cruzada y selección de hiperparámetros (clase 6) | Validación hacia adelante + búsqueda aleatoria (espacio grande, justificado frente a *grid*) | CV aleatoria no sirve aquí por la deriva temporal |
| Métricas de regresión y clasificación (clases 6 y 7) | RMSE/MAE/sesgo; AUC, precisión y recall | — |
| Ensambles: bosque aleatorio y boosting (clase 10) | S2-03 | — |
| Importancia: coeficientes, permutación, dependencia parcial; «importancia no implica causalidad» (§4.8.3–4.8.4) | S2-08; advertencia explícita en el texto | No usar lenguaje causal en las recomendaciones |
| Equidad y desempeño por subgrupos (§4.9) | Análisis de errores por cohorte, género y precio (S2-07) | — |
| Conformal prediction y confiabilidad (clase 11) | Opcional en S2-08 | No es parte de la definición de completo |
| KNN, SVM, redes, no supervisado | Descartados con justificación (maldición de la dimensionalidad, costo, interpretabilidad) | Explicarlo en §8 |

## 8. Criterios para avanzar

**Para arrancar el Sprint 2 (compuertas):**

| # | Criterio | Si falla |
| --- | --- | --- |
| G1 | #28 y #33 en `main` (con #33 apuntando a `main`) y `pytest` en verde | Arrancar con `permitirPendientes=True` |
| G2 | `python -m steam_exito.pipeline` sin pendientes | Idem |
| G3 | `steam_modelo.parquet` con 28,708 juegos; partición 20,098 / 4,311 / 4,299 | Investigar antes de modelar (regla de integración §9) |
| G4 | `dev_` y `pub_` con Spearman ≈ 0.47–0.48 y ≈ 0.45; cobertura ≈ 32–33 % | Revisar S1-07/08 |
| G5 | Parche de `config.py` del Sprint 2 fusionado | Nadie programa parámetros a mano |
| G6 | D-023 a D-028 aceptadas en la reunión de arranque | Cambiar en `sprint-2-tareas.md` antes de que se programe |
| G7 | Issues del Sprint 2 y 3 creados | Crear a mano con la plantilla |

**Para pasar de Sprint 2 a Sprint 3:** la definición de terminado de `sprint-2-tareas.md` §7. **Criterio de éxito del proyecto (fijado antes de ver resultados):** el modelo candidato supera a las dos referencias en prueba con un IC de 95 % de ΔRMSE que no incluye 0. Si no ocurre, el resultado se reporta como hallazgo y no se vuelve a ajustar con la prueba.

## 9. Acuerdos y decisiones por registrar

| ID | Texto | Responsable | Fecha |
| --- | --- | --- | --- |
| A-021 | Aprobar los planes del Sprint 2 y del Sprint 3 (cierra A-014) | Todos | 2026-12-02 |
| A-022 | Confirmar por escrito con el profesor las fechas de reporte, repositorio y presentación (13 vs 8 dic; hora y orden del 15) | Alejandra | 2026-12-02 |
| A-023 | Quitar enlaces y códigos de Zoom del repo público, vaciar `por-clasificar/`, revisar PDF y transcripciones | Filiberto | 2026-12-04 |
| A-024 | Crear milestones e issues de los Sprints 2 y 3 con el script | Alejandra | 2026-12-01 |
| A-025 | Redactar la nota 0005 con D-023 a D-028 | Filiberto | 2026-12-02 |
| A-026 | Reuniones: arranque (mié 2 dic, 21:05, 20 min) y revisión del Sprint 2 (mié 9 dic, 21:05) | Filiberto | 2026-12-02 |

D-023 a D-028: ver §6 de `sprint-2-tareas.md`.

## 10. Preguntas que necesitan respuesta del equipo

1. ¿El profesor confirmó reporte y repositorio el 13 de diciembre? El PDF dice 8.
2. ¿Aceptan **reajustar el modelo final con train ∪ validación** antes de la prueba (D-025)?
3. ¿Cuál es el responsable del repositorio de GitHub que puede activar protección de la rama `main` (exigir una revisión antes del merge)? Evitaría errores como el de #27.
4. ¿Las transcripciones y grabaciones pueden quedarse públicas?
