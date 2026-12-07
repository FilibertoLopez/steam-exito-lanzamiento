# Registro de sesiones

Una fila por sesión de Zoom (F = Filiberto, D = Diana, A = Alejandra, L = Luis). Las **grabaciones no se suben al repositorio** (son pesadas): se comparten como enlace a la nube de Zoom o a la carpeta compartida del equipo. Los resúmenes y transcripciones sí se guardan aquí porque son texto.

| Fecha | Tema | Asistentes | Notas de sesión | Resumen Zoom | Transcripción | Grabación | Acuerdos |
|---|---|---|---|---|---|---|---|
| 2026-11-22 | Exploración de datos | F, D, A, L | [notas](2026-11-22-exploracion-de-datos.md) | [resumen](resumenes-zoom/2026-11-22-exploracion-de-datos.md) | [txt](transcripciones/2026-11-22-exploracion-de-datos.txt) | [Zoom](https://us06web.zoom.us/rec/share/KMSer_E2vuT2Soo-Bg_wwVoEhs55-5wlIRt8xKIAZ09ZIuJXAZWPwCUpCdLMOwPh.hEf57Mp54VvxGSv1) (código: `6PXv&AUu`) | A-001 a A-007, D-001 a D-009 |
| 2026-11-25 | EDA unificado y plan del Sprint 1 ([agenda](2026-11-25-variables-y-limpieza.md)) | F, D, A, L | [notas](2026-11-25-EDA-y-sprint-1.md) | [resumen](resumenes-zoom/2026-11-25-EDA-y-sprint-1.md) | [txt](transcripciones/2026-11-25-EDA-y-sprint-1.txt) | [Zoom](https://us06web.zoom.us/rec/share/mjXNAyWh82GbfD91i3YbjEi222hi4KIu9pWpb5KuxM1pOwPN-wsJ2bEh0dkBC-jZ.TijxRE8Xf9C7GRUl?startTime=1795650233000) (código: `y@Fo%+V2`) | A-017 a A-020, D-014 a D-019; confirma A-008 a A-016 y D-010 a D-013 |
| 2026-11-30 | Cierre del Sprint 1 y arranque del Sprint 2 ([agenda](2026-11-30-cierre-sprint-1-agenda.md)) | F, D, A, L | [notas](2026-11-30-cierre-sprint-1.md) | [resumen](resumenes-zoom/2026-11-30-Cierre-sprint-1.md) | [txt](transcripciones/2026-11-30-Cierre-sprint-1.txt) | No se publica (repositorio público) | A-027 a A-032, D-029 a D-031; cierra A-003, A-004 y A-007 |

## Próxima sesión

- **La reunión de arranque del 2026-12-02 no se hizo.** Las decisiones de periodo, umbral, duplicados, plataformas, Pre\* y versiones se tomaron por consulta al equipo el 2026-12-03 (ver abajo y [acuerdos](../acuerdos.md#decisiones-vigentes)).
- **Aprobadas el 2026-12-06 por consulta al equipo:** D-023 a D-026 y D-028, el protocolo de modelado ([nota 0005](../../decisiones/0005-protocolo-de-modelado.md)), con las precisiones de Alejandra: umbral fijo en D-025, y diferencia pareada con bootstrap por desarrollador en D-026.
- **Aprobados el 2026-12-07 por consulta al equipo (WhatsApp):** los planes de los Sprints [2](../sprint-2-tareas.md) y [3](../sprint-3-tareas.md) (A-021, que cierra A-014) y las propuestas A-022 a A-026; ver [acuerdos.md](../acuerdos.md).
- **Próxima sesión:** revisión del Sprint 2, miércoles 2026-12-09 a las 21:05 (A-026).
- **Acuerdos a revisar:** A-008, A-009, A-013 a A-018 y A-027 a A-032 ([acuerdos](../acuerdos.md#acuerdos-abiertos)).

### Preguntas abiertas pendientes

| Pregunta | Origen | Contexto |
|---|---|---|
| ¿Las variables derivadas de desarrollador y publisher (D-009) entran en el modelo final? | [2026-11-25](2026-11-25-EDA-y-sprint-1.md#preguntas-abiertas) | Depende de la ablación del Sprint 2; S1-07 y S1-08 ya están en `main` (2026-12-01) |

Resueltas el 2026-11-25: el **umbral mínimo de reseñas** queda en 50 por defecto (D-014), con el valor final según la sensibilidad (S1-12).

Resueltas el 2026-12-03 por consulta al equipo (sin sesión): el **periodo** queda hasta 2024, sin año de inicio y con sensibilidad desde 2019 (D-033, [0004](../../decisiones/0004-periodo-de-la-muestra.md)); el **umbral** de 50 reseñas se confirma (D-034, [0002](../../decisiones/0002-minimo-de-resenas.md)); se **conservan todos los duplicados de contenido** (D-035); las **plataformas** del modelo son Mac, Linux y el número de plataformas, sin Windows (D-036); y las **Pre\*** del modelo incluyen logros, sitio web y correo de soporte (D-027).

Al resolver una pregunta en sesión, regístrala en [acuerdos](../acuerdos.md) como acuerdo o decisión y bórrala de esta tabla.

## Grabaciones

- **Dónde:** nube de Zoom de quien organizó la sesión (o carpeta compartida del equipo: _pendiente de definir_).
- **Cómo compartir:** en Zoom → *Grabaciones* → *Compartir* → copiar el enlace (y el código de acceso, si lo tiene) en la columna *Grabación*.
- **Caducidad:** revisa la política de retención de la cuenta de Zoom; si las grabaciones se borran automáticamente, descárgalas a la carpeta compartida.
- El repositorio es público: no publiques aquí enlaces con códigos de acceso. Las grabaciones de 2026-11-22 y 2026-11-25 aún tienen su código en la tabla; no se quitan: el repositorio pasa a privado el 2026-12-13 a las 10:00 (A-023, ver [acuerdos.md](../acuerdos.md)).

## Nomenclatura

`AAAA-MM-DD-tema-corto` en minúsculas, con guiones, sin acentos ni espacios. Ejemplo: `2026-11-24-seleccion-variable-objetivo`. Si la sesión tiene agenda previa, la agenda lleva el sufijo `-agenda` y las notas usan el nombre base. El resumen y la transcripción del 2026-11-30 conservan el nombre con que se subieron (`Cierre` con mayúscula).
