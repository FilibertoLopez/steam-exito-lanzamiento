---
fecha: 2026-11-30
tema: Cierre del Sprint 1 y arranque del Sprint 2
hora: 21:23–22:01
asistentes: [Filiberto, Diana, Alejandra, Luis]
moderador: Filiberto
grabacion: 
codigo_grabacion: 
resumen_zoom: resumenes-zoom/2026-11-30-Cierre-sprint-1.md
transcripcion: transcripciones/2026-11-30-Cierre-sprint-1.txt
agenda: 2026-11-30-cierre-sprint-1-agenda.md
---

# 2026-11-30 Cierre del Sprint 1 y arranque del Sprint 2

Sesión por Zoom de 21:23 a 22:01 (≈ 38 min). Estaba citada a las 21:05, pero empezó tarde porque la clase de Filiberto terminó después de lo previsto. Asistieron los cuatro integrantes. Fuentes: [resumen de Zoom](resumenes-zoom/2026-11-30-Cierre-sprint-1.md) y [transcripción](transcripciones/2026-11-30-Cierre-sprint-1.txt). El enlace a la grabación no se registra aquí porque el repositorio es público (ver la propuesta A-023 en [revision-estado-2026-12-01](../revision-estado-2026-12-01.md)).

La [agenda preparada](2026-11-30-cierre-sprint-1-agenda.md) no se siguió punto por punto. La sesión se centró en el estado del Sprint 1, la disponibilidad de cada quien para el Sprint 2 y el enfoque de la presentación. **Las preguntas técnicas del punto 3 de la agenda no se trataron** (ver [Temas que no se trataron](#temas-que-no-se-trataron)).

## Agenda (como ocurrió)

1. **Estado del Sprint 1 por integrante** (21:25–21:33).
2. **Secciones 3 y 4 del reporte y enfoque de la presentación** (Filiberto y Alejandra, 21:33–21:39).
3. **Cómo se planeó el Sprint 1 y arquitectura del pipeline** (pregunta de Luis, 21:39–21:44).
4. **Alcance del Sprint 2 y disponibilidad de cada integrante** (Alejandra, 21:44–21:52).
5. **Sprints y metodología ágil** (pregunta de Luis, explicación de Filiberto y Alejandra, 21:52–21:59).
6. **Siguientes pasos** (21:59–22:01).

## Avances por integrante

| Integrante | Avance desde la sesión anterior | Pendiente al cierre de la sesión |
|---|---|---|
| Filiberto | S1-01 a S1-03 en `main` (#25, #37, #38); revisó y aprobó los PR de Luis (#30, #41, #42); A-012 (#39, #43) y S1-R1 (#40). Subió como borrador el notebook de integración (S1-14, #45), que en ese momento corría con sus funciones, una o dos de Luis, una de Diana y las de Alejandra. | Revisar el reporte de Luis (S1-R2, #44, subido unas dos horas antes) y terminar la integración (S1-14). |
| Diana | Respondió los comentarios de Luis en #28 (S1-07) y aplicó los cambios. Luis aprobó y fusionó #35 (S1-09) alrededor de una hora antes de la sesión. | Aplicar en #33 (S1-08) el mismo cambio de #28 (nombres de funciones en lowerCamelCase, sin guion bajo); subir su sección del reporte (S1-R3, §6) y revisar el reporte de Alejandra (#36). |
| Alejandra | S1-10 a S1-13 revisados y aprobados por Diana; los fusionó (#29, #31, #32 y #34) y actualizó su rama del reporte (S1-R4, #36) con `main`. | Revisar el notebook de integración de Filiberto (#45) y publicar el plan del Sprint 2. |
| Luis | S1-04 a S1-06 en `main` (#30, #41, #42) y su sección del reporte (S1-R2, #44). Revisó a Diana: aprobó y fusionó #35. | Volver a revisar #28 y revisar #33. |

## Discusión

### Reportes y secciones 3 y 4

- Alejandra propuso que los borradores del reporte se refinen después, con la corrida final de los datos, antes de la entrega; no bloquean el avance (D-029).
- Filiberto explicó que las secciones 3 y 4 del reporte justifican las variables con la literatura (entre otros, un artículo de McKinsey), aunque varias de las variables que mencionan los artículos no están en Steam. Pidió a todos avisar si algo de esas secciones no es coherente con los modelos que se van a hacer (A-032).

### Enfoque de la presentación

- La presentación simula un *buyer pitch* ante inversionistas. Si el desempeño del modelo es modesto, se presenta como la primera versión del algoritmo con las variables disponibles, y como siguientes pasos se proponen nuevas fuentes de datos o variables (D-031).
- La parte técnica se justifica a fondo en el reporte.

### Planeación y arquitectura del pipeline

- A pregunta de Luis, Alejandra explicó que armó las tareas a partir de las conclusiones del EDA unificado y de las notas de las sesiones, y las ordenó por dependencias.
- Filiberto destacó el diseño del pipeline: módulos independientes con entradas y salidas definidas, un archivo de configuración para cambiar parámetros (por ejemplo, el periodo) sin tocar el código, y una ejecución rápida. El cuello de botella esperado son los modelos, no la limpieza.

### Sprint 2

- **Alcance** (Alejandra): marco de evaluación (métricas, partición, referencia con la media de entrenamiento), modelos lineales regularizados (Ridge, Lasso, ElasticNet) dentro de un `Pipeline`, modelos de árboles (bosque aleatorio y *gradient boosting*), ajuste de hiperparámetros y pruebas de sensibilidad al quitar parte de los datos. El Sprint 3 queda para el reporte y la presentación (D-030).
- **Disponibilidad:**
  - **Filiberto:** puede cualquier día; tiene clases por la mañana de martes a jueves y el lunes de 18:00 a 21:00.
  - **Luis:** prefiere trabajar al principio de la semana, porque a partir del miércoles empieza otro proyecto individual.
  - **Diana:** puede a partir del jueves, porque tiene una entrega el miércoles.
  - **Alejandra:** puede más hacia jueves y viernes, porque tiene una entrega de trabajo.
- Con eso, Alejandra asignará primero a Luis, luego a Filiberto y después a Diana y a ella misma (D-030). Publicaría el plan la tarde del 1 de diciembre (A-028).
- Luis preguntó si hay que cerrar el Sprint 1 en GitHub antes de empezar el 2. La respuesta fue que basta con respetar las dependencias entre tareas.

### Sprints y metodología ágil

Filiberto y Alejandra explicaron la idea de los sprints: periodos fijos (de una o dos semanas) en los que lo que no se termina pasa al siguiente sprint, tareas chicas para estimar mejor y avance medido en entregables concretos, no en porcentajes. El objetivo del Sprint 1 era el pipeline de limpieza; el del Sprint 2, el modelo base y los modelos adicionales.

## Decisiones

Registradas en [acuerdos.md](../acuerdos.md#decisiones-vigentes):

- **D-029** Los borradores del reporte (S1-R1 a S1-R4) no bloquean el avance: se refinan de forma iterativa y se actualizan con la corrida final antes de la entrega.
- **D-030** El proyecto sigue con dos sprints más: el Sprint 2 para el modelado y el Sprint 3 para el reporte y la presentación. Las tareas del Sprint 2 se asignan según la disponibilidad: primero Luis, luego Filiberto y después Diana y Alejandra.
- **D-031** La presentación final se plantea como un *buyer pitch*; si el desempeño es modesto, se presenta como una primera versión del algoritmo, con siguientes pasos (nuevas fuentes de datos y variables).

## Acuerdos

Copiados a [acuerdos.md](../acuerdos.md). Los números A-021 a A-026 ya los usan las propuestas de [revision-estado-2026-12-01](../revision-estado-2026-12-01.md) (§9) y los planes de los Sprints 2 y 3, así que los acuerdos de esta sesión empiezan en A-027.

| ID | Acuerdo | Responsable | Fecha límite |
|---|---|---|---|
| A-027 | Cerrar los pendientes del Sprint 1 y fusionarlos en `main` | Todos | 2026-12-01 |
| A-028 | Publicar el plan del Sprint 2 con tareas asignadas según la disponibilidad | Alejandra | 2026-12-01 |
| A-029 | Enviar a Alejandra la disponibilidad de la semana para el Sprint 2 | Todos | 2026-11-30 |
| A-030 | Revisar el reporte de Luis (S1-R2, #44) y terminar el notebook de integración (S1-14) | Filiberto | 2026-12-01 |
| A-031 | Aplicar en #33 el cambio de nombres de #28 y subir la sección §6 del reporte (S1-R3) | Diana | 2026-12-01 |
| A-032 | Revisar las secciones 3 y 4 del reporte y avisar de cualquier incoherencia con los modelos del Sprint 2 | Todos | 2026-12-02 |

## Revisión de acuerdos anteriores

No se leyeron en voz alta; el status se actualizó con el estado de GitHub al 2026-12-01.

| ID | Status nuevo | Comentario |
|---|---|---|
| A-003 | Cumplido | S1-12 (#32) fusionado el 2026-11-30, con la tabla de sensibilidad a 30, 50 y 100 reseñas y al periodo. El umbral final (0002) sigue abierto (A-010). |
| A-004 | Cumplido | S1-07 (#28) y S1-08 (#33) fusionados el 2026-12-01. |
| A-007 | Cumplido | S1-06 (#42), fusionado el 2026-11-30. |
| A-010 | En curso | No se trató: 0002 y 0004 siguen como propuesta. Pasa a la reunión de arranque del Sprint 2. |
| A-013 | Pendiente | No se trató. |
| A-014 | En curso | Alejandra publicó el plan de los Sprints 2 y 3 el 2026-12-01 (#74); falta aprobarlo en la reunión de arranque. |
| A-016 | En curso | Resumen y transcripción de esta sesión subidos el 2026-12-01; el enlace a la grabación no se publica en el repositorio público. |
| A-017 | En curso | S1-01 a S1-13 en `main`; S1-14 (#45) en revisión. |
| A-018 | En curso | Faltan la revisión de Alejandra a #45 y la aprobación de Diana a #36. |

## Temas que no se trataron

Quedaron pendientes los temas de los puntos 3 a 6 de la [agenda](2026-11-30-cierre-sprint-1-agenda.md), que pasan a la reunión de arranque del Sprint 2:

- Periodo de la muestra: confirmar D-002 y el año de inicio; cerrar la decisión 0004 (A-010).
- Umbral de reseñas (decisión 0002) y definición del universo de S1-12.
- Duplicados de contenido: ¿conservar todas las fichas?
- Plataformas: usar Mac, Linux y número de plataformas, y dejar Windows fuera.
- Logros y sitio web como Pre\*; el plan del Sprint 2 lo propone como D-027, junto con el correo de soporte.
- Umbral de categorías (42 o 35).
- Fijar `pandas>=3` en `requirements.txt` (incluido en S2-00).
- Formato del reporte (A-013) y revisión de acuerdos.

## Notas sobre el resumen de Zoom

El resumen automático tiene imprecisiones; esta nota es la versión que manda:

| Dice el resumen | Según la transcripción y el repositorio |
|---|---|
| Luis «aprobó y realizó merge de al menos dos issues de Diana durante la sesión» | Luis dijo que había aprobado y fusionado uno, el de S1-09 (#35), alrededor de una hora antes. #28 y #33 los fusionó el 2026-12-01. |
| Las tareas de «Luis y Diana» se programarán a partir del miércoles o jueves | Luis prefiere trabajar al principio de la semana, porque a partir del miércoles empieza otro proyecto; la que empieza el jueves es Diana. Por eso el plan pone a Luis primero. |
| Diana debe «subir el issue 6 (reporte)» | Es su sección §6 del reporte (S1-R3, issue #19). |
| Alejandra tiene pendiente «revisar el reporte de Filiberto» | Lo que Filiberto subió antes de su clase es el notebook de integración (S1-14, #45). Su sección del reporte (S1-R1, #40) ya estaba en `main`. |
| «Modelo baseline (regresión lineal simple)» | En la sesión, Alejandra mencionó la referencia con la media de entrenamiento como parte del marco de evaluación; el plan del Sprint 2 define tres referencias: la media de entrenamiento, la cohorte previa y una regresión lineal sin regularizar. |

## Después de la sesión (al 2026-12-01)

- Filiberto revisó #44 (S1-R2) y lo fusionó con sus sugerencias.
- Luis fusionó #28 (S1-07) y #33 (S1-08).
- Alejandra publicó los planes de los Sprints 2 y 3, la revisión de estado del proyecto y los issues #46 a #73 (#74).
- Filiberto terminó la integración: el pipeline corre sin pendientes y #45 quedó listo para revisión de Alejandra.

## Próxima sesión

- **Fecha propuesta:** reunión de arranque del Sprint 2, miércoles 2026-12-02 a las 21:05, 20 minutos (propuesta A-026 de [revision-estado-2026-12-01](../revision-estado-2026-12-01.md)). Por confirmar.
- **Temas:** aprobar los planes de los Sprints 2 y 3 (A-014), las decisiones propuestas D-023 a D-028 y los temas que no se trataron en esta sesión.
