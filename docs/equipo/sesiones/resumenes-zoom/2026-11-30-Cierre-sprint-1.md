## Resultados clave

El equipo se encuentra en la fase final del **Sprint 1**, con la mayoría de las tareas completadas o en proceso de cierre inmediato. El **pipeline de limpieza de datos** está funcionando correctamente en sus componentes integrados hasta el momento, y se espera cerrarlo ese mismo día para iniciar el Sprint 2 al día siguiente. La planificación formal del Sprint 2 quedó pendiente para el día siguiente, con foco en el desarrollo del **modelo base (baseline)** y modelos de regresión regularizados, árboles de decisión y validación cruzada. La asignación de tareas se ajustará según la disponibilidad de cada integrante durante la semana.

---

## Estado del Sprint 1 por integrante

- **Luis Alberto:** Completó todos sus issues; se basó en los issues creados por Alejandra como referencia. El reporte fue lo último en subirse, aproximadamente 2 horas antes de la reunión, por lo que Filiberto aún no lo había revisado. Luis también aprobó y realizó merge de al menos dos issues de Diana durante la sesión.
- **Diana:** Respondió los comentarios de revisión de Luis e implementó las correcciones solicitadas en el issue 28; el issue 33 comparte la misma función y requiere el mismo ajuste de formato de nombres (sin guión bajo). Le falta subir el issue 6 (reporte) y revisar el reporte de Alejandra; confirmó que todo quedaría listo ese mismo día.
- **Alejandra:** Todas sus tareas fueron revisadas y aprobadas; realizó merge con `main` y actualizó los datos para mantener consistencia. Tiene pendiente revisar el reporte de Filiberto, subido justo antes de la clase de ese día.
- **Filiberto:** Subió un **notebook de integración** de forma preliminar, que incorpora funciones de Luis, Diana y Alejandra, además de las propias. El notebook está parcialmente completo pero el pipeline jala correctamente hasta donde se ha probado. Tiene pendiente revisar el reporte de Luis.

---

## Decisiones tomadas

- Los **reportes individuales** se refinarán de forma iterativa; no es bloqueante para el avance del sprint, ya que pueden actualizarse con una nueva corrida de datos antes de la entrega final.
- El **notebook de integración** subido por Filiberto es preliminar y será completado una vez que se cierren todos los pendientes del Sprint 1.
- La **planificación del Sprint 2** se realizará mañana por la tarde, no antes de la clase de las 8 a.m.
- Las tareas del Sprint 2 se asignarán considerando la disponibilidad de cada integrante: Luis y Diana tienen entregas de otras materias a principios de semana, por lo que sus tareas se programarán a partir del **miércoles-jueves**.

---

## Alcance del Sprint 2

- **Marco de evaluación:** definición de métricas, partición de datos y proporciones de entrenamiento/prueba.
- **Modelos a desarrollar:**
    - Modelo baseline (regresión lineal simple).
    - Modelos lineales regularizados: **Ridge, Lasso, ElasticNet**.
    - Modelos de árboles: **Random Forest** y **Gradient Boosting**.
- **Validación:** ajuste de hiperparámetros y pruebas de sensibilidad eliminando muestras para medir impacto en el desempeño.
- **Entregables finales del proyecto:** reportes completos y presentación tipo *Buyer Pitch*, simulando un escenario de negocio real.

---

## Enfoque de presentación y narrativa del proyecto

- El objetivo planteado en el documento de definición del problema es construir un modelo que permita predecir el éxito de un videojuego en función de variables disponibles en Steam.
- Si los resultados no alcanzan alta precisión, la estrategia es enmarcar el trabajo como una **primera versión del algoritmo** con las variables disponibles, y proponer como *next steps* la incorporación de nuevas fuentes de datos o variables adicionales.
- Filiberto encontró artículos de referencia (incluyendo uno de McKinsey) que respaldan la selección de variables predictoras, aunque algunas variables mencionadas en la literatura no están disponibles en Steam.
- Se recomienda revisar las **secciones 3 y 4** del reporte para verificar coherencia entre la justificación de variables y los modelos que se implementarán.

---

## Arquitectura del pipeline

- El pipeline está diseñado en **módulos independientes** (cajas negras intercambiables), lo que facilita reemplazar componentes sin afectar el resto del sistema.
- Existe un **archivo de configuración** que permite modificar parámetros como rangos de fechas sin tocar el código fuente.
- El rendimiento actual es rápido; dado que el pipeline se ejecuta una sola vez al inicio, el cuello de botella esperado estará en los modelos de predicción, no en la limpieza.
- La arquitectura fue diseñada por Alejandra siguiendo prácticas de desarrollo de software profesional: división por funciones, integración tipo rompecabezas, pruebas cruzadas.

---

## Contexto metodológico: Scrum y metodología ágil

- Los **Sprints** son unidades de tiempo fijas (típicamente 1-2 semanas); las tareas no completadas se trasladan al siguiente sprint sin modificar su duración.
- La metodología ágil surgió a finales de los 90 como respuesta a proyectos de software donde los requerimientos cambian frecuentemente o no están bien definidos desde el inicio.
- El término **Scrum** proviene del rugby: *sprint* hace referencia a las carreras con el balón, y *scrum* a la formación de empuje colectivo.
- El avance se mide en **entregables concretos**, no en porcentajes, para evitar ambigüedad sobre el estado real del proyecto.
- Herramientas complementarias como **Kanban** permiten mayor flexibilidad en la gestión de tareas dentro de cada sprint.

---

## Elementos de acción

- **Todos:** Cerrar pendientes del Sprint 1 y hacer merge a `main` antes del día siguiente.
- **Alejandra:** Publicar la planificación del Sprint 2 con tareas asignadas según disponibilidad, para la tarde del día siguiente.
- **Filiberto:** Revisar el reporte de Luis (subido ~2 horas antes de la reunión) y completar el notebook de integración.
- **Diana:** Corregir formato de nombres de funciones en el issue 33 (mismo ajuste que el 28) y subir el issue 6 del reporte.
- **Luis y Diana:** Enviar disponibilidad horaria de la semana a Alejandra para la asignación de tareas del Sprint 2.
- **Todos:** Revisar secciones 3 y 4 del reporte y señalar cualquier incoherencia con los modelos planificados.

---

## Próximos pasos

- Revisión rápida de avances en la clase del día siguiente (8 a.m.) o por WhatsApp.
- Llamada breve por la tarde si hay dudas tras leer la planificación del Sprint 2.
- Inicio formal del Sprint 2 una vez publicada la planificación de Alejandra.
