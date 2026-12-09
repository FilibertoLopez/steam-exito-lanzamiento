---
titulo: Sprint 3 — Reporte final, repositorio reproducible y presentación
ubicacion: docs/equipo/sprint-3-tareas.md
periodo: 2026-12-11 a 2026-12-15
actualizado: 2026-12-01
---

# Sprint 3: reporte, repositorio y presentación

**Meta:** reporte completo, repositorio reproducible con la etiqueta `v1.0-entrega` y archivo `.pptx` de la presentación entregados el **domingo 13 de diciembre** a más tardar a las 11:59 p. m., y presentación ejecutiva el **martes 15 de diciembre** (15 minutos de exposición y 5 de preguntas; los cuatro exponen).

> **Fechas:** la entrega del reporte, del repositorio y del archivo `.pptx` de la presentación es el domingo 13, a más tardar a las 11:59 p. m. (D-032, confirmada el 2026-12-03; el PDF de lineamientos decía martes 8). Los ensayos son el lunes 14, con la versión entregada. La presentación es el martes 15 de diciembre, de 10:00 a 12:45, en el salón 111 de Río Hondo (A-022, confirmado el 2026-12-08). El Sprint 2 cierra el jueves 10, así que **las secciones se redactan conforme terminan las tareas del Sprint 2**; el Sprint 3 es ensamble, verificación y presentación.

## 1. Cómo se reparte el reporte

La estructura sigue los 15 apartados de §4.1.1 de los lineamientos. Cada sección la escribe quien produjo el resultado, la revisa otra persona y alguien distinto verifica las cifras.

