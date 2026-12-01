# Registro de sesiones

Una fila por sesión de Zoom (F = Filiberto, D = Diana, A = Alejandra, L = Luis). Las **grabaciones no se suben al repositorio** (son pesadas): se comparten como enlace a la nube de Zoom o a la carpeta compartida del equipo. Los resúmenes y transcripciones sí se guardan aquí porque son texto.

| Fecha | Tema | Asistentes | Notas de sesión | Resumen Zoom | Transcripción | Grabación | Acuerdos |
|---|---|---|---|---|---|---|---|
| 2026-11-22 | Exploración de datos | F, D, A, L | [notas](2026-11-22-exploracion-de-datos.md) | [resumen](resumenes-zoom/2026-11-22-exploracion-de-datos.md) | [txt](transcripciones/2026-11-22-exploracion-de-datos.txt) | [Zoom](https://us06web.zoom.us/rec/share/KMSer_E2vuT2Soo-Bg_wwVoEhs55-5wlIRt8xKIAZ09ZIuJXAZWPwCUpCdLMOwPh.hEf57Mp54VvxGSv1) (código: `6PXv&AUu`) | A-001 a A-007, D-001 a D-009 |
| 2026-11-25 | EDA unificado y plan del Sprint 1 ([agenda](2026-11-25-variables-y-limpieza.md)) | F, D, A, L | [notas](2026-11-25-EDA-y-sprint-1.md) | [resumen](resumenes-zoom/2026-11-25-EDA-y-sprint-1.md) | [txt](transcripciones/2026-11-25-EDA-y-sprint-1.txt) | [Zoom](https://us06web.zoom.us/rec/share/mjXNAyWh82GbfD91i3YbjEi222hi4KIu9pWpb5KuxM1pOwPN-wsJ2bEh0dkBC-jZ.TijxRE8Xf9C7GRUl?startTime=1795650233000) (código: `y@Fo%+V2`) | A-017 a A-020, D-014 a D-019; confirma A-008 a A-016 y D-010 a D-013 |
| 2026-11-30 | Cierre del Sprint 1 y arranque del Sprint 2 ([agenda](2026-11-30-cierre-sprint-1-agenda.md)) | F, D, A, L | [notas](2026-11-30-cierre-sprint-1.md) | [resumen](resumenes-zoom/2026-11-30-Cierre-sprint-1.md) | [txt](transcripciones/2026-11-30-Cierre-sprint-1.txt) | No se publica (repositorio público) | A-027 a A-032, D-029 a D-031; cierra A-003, A-004 y A-007 |

## Próxima sesión

- **Fecha propuesta:** 2026-12-02 (miércoles), 21:05 (hora de Ciudad de México), 20 minutos; por confirmar (propuesta A-026 de la [revisión de estado](../revision-estado-2026-12-01.md))
- **Lugar:** Zoom
- **Tema:** reunión de arranque del Sprint 2: aprobar los planes de los Sprints [2](../sprint-2-tareas.md) y [3](../sprint-3-tareas.md) (A-014), las propuestas A-021 a A-026 y D-023 a D-028, y las preguntas que no se trataron el 30-nov (ver la tabla siguiente y las [notas del 2026-11-30](2026-11-30-cierre-sprint-1.md#temas-que-no-se-trataron)).
- **Antes de la sesión:** cerrar los pendientes del Sprint 1 (A-027) y revisar las secciones 3 y 4 del reporte (A-032).
- **Acuerdos a revisar:** A-008 a A-010, A-013 a A-018 y A-027 a A-032 ([acuerdos](../acuerdos.md#acuerdos-abiertos)).

### Preguntas abiertas pendientes

| Pregunta | Origen | Contexto |
|---|---|---|
| ¿Se confirma D-002 (excluir 2025 y 2026)? ¿El periodo empieza en 2010, 2015, 2019 o sin límite inferior? | [2026-11-22](2026-11-22-exploracion-de-datos.md#preguntas-abiertas), [2026-11-25](2026-11-25-EDA-y-sprint-1.md#preguntas-abiertas) | Filiberto señaló el 25-nov que D-002 «todavía no» se decide. La evidencia sale de S1-12 (sensibilidad); decisión [0004](../../decisiones/0004-periodo-de-la-muestra.md). Mientras tanto: hasta 2024 y sin límite inferior (D-022). No se trató el 30-nov; pasa a la reunión de arranque |
| ¿Las variables derivadas de desarrollador y publisher (D-009) entran en el modelo final? | [2026-11-25](2026-11-25-EDA-y-sprint-1.md#preguntas-abiertas) | Depende de la ablación del Sprint 2; S1-07 y S1-08 ya están en `main` (2026-12-01) |
| ¿La plataforma (Windows, Mac, Linux) diferencia, si casi todos los juegos son para Windows? | [2026-11-22](2026-11-22-exploracion-de-datos.md#preguntas-abiertas) | No se trató el 25-nov. El EDA unificado indica que Mac y Linux se asocian con +0.05 sobre su cohorte; Windows es casi constante. S1-03 ya está en `main`; no se trató el 30-nov y pasa a la reunión de arranque |
| ¿Conservamos solo la ficha con más reseñas de cada grupo de duplicados de contenido (mismo nombre, fecha y desarrollador, distinto `app_id`)? | [Issue #3](https://github.com/FilibertoLopez/steam-exito-lanzamiento/issues/3#issuecomment-7206821360) (S1-01, 2026-11-26) | 67 grupos (179 filas) en los datos limpios; 61 grupos (141 filas) en la muestra: se quitarían 80 filas (0.3 %). Cada ficha tiene sus propias reseñas y no hay fuga, porque la partición no parte un mismo día (0003). Propuesta de Filiberto: conservar todas. No se trató el 30-nov; pasa a la reunión de arranque |

Resueltas el 2026-11-25: el **umbral mínimo de reseñas** queda en 50 por defecto (D-014), con el valor final según la sensibilidad (S1-12).

Al resolver una pregunta en sesión, regístrala en [acuerdos](../acuerdos.md) como acuerdo o decisión y bórrala de esta tabla.

## Grabaciones

- **Dónde:** nube de Zoom de quien organizó la sesión (o carpeta compartida del equipo: _pendiente de definir_).
- **Cómo compartir:** en Zoom → *Grabaciones* → *Compartir* → copiar el enlace (y el código de acceso, si lo tiene) en la columna *Grabación*.
- **Caducidad:** revisa la política de retención de la cuenta de Zoom; si las grabaciones se borran automáticamente, descárgalas a la carpeta compartida.
- El repositorio es público: no publiques aquí enlaces con códigos de acceso. Las grabaciones de 2026-11-22 y 2026-11-25 aún tienen su código en la tabla; quitarlos es la propuesta A-023 de la [revisión de estado](../revision-estado-2026-12-01.md).

## Nomenclatura

`AAAA-MM-DD-tema-corto` en minúsculas, con guiones, sin acentos ni espacios. Ejemplo: `2026-11-24-seleccion-variable-objetivo`. Si la sesión tiene agenda previa, la agenda lleva el sufijo `-agenda` y las notas usan el nombre base. El resumen y la transcripción del 2026-11-30 conservan el nombre con que se subieron (`Cierre` con mayúscula).