| § | Sección | Escribe | Archivo fuente | Revisa |
| --- | --- | --- | --- | --- |
| 1–2 | Portada y resumen ejecutivo | Luis | `docs/00-indice.md` | Filiberto |
| 3–4 | Introducción y formulación (cierre) | Filiberto | `docs/01-planteamiento.md` | Alejandra |
| 5 | Fuentes de datos | Luis (PR #44) | `docs/02-diccionario-datos.md` | Filiberto |
| 6 | Análisis exploratorio | Diana (S1-R3) | `docs/03-analisis-exploratorio.md` | Luis |
| 7 | Preparación e ingeniería de variables | Alejandra (PR #36) | `docs/04`, `docs/05` | Diana |
| 8 | Metodología y modelos | Filiberto | `docs/07b-modelos-lineales-y-ajuste.md` | Alejandra |
| 9 | Estrategia de evaluación y validación | Luis | `docs/07-exploracion-modelos.md` | Filiberto |
| 10.1–10.2 | Resultados y comparación en validación | Filiberto | `docs/07b-modelos-lineales-y-ajuste.md` | Alejandra |
| 10.3 | Ablación | Diana | `docs/06-seleccion-variables.md` | Luis |
| 10.4 | Resultado final en prueba y clasificación | Alejandra | `docs/08-evaluacion-interpretacion.md` | Diana |
| 11 | Interpretación y discusión | Luis | `docs/08b-interpretacion.md` | Filiberto |
| 12 | Conclusiones y recomendaciones | Filiberto | `docs/09-conclusiones.md` | Alejandra |
| 13 | Limitaciones y extensiones | Diana | `docs/09b-limitaciones.md` | Luis |
| 14–15 | Referencias y anexos | Luis | `references/referencias.bib` | Filiberto |

## 2. Calendario

| Fecha | Tareas |
| --- | --- |
| **Jue 10 dic** | Cierre del Sprint 2 · plantilla de la presentación (S3-13) · arranca S3-03 con los resultados de S2-08 |
| **Vie 11 dic** | Arranca el Sprint 3 · formato y esqueleto del reporte (S3-08, cierra A-013) · S3-05, S3-07, S3-10 y S3-11 · diapositivas por bloque |
| **Sáb 12 dic** | PR y merge de todas las secciones (S3-01 a S3-07) · verificación de cifras (S3-09) · lectura cruzada (S3-18) · cierre del repositorio (S3-10, S3-11) |
| **Dom 13 dic** | Al inicio del día, bloques de la presentación (S3-14 a S3-16) · integración del `.pptx` (S3-13) · correcciones · congelado del reporte · prueba de reproducibilidad (S3-12) · **entrega de reporte, repositorio y `.pptx`, a más tardar a las 11:59 p. m.** |
| **Lun 14 dic** | Dos ensayos cronometrados con la presentación entregada y ronda de preguntas (S3-17) |
| **Mar 15 dic** | **Presentación**, de 10:00 a 12:45, salón 111 de Río Hondo |

Las tareas S3-01, S3-02 y S3-04 pueden empezar antes, en cuanto termine la tarea del Sprint 2 de la que dependen (ver «Inicio» en cada una).

## 3. Reparto

La sección de resultados de cada análisis la escribe quien lo produjo. El cierre del repositorio se divide entre código (Filiberto) y documentación (Diana), con una **prueba independiente** de Alejandra, que no cerró el repo.

| Persona | Tareas del Sprint 3 |
| --- | --- |
| Luis | S3-02, S3-03, S3-07, S3-14 |
| Filiberto | S3-01, S3-06, S3-10, S3-13 |
| Diana | S3-04, S3-09, S3-11, S3-15 |
| Alejandra | S3-05, S3-08, S3-12, S3-16 |
| Todos | S3-17, S3-18 |

## 4. Presentación: reparto de 15 minutos

| Bloque (§4.3.1 de los lineamientos) | Minutos | Expone |
| --- | ---: | --- |
| 1 Contexto y relevancia · 2 Objetivos | 3 | Filiberto |
| 3 Datos y metodología | 3 | Luis |
| 4 Modelos desarrollados (incluye ablación) | 3 | Diana |
| 5 Evaluación y resultados | 3 | Alejandra |
| 6 Hallazgos e interpretación | 1.5 | Luis |
| 7 Conclusiones y recomendaciones de negocio | 1.5 | Filiberto |

## 5. Definición de terminado del Sprint 3

- [ ] Reporte en PDF con las 15 secciones, tablas y figuras numeradas y explicadas, referencias completas y cero `[PENDIENTE]`.
- [ ] `scripts/verificar_cifras.py` sin discrepancias entre reporte y `reports/metrics/`.
- [ ] Repositorio: README con instrucciones, `requirements.txt` con versiones mínimas, comando único que reproduce los resultados, `pytest` en verde, sin material temporal ni enlaces con credenciales, etiqueta `v1.0-entrega`.
- [ ] Prueba de reproducibilidad independiente superada.
- [ ] Presentación de 15 minutos ensayada y en PDF, con preguntas probables por bloque.

## 6. Riesgos

| Riesgo | Qué hacer |
| --- | --- |
| Los resultados del Sprint 2 llegan tarde (cierre el 10) | Las secciones se escriben con la estructura y las tablas vacías desde antes; las cifras se llenan al llegar |
| Cifras del reporte distintas a las del código | S3-09 las compara automáticamente |
| Git LFS agota su cuota de ancho de banda al clonar | Verificar el tamaño de `data/raw`, documentar cómo obtener los datos y probarlo en S3-12 |
| Quien califica no puede instalar el entorno | Versiones mínimas y comando único probados en una máquina limpia |

## 7. Tareas

### S3-01 · Reporte §8 Metodología y modelos y §10.1–10.2 Resultados y comparación en validación

**Responsable:** Filiberto · **Revisa:** Alejandra · **Rama:** `filiberto/s3-01-metodologia`

**Inicio:** Desde que termine S2-04 (Lun 7 dic) · **Fecha límite:** Sáb 12 dic · **Depende de:** S2-04

**Archivos de los que eres dueño/a:** docs/07b-modelos-lineales-y-ajuste.md · **Acuerdos:** A-013

**Por qué esta tarea y por qué tú:** Sección 8 de la estructura sugerida (lineamientos §4.1.1). Justifica los algoritmos elegidos y los descartados, con base en las notas de clase.

**Qué se te pide (requisitos):**
- Describir los baselines, OLS, Ridge/Lasso/ElasticNet, bosque aleatorio y gradient boosting: qué son, por qué se eligieron para este problema (muchas variables binarias, no linealidades, interacciones) y qué hiperparámetros tienen.
- Explicar Pipelines (imputación y estandarización dentro de cada fold), la búsqueda aleatoria con validación temporal y el espacio de búsqueda.
- Justificar lo que **no** se usó (KNN, SVM, redes, no supervisado, NLP D-007) con el criterio de minimalismo de los lineamientos §6.
- Incluir una tabla de modelos con familia, parámetros, preprocesamiento y razón de inclusión.
- §10.1–10.2: tabla comparativa de todos los modelos en validación (RMSE, MAE, sesgo, brecha train–validación, `supera_baselines`) con interpretación, y resultado del ajuste de hiperparámetros (resumen; la bitácora completa va a anexos).

**Entregables:**
- `docs/07b-modelos-lineales-y-ajuste.md` completo (§8 y §10.1–10.2)

**Criterios de aceptación específicos:**
- [ ] Un lector con conocimientos de ML entiende qué se entrenó y por qué sin abrir el código
- [ ] Las cifras coinciden con `06_comparacion_validacion.csv` y `07_*`

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-02 · Reporte §9 Estrategia de evaluación y validación

**Responsable:** Luis · **Revisa:** Filiberto · **Rama:** `luis/s3-02-evaluacion`

**Inicio:** Desde Jue 3 dic (S2-01 fusionado) · **Fecha límite:** Sáb 12 dic · **Depende de:** S2-01

**Archivos de los que eres dueño/a:** docs/07-exploracion-modelos.md · **Acuerdos:** A-013, D-020, D-023, D-024, D-025

**Por qué esta tarea y por qué tú:** Sección 9. Es la sección donde se demuestra la ausencia de fuga y se justifica la partición (lineamientos §3.5).

**Qué se te pide (requisitos):**
- Justificar la partición temporal 70/15/15 (Tabla 4.1, deriva de la media de 0.713 a 0.834) y el protocolo: ajuste en validación, prueba una sola vez.
- Definir métricas (RMSE, MAE, sesgo = media de y − ŷ; AUC, precisión, recall) y por qué cada una.
- Describir los baselines y la regla D-023, la validación hacia adelante y la partición agrupada por desarrollador.
- Tabla de **prevención de fuga**: cada regla anti-fuga (reglas de integración §5), dónde se implementa y cómo se prueba; incluir la limitación de las reseñas acumuladas hasta 2026 en el historial.
- Discusión de posibles problemas de generalización (deriva temporal, selección por umbral de reseñas).

**Entregables:**
- `docs/07-exploracion-modelos.md` §Partición, §Métricas y §Validación

**Criterios de aceptación específicos:**
- [ ] Cada regla anti-fuga tiene archivo y prueba citados

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-03 · Reporte §11 Interpretación y discusión

**Responsable:** Luis · **Revisa:** Filiberto · **Rama:** `luis/s3-03-interpretacion`

**Inicio:** Jue 10 dic · **Fecha límite:** Sáb 12 dic · **Depende de:** S2-08

**Archivos de los que eres dueño/a:** docs/08b-interpretacion.md · **Acuerdos:** A-013

**Por qué esta tarea y por qué tú:** Sección 11: qué factores importan y qué hipótesis se sostienen. La escribe quien produjo la interpretación (S2-08).

**Qué se te pide (requisitos):**
- Importancia por permutación y dependencia parcial, con las figuras de S2-08 explicadas.
- Tabla de H1–H6 con estado final y evidencia, y diferencias de desempeño entre modelos.
- Implicaciones prácticas y advertencia explícita: importancia no implica causalidad; matices de Pre\* y de las reseñas acumuladas en el historial.

**Entregables:**
- `docs/08b-interpretacion.md` completo

**Criterios de aceptación específicos:**
- [ ] Los seis estados de hipótesis coinciden con `08_contraste_hipotesis.csv`

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-04 · Reporte §10.3 Ablación y §13 Limitaciones y posibles extensiones

**Responsable:** Diana · **Revisa:** Luis · **Rama:** `diana/s3-04-ablacion-limitaciones`

**Inicio:** Mar 8 dic (S2-05 cerrado) · **Fecha límite:** Sáb 12 dic · **Depende de:** S2-06

**Archivos de los que eres dueño/a:** docs/06-seleccion-variables.md (§10.3), docs/09b-limitaciones.md (§13) · **Acuerdos:** A-013

**Por qué esta tarea y por qué tú:** Diana conoce mejor las limitaciones (auditoría Pre*, reseñas acumuladas en el historial).

**Qué se te pide (requisitos):**
- §10.3: resultados de la ablación por grupo, con y sin Pre*, con y sin historial, partición agrupada, *cold start* y sensibilidad de madurez, con interpretación.
- §13: supuestos y limitaciones (asociación y no causalidad; Pre* es el valor actual; reseñas acumuladas hasta 2026; sesgo de selección por umbral de reseñas; variables ausentes como seguidores y *wishlists*; deriva temporal) y extensiones posibles (precio al lanzamiento con histórico, NLP, intervalos conformales).
- Cada limitación indica a qué resultado afecta y en qué dirección.

**Entregables:**
- §10.3 en `docs/06-seleccion-variables.md` y §13 en `docs/09b-limitaciones.md`

**Criterios de aceptación específicos:**
- [ ] Ninguna limitación queda sin vincularse a un resultado

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-05 · Reporte §10.4 Resultado final en prueba, análisis de errores y clasificación

**Responsable:** Alejandra · **Revisa:** Diana · **Rama:** `alejandra/s3-05-prueba-interpretacion`

**Inicio:** Mié 9 dic · **Fecha límite:** Sáb 12 dic · **Depende de:** S2-07, S2-09

**Archivos de los que eres dueño/a:** docs/08-evaluacion-interpretacion.md · **Acuerdos:** A-013

**Por qué esta tarea y por qué tú:** Cierra la narrativa de resultados: qué tan bien predice el modelo en lanzamientos nuevos.

**Qué se te pide (requisitos):**
- Tabla final en prueba del modelo y los baselines con IC de 95 %, veredicto sobre H0 y análisis de errores por cohorte, género, precio e historial.
- Resultados del clasificador de `y_bueno` (AUC, precisión, recall, umbral) en validación y prueba.

**Entregables:**
- `docs/08-evaluacion-interpretacion.md` completo

**Criterios de aceptación específicos:**
- [ ] Las cifras coinciden con `09_*` y `06d_*`

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-06 · Reporte §12 Conclusiones y recomendaciones de negocio; cierre de §3 y §4

**Responsable:** Filiberto · **Revisa:** Alejandra · **Rama:** `filiberto/s3-06-conclusiones`

**Inicio:** Vie 11 dic · **Fecha límite:** Sáb 12 dic · **Depende de:** S3-03, S3-04, S3-05

**Archivos de los que eres dueño/a:** docs/09-conclusiones.md (§12), docs/01-planteamiento.md · **Acuerdos:** A-013

**Por qué esta tarea y por qué tú:** Debe haber coherencia entre objetivos, metodología, resultados y conclusiones (lineamientos §4.1.2). Filiberto escribió §3–§4, así que cierra el círculo.

**Qué se te pide (requisitos):**
- §12: síntesis de resultados frente a la pregunta y los cinco objetivos específicos; recomendaciones para estudios e inversionistas **fundamentadas en la evidencia** (con su nivel de confianza y sin lenguaje causal).
- Cerrar §3–§4: quitar `[PENDIENTE]` (decisiones 0002 y 0004), actualizar Tabla 4.1 con la partición final y Tabla 4.2 con el estado final de H1–H6, y borrar las notas del borrador.
- Revisar que la pregunta, los objetivos y las conclusiones se respondan uno a uno (tabla de trazabilidad objetivo → resultado).

**Entregables:**
- `docs/09-conclusiones.md` §12 y `docs/01-planteamiento.md` cerrado

**Criterios de aceptación específicos:**
- [ ] Tabla de trazabilidad objetivo → resultado → conclusión

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-07 · Reporte §1–2 Portada y resumen ejecutivo, §14 Referencias y §15 Anexos

**Responsable:** Luis · **Revisa:** Filiberto · **Rama:** `luis/s3-07-portada-referencias`

**Inicio:** Vie 11 dic · **Fecha límite:** Sáb 12 dic · **Depende de:** S3-03, S3-05

**Archivos de los que eres dueño/a:** docs/00-indice.md, references/referencias.bib, docs/anexos.md (nuevo) · **Acuerdos:** A-013

**Por qué esta tarea y por qué tú:** Piezas que cierran el reporte. El resumen ejecutivo se escribe cuando ya existen los resultados.

**Qué se te pide (requisitos):**
- Portada con integrantes, curso, profesor y fecha.
- Resumen ejecutivo de una página: problema, datos, método, resultado principal con cifras y recomendación.
- Referencias completas en `referencias.bib` y en la lista final (incluir el dataset, scikit-learn y las notas del curso); verificar que cada cita del texto tiene entrada.
- Anexos: diccionario de variables por bloque, hiperparámetros del candidato, bitácora de búsqueda (resumen), tabla de acuerdos y decisiones.

**Entregables:**
- Portada, resumen, bibliografía y anexos

**Criterios de aceptación específicos:**
- [ ] Toda cita del texto aparece en la bibliografía y viceversa

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-08 · Ensamble y formato del reporte (A-013)

**Responsable:** Alejandra · **Revisa:** Diana · **Rama:** `alejandra/s3-08-ensamble-reporte`

**Inicio:** Vie 11 dic (esqueleto y formato) · Sáb 12 dic (versión final) · **Fecha límite:** Dom 13 dic (congelado a mediodía; entrega por la tarde) · **Depende de:** S3-01, S3-02, S3-03, S3-04, S3-05, S3-06, S3-07

**Archivos de los que eres dueño/a:** scripts/armar_reporte.sh (o .py), reports/conclusiones/reporte_final.pdf · **Acuerdos:** A-013

**Por qué esta tarea y por qué tú:** Convierte los archivos de `docs/` en un solo documento que cumple la estructura de 15 secciones y es autocontenido (lineamientos §4.1.3).

**Qué se te pide (requisitos):**
- **Viernes 11:** definir y publicar el formato (propuesta: Markdown → PDF con `pandoc`, `referencias.bib` y estilo APA 7) y un esqueleto con las 15 secciones, para que todos escriban sobre él. Cierra A-013.
- Numeración global y consecutiva de tablas y figuras, índice, lista de figuras y de tablas, y referencias cruzadas correctas.
- Orden de los archivos fuente: 01, 02, 03, 04, 05, 06, 07, 07b, 08, 08b, 09, 09b y anexos.
- Verificar que el PDF se genera desde un clon limpio con un solo comando.
- El PDF final se sube a `reports/conclusiones/` (Git LFS).

**Entregables:**
- `scripts/armar_reporte.*` y PDF final
- Esqueleto del viernes 11

**Criterios de aceptación específicos:**
- [ ] El PDF tiene las 15 secciones, numeración correcta y cero `[PENDIENTE]`

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-09 · Verificación de consistencia código–reporte y contra los lineamientos

**Responsable:** Diana · **Revisa:** Luis · **Rama:** `diana/s3-09-consistencia`

**Inicio:** Sáb 12 dic · **Fecha límite:** Sáb 12 dic · correcciones el Dom 13 · **Depende de:** S3-03, S3-04, S3-05

**Archivos de los que eres dueño/a:** docs/equipo/lista-verificacion-entrega.md (nuevo), scripts/verificar_cifras.py · **Acuerdos:** A-013

**Por qué esta tarea y por qué tú:** Los lineamientos piden consistencia entre los resultados del código y los del reporte (§4.2.1). Una persona distinta de quien escribió cada sección lo comprueba.

**Qué se te pide (requisitos):**
- `scripts/verificar_cifras.py`: extrae del texto las cifras clave (muestra, partición, RMSE, MAE, sesgo, AUC, ΔRMSE) y las compara con `reports/metrics/*.csv`; falla si difieren.
- Lista de verificación de §4.1.2 (redacción, referencias, tablas y figuras numeradas y explicadas, limitaciones, coherencia) y de §3.1–§3.7 contra el reporte.
- Informe de discrepancias con responsable y fecha; seguimiento hasta cerrarlas.

**Entregables:**
- `verificar_cifras.py`
- Lista de verificación firmada
- Informe de discrepancias

**Criterios de aceptación específicos:**
- [ ] Cero discrepancias abiertas antes del congelado del domingo 13

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-10 · Cierre del repositorio (a): pipeline desde cero, pruebas y versión

**Responsable:** Filiberto · **Revisa:** Alejandra · **Rama:** `filiberto/s3-10-cierre-repo`

**Inicio:** Vie 11 dic · **Fecha límite:** Sáb 12 dic · **Depende de:** S2-08

**Archivos de los que eres dueño/a:** requirements.txt, pyproject.toml, Makefile o scripts/correr_todo.py, pipeline.py · **Acuerdos:** A-008

**Por qué esta tarea y por qué tú:** El repositorio pesa lo mismo que el reporte en la calificación (33.3 %). Debe reproducirse de cero.

**Qué se te pide (requisitos):**
- Un único comando (`make todo` o `python scripts/correr_todo.py`) ejecuta pipeline, scripts S2 en orden y regenera tablas y figuras.
- `requirements.txt` con versiones mínimas (`pandas>=3`, `scikit-learn>=1.4`) y **sin librerías que no se usan** (revisar `xgboost`, `lightgbm`, `shap`).
- `pytest` en verde en un entorno nuevo; opcional: GitHub Action que corra las pruebas que no necesitan datos.
- Etiqueta `v1.0-entrega` y `CITATION`/licencia revisadas.

**Entregables:**
- Repo reproducible con comando único
- Etiqueta `v1.0-entrega`

**Criterios de aceptación específicos:**
- [ ] Clon limpio → entorno nuevo → resultados idénticos (verifica S3-12)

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

### S3-11 · Cierre del repositorio (b): README, documentación de datos y limpieza del repo público

**Responsable:** Diana · **Revisa:** Luis · **Rama:** `diana/s3-11-readme-limpieza`

**Inicio:** Vie 11 dic · **Fecha límite:** Sáb 12 dic · **Depende de:** S2-08

**Archivos de los que eres dueño/a:** README.md, data/README.md, por-clasificar/, docs/equipo/sesiones/README.md, references/articulos/ · **Acuerdos:** A-023

**Por qué esta tarea y por qué tú:** El repo es público. El README es lo primero que ve quien califique.

**Qué se te pide (requisitos):**
- README con descripción, resultados clave, estructura, instrucciones de ejecución (entorno, `git lfs pull`, datos, comando único), dependencias, semilla y mapa notebook ↔ script ↔ reporte.
- `data/README.md` completo: fuente, versión congelada, hash, licencia y cómo obtener los datos si falla Git LFS.
- Vaciar `por-clasificar/` (mover o borrar), **quitar de la tabla de sesiones los enlaces de grabación con códigos de acceso**, revisar si deben seguir públicas las transcripciones, y confirmar que no hay PDF con licencia restringida en `references/articulos/`.

**Entregables:**
- README y `data/README.md` finales
- Repo sin material temporal ni enlaces con credenciales

**Criterios de aceptación específicos:**
- [ ] Alguien ajeno entiende el proyecto y cómo correrlo en 5 minutos

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-12 · Prueba de reproducibilidad independiente

**Responsable:** Alejandra · **Revisa:** Diana · **Rama:** `alejandra/s3-12-reproducibilidad`

**Inicio:** Dom 13 dic · **Fecha límite:** Dom 13 dic (antes de entregar) · **Depende de:** S3-10, S3-11

**Archivos de los que eres dueño/a:** docs/equipo/lista-verificacion-entrega.md · **Acuerdos:** A-008

**Por qué esta tarea y por qué tú:** Quien no cerró el repo lo clona y lo corre, como lo haría el profesor.

**Qué se te pide (requisitos):**
- Clonar en una carpeta nueva, crear un entorno nuevo, `git lfs pull`, correr el comando único y `pytest`.
- Comparar tablas clave contra el reporte y anotar cualquier diferencia o paso que falló.

**Entregables:**
- Registro de la prueba (fecha, sistema, resultado)

**Criterios de aceptación específicos:**
- [ ] Todo corre sin intervención manual o los fallos quedan corregidos antes de las 18:00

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

### S3-13 · Presentación: plantilla, guion de 15 minutos y bloques 1, 2 y 7

**Responsable:** Filiberto · **Revisa:** Alejandra · **Rama:** `filiberto/s3-13-presentacion`

**Inicio:** Jue 10 dic · **Fecha límite:** Sáb 12 dic (plantilla) · Dom 13 dic, a más tardar a las 11:59 p. m. (versión final, entrega) · **Depende de:** S2-07

**Archivos de los que eres dueño/a:** reports/presentacion/presentacion.pptx (Git LFS), reports/presentacion/guion.md · **Acuerdos:** Lineamientos §4.3

**Por qué esta tarea y por qué tú:** Presentación ejecutiva de 20 minutos (15 de exposición y 5 de preguntas). Todos exponen (§4.3.2). Reparto por bloques del contenido sugerido (§4.3.1).

**Qué se te pide (requisitos):**
- Plantilla y estilo visual únicos; guion cronometrado: 1 contexto (2 min), 2 objetivos (1), 3 datos y metodología (3), 4 modelos (3), 5 evaluación y resultados (3), 6 hallazgos (1.5) y 7 conclusiones y recomendaciones de negocio (1.5).
- Hacer los bloques 1, 2 y 7 (Filiberto expone ≈ 4.5 min); 7 con recomendaciones accionables para un inversionista.
- Ensamblar los bloques de los demás el domingo 13 (los reciben al inicio del día) y cuidar coherencia de cifras con el reporte.
- Entregar `presentacion.pptx` a más tardar el domingo 13 a las 11:59 p. m., junto con el reporte y el repositorio.

**Entregables:**
- `presentacion.pptx` y `guion.md`

**Criterios de aceptación específicos:**
- [ ] Un mensaje por diapositiva, gráficas legibles, total ≤ 15 min en el ensayo

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-14 · Presentación: bloques 3 y 6 Datos y metodología; hallazgos e interpretación

**Responsable:** Luis · **Revisa:** Filiberto · **Rama:** `luis/s3-14-slides-datos`

**Inicio:** Vie 11 dic · **Fecha límite:** Dom 13 dic, **al inicio del día** (para dedicar la mayor parte del domingo a integrar el `.pptx`) · **Depende de:** S3-13

**Archivos de los que eres dueño/a:** reports/presentacion/presentacion.pptx · **Acuerdos:** Lineamientos §4.3

**Por qué esta tarea y por qué tú:** Luis expone datos y metodología (≈ 3 min) y hallazgos e interpretación (≈ 1.5 min).

**Qué se te pide (requisitos):**
- Entregar el bloque **al inicio del domingo 13**: Filiberto lo integra en `presentacion.pptx` ese mismo día y la presentación se entrega a más tardar a las 11:59 p. m.
- Bloque 3 (2–3 diapositivas): embudo de filas (151,023 → 28,708), bloques de variables y línea de tiempo de la partición.
- Bloque 6 (1–2 diapositivas): factores más importantes y estado de H1–H6.
- Cinco preguntas probables con su respuesta en `reports/presentacion/preguntas.md`.

**Entregables:**
- Diapositivas de los bloques 3 y 6 y preguntas probables

**Criterios de aceptación específicos:**
- [ ] Se explica la ausencia de fuga en menos de 30 segundos

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-15 · Presentación: bloque 4 Modelos desarrollados (incluye ablación)

**Responsable:** Diana · **Revisa:** Luis · **Rama:** `diana/s3-15-slides-modelos`

**Inicio:** Vie 11 dic · **Fecha límite:** Dom 13 dic, **al inicio del día** (para dedicar la mayor parte del domingo a integrar el `.pptx`) · **Depende de:** S3-13

**Archivos de los que eres dueño/a:** reports/presentacion/presentacion.pptx · **Acuerdos:** Lineamientos §4.3

**Por qué esta tarea y por qué tú:** Diana expone modelos y ablación (≈ 3 min): baselines, familias de modelos, ajuste y qué aporta cada grupo de variables.

**Qué se te pide (requisitos):**
- Entregar el bloque **al inicio del domingo 13**: Filiberto lo integra en `presentacion.pptx` ese mismo día y la presentación se entrega a más tardar a las 11:59 p. m.
- 2–3 diapositivas: tabla comparativa de modelos y figura de ablación por grupo.
- Cinco preguntas probables en `preguntas.md` (¿por qué estos modelos?, ¿qué pasa sin historial?, ¿y sin Pre*?).

**Entregables:**
- Diapositivas del bloque 4 y preguntas probables

**Criterios de aceptación específicos:**
- [ ] La figura de ablación se entiende sin explicación previa

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-16 · Presentación: bloque 5 Evaluación y resultados

**Responsable:** Alejandra · **Revisa:** Diana · **Rama:** `alejandra/s3-16-slides-resultados`

**Inicio:** Vie 11 dic · **Fecha límite:** Dom 13 dic, **al inicio del día** (para dedicar la mayor parte del domingo a integrar el `.pptx`) · **Depende de:** S3-13

**Archivos de los que eres dueño/a:** reports/presentacion/presentacion.pptx · **Acuerdos:** Lineamientos §4.3

**Por qué esta tarea y por qué tú:** Alejandra expone evaluación y resultados (≈ 3 min): resultado en prueba frente a los baselines y errores por subgrupo.

**Qué se te pide (requisitos):**
- Entregar el bloque **al inicio del domingo 13**: Filiberto lo integra en `presentacion.pptx` ese mismo día y la presentación se entrega a más tardar a las 11:59 p. m.
- 2–3 diapositivas: tabla final con IC y calibración o errores por subgrupo.
- Cinco preguntas probables (¿qué tan bueno es el modelo?, ¿cómo evitaron fuga?, ¿es causal?).

**Entregables:**
- Diapositivas del bloque 5 y preguntas probables

**Criterios de aceptación específicos:**
- [ ] Cada cifra coincide con `reports/metrics/09_*`

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-17 · Ensayo cronometrado y preparación de preguntas (todos)

**Responsable:** Todos · **Revisa:** Todos · **Rama:** `n/a`

**Inicio:** Lun 14 dic · **Fecha límite:** Lun 14 dic · **Depende de:** S3-13, S3-14, S3-15, S3-16

**Archivos de los que eres dueño/a:** reports/presentacion/preguntas.md · **Acuerdos:** Lineamientos §4.3.2

**Por qué esta tarea y por qué tú:** Todos deben poder responder sobre cualquier componente del proyecto (§2 y §4.3.2).

**Qué se te pide (requisitos):**
- Dos ensayos completos con cronómetro (≤ 15 min), con la versión del `.pptx` ya entregada; transiciones entre expositores ensayadas.
- Ronda de preguntas cruzadas: cada quien contesta sobre el bloque de otro.
- El reporte escrito, el repositorio de código y el archivo `.pptx` de la presentación deben entregarse a más tardar el domingo 13 de diciembre a las 11:59 p. m. (D-032).

**Entregables:**
- Ensayo realizado y `preguntas.md` consolidado

**Criterios de aceptación específicos:**
- [ ] Duración total entre 14 y 15 minutos

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.

### S3-18 · Revisión cruzada final del reporte completo (lectura de punta a punta)

**Responsable:** Todos · **Revisa:** Todos · **Rama:** `n/a`

**Inicio:** Sáb 12 dic · **Fecha límite:** Dom 13 dic (antes del congelado) · **Depende de:** S3-08

**Archivos de los que eres dueño/a:** reports/conclusiones/reporte_final.pdf · **Acuerdos:** Lineamientos §4.1.2

**Por qué esta tarea y por qué tú:** Cada integrante lee el reporte completo desde la perspectiva de un lector que no vio el código.

**Qué se te pide (requisitos):**
- Marcar con comentarios en el PDF o en un issue: lo que no se entiende, cifras que no cuadran, figuras sin explicar y saltos de lógica.
- El autor de cada sección resuelve sus comentarios antes del congelado de las 12:00.

**Entregables:**
- Comentarios resueltos

**Criterios de aceptación específicos:**
- [ ] Lista de comentarios sin pendientes a las 12:00 del domingo

**Definición de completo (aplica a toda tarea de este tipo):**
- [ ] Texto en el archivo de `docs/` indicado, con redacción formal, argumentación técnica y metodológica e interpretación en el contexto del problema (lineamientos §4.1.2).
- [ ] Tablas y figuras numeradas, tituladas y explicadas en el texto; ninguna captura sin interpretación.
- [ ] Cada cifra coincide con un archivo de `reports/metrics/` (se cita el archivo en el pie de tabla).
- [ ] Citas en el formato acordado (A-013) y entradas completas en `references/referencias.bib`.
- [ ] Sin marcas `[PENDIENTE]` ni notas de borrador.
- [ ] Revisión cruzada aprobada y merge a `main`.
