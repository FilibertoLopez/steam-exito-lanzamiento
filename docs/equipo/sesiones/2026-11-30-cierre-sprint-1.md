---
fecha: 2026-11-30
tema: Cierre del Sprint 1 y plan del Sprint 2 (agenda)
hora: "21:05"
asistentes: [Filiberto, Diana, Alejandra, Luis]
moderador: 
grabacion: 
codigo_grabacion: 
resumen_zoom: resumenes-zoom/2026-11-30-cierre-sprint-1.md
transcripcion: transcripciones/2026-11-30-cierre-sprint-1.txt
---

# 2026-11-30 Cierre del Sprint 1 y plan del Sprint 2

Sesión por Zoom, 21:05 (hora de Ciudad de México), duración prevista: 75 minutos. **Estado: agenda preparada antes de la sesión** con el estado del repositorio al domingo 29 por la noche. Lo que se trate, decida y acuerde va en la nota de sesión.

Antes de empezar: activar la grabación en la nube con transcripción. Definir quién modera y quién toma notas.

**Meta de la sesión:** que al terminar esté fijado el orden de merge de los PR del Sprint 1, cerradas las preguntas abiertas que bloquean la integración (S1-14) y aprobado el plan del Sprint 2 (A-014).

## Agenda

| Min | Punto | Resultado esperado |
|---|---|---|
| 0–5 | Moderador, notas, grabación | Roles definidos |
| 5–20 | Estado del Sprint 1 por integrante (punto 1) | Cada quien con fecha para lo que le falta |
| 20–35 | Revisiones cruzadas y orden de merge (punto 2) | Orden acordado y responsables de cada merge |
| 35–55 | Preguntas abiertas y decisiones (punto 3) | 0004 cerrada; duplicados y plataformas resueltos |
| 55–68 | Plan del Sprint 2 y reporte (puntos 4 y 5) | Tareas del Sprint 2 con responsable (A-014) |
| 68–75 | Revisión de acuerdos y próxima sesión (punto 6) | Acuerdos leídos en voz alta |

### 1. Estado del Sprint 1

| Tarea | Responsable | PR | Revisor | Estado al 29-nov |
|---|---|---|---|---|
| S1-01 Limpieza básica | Filiberto | [#25](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/25) | Alejandra | Cumplido (en `main`) |
| S1-02 Precio y fecha | Filiberto | [#37](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/37) | Alejandra | Cumplido (en `main`; reemplaza a #27) |
| S1-03 Ficha | Filiberto | [#38](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/38) | Alejandra | Cumplido (en `main` desde el 29-nov) |
| S1-04 Géneros y no-juegos | Luis | [#30](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/30) | Filiberto | Aprobado el 29-nov (corrección para pandas 3 aplicada); falta el merge |
| S1-05 Categorías | Luis | — | Filiberto | Sin PR |
| S1-06 Idiomas (A-007) | Luis | — | Filiberto | Sin PR |
| S1-07 Historial del desarrollador | Diana | [#28](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/28) | Luis | PR abierto, sin revisión |
| S1-08 Historial del publisher | Diana | [#33](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/33) | Luis | PR abierto hacia la rama de #28, sin revisión |
| S1-09 Auditoría Pre\* | Diana | [#35](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/35) | Luis | PR abierto, sin revisión |
| S1-10 Objetivo | Alejandra | [#29](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/29) | Diana | PR abierto, sin revisión |
| S1-11 Muestra | Alejandra | [#31](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/31) | Diana | PR abierto (contiene #29) |
| S1-12 Sensibilidad (A-003) | Alejandra | [#32](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/32) | Diana | PR abierto (contiene #31) |
| S1-13 Partición temporal | Alejandra | [#34](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/34) | Diana | PR abierto (contiene #32) |
| S1-14 Integración y notebooks 03 y 04 | Filiberto | — | Alejandra | Pendiente: depende de los merges |
| S1-R1 Reporte §3–§4 | Filiberto | [#40](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/40) | Alejandra | PR abierto, sin revisión (depende de #39) |
| S1-R2 Reporte §5 | Luis | — | cruzada | Sin PR |
| S1-R3 Reporte §6 | Diana | — | cruzada | Sin PR |
| S1-R4 Reporte §7 | Alejandra | [#36](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/36) | Diana | PR abierto (contiene #34) |
| A-012 Notebooks 02a y 02b | Filiberto | [#39](https://github.com/FilibertoLopez/steam-exito-lanzamiento/pull/39) | Alejandra | PR abierto, sin revisión; faltan 02c, 02d y la §13 de `docs/03` |

- Cada integrante: qué le falta, qué lo bloquea y para cuándo lo tiene.
- Luis: #30 ya está aprobado; acordar quién lo fusiona y fecha para S1-05, S1-06 y S1-R2.
- Filiberto: A-012 avanza en #39 (02a y 02b con la versión congelada; el planteamiento va en #40). Faltan 02c, 02d y la §13 de `docs/03`; no bloquea.

### 2. Revisiones cruzadas y orden de merge (A-017, A-018)

Al 29-nov por la noche, #30 es el único PR abierto con revisión (aprobado); los demás siguen sin revisión. Confirmar los pares (A-018): Alejandra revisa a Filiberto, Diana a Alejandra, Luis a Diana, Filiberto a Luis.

Orden de merge propuesto:

1. **#30 (S1-04)**, ya aprobado: con él quedan 149,384 filas y la muestra de 28,708 juegos. De este PR dependen las cifras definitivas de S1-12 (universo de 95,904) y la aceptación de S1-03.
2. **#39 (A-012) y luego #40 (S1-R1)**, cuando Alejandra los apruebe. #38 (S1-03) ya está en `main`.
3. **Cadena de Alejandra, en orden: #29 → #31 → #32 → #34 → #36.** Cada rama contiene a la anterior; al fusionar en otro orden se mezclan cambios sin revisar. Varias tocan `config.py` y `muestra.py`.
4. **Cadena de Diana: #28 → #33 → #35.** Antes de fusionar #33, **cambiar su base a `main`**: hoy apunta a `diana/s1-07-historial-dev` y, si se fusiona así, el código no llega a `main` (pasó con #27 de S1-02).
5. Después de cada merge: borrar la rama, cerrar el issue y cambiar la etiqueta a `status: cumplido`.
6. **S1-14 (Filiberto)** arranca con todo en `main`: pipeline de punta a punta y notebooks 03 y 04.

Acordar quién fusiona (el revisor o el autor) y que siempre sea con *Create a merge commit*.

### 3. Preguntas abiertas y decisiones

| Pregunta | Insumo para decidir | Propuesta |
|---|---|---|
| **Periodo de la muestra (D-002, [0004](../../decisiones/0004-periodo-de-la-muestra.md), A-010)**: ¿se excluyen 2025–2026? ¿Desde qué año? | S1-12 (preliminar, sin S1-04): con 50 reseñas, 29,043 juegos sin límite inferior contra 15,990 desde 2019; media de `y_pct_pos` 0.782 contra 0.813, desviación 0.156 contra 0.138 | Confirmar D-002 y mantener D-022 (sin límite inferior); dejar 2019 como análisis de sensibilidad. Cerrar 0004 |
| **Umbral de reseñas** | Misma tabla: 30 → 35,816 juegos; 50 → 29,043; 100 → 21,643 | Mantener 50 (D-014) y cerrar A-003 |
| **Universo de S1-12** (pregunta de Alejandra en #32) | Juegos con año ≤ 2024 sin filtrar por reseñas | Aprobar la definición |
| **Duplicados de contenido** ([issue #3](https://github.com/FilibertoLopez/steam-exito-lanzamiento/issues/3#issuecomment-7206821360)) | 61 grupos (141 filas) en la muestra; quitar dejaría fuera 80 filas (0.3 %); sin fuga por 0003 | Conservar todas las fichas |
| **Plataformas** (2026-11-22) | S1-03: Mac 28.5 % y Linux 19.0 % de la muestra; Windows casi constante | Usar Mac, Linux y número de plataformas; dejar Windows fuera del modelo |
| **Detalles de `config.py` de S1-03** | `ficha_logros` y `ficha_sitio_web` no están en `VARIABLES_PRE_ASTERISCO`; `windows` está en `COLUMNAS_DESCARTAR` pero se usa para contar plataformas | Decidir si van como Pre\* (la auditoría S1-09 de Diana muestra deriva por año en logros y sitio web) |
| **Desarrollador y publisher (D-009)** | S1-07 y S1-08 | Se deja para la ablación del Sprint 2 |
| **Versión de pandas** | El error de #30 (S1-04) aparece solo con pandas 3, que lee `genres` como `string`; `requirements.txt` hoy dice solo `pandas`, sin versión. El código y las pruebas del Sprint 1 se validaron con pandas 3.1.1 | Fijar `pandas>=3` en `requirements.txt` y que cada quien confirme su versión con `python -c "import pandas; print(pandas.__version__)"` |

Al resolver cada pregunta: registrarla en [acuerdos](../acuerdos.md) y quitarla de la tabla de preguntas abiertas del [registro de sesiones](README.md).

### 4. Plan del Sprint 2 (1 al 8 de diciembre, A-014)

Propuesta de Alejandra. Bloques del esbozo en [sprint-1-tareas.md](../sprint-1-tareas.md):

- Baseline y modelos; ajuste de hiperparámetros con la partición 70/15/15 (D-020).
- Ablación con y sin Pre\* (D-010) y con y sin historial del desarrollador (D-009); partición agrupada por desarrollador.
- Interpretación de resultados.
- Reporte final y presentación en PowerPoint para inversionistas.
- Repartir tareas, revisores y fechas; crear los issues del milestone Sprint 2.

### 5. Reporte (A-013)

- Formato y lugar de ensamble del reporte, numeración de figuras, estilo de citas y `references/referencias.bib` (pendiente desde el 27-nov).
- Estado de S1-R1 a S1-R4 y fecha para tener los borradores.

### 6. Revisión de acuerdos y próxima sesión

| ID | Responsable | Propuesta |
|---|---|---|
| A-003 | Alejandra | Cumplido con #32 al fusionarse |
| A-004 | Diana | Cumplido con #28 y #33 al fusionarse |
| A-007 | Luis | En curso hasta el PR de S1-06 |
| A-008 | Alejandra | Cada quien confirma que `verificarVersion()` pasa |
| A-009 | Todos | Confirmar; recordar «un dueño por archivo» |
| A-010 | Filiberto | Cumplido si se cierra 0004 en el punto 3 |
| A-012 | Filiberto | Nueva fecha |
| A-013 | Alejandra | Nueva fecha (punto 5) |
| A-014 | Todos | Cumplido si se aprueba el plan (punto 4) |
| A-015 | Alejandra | Asignar *assignees* en GitHub o cerrar como no necesario |
| A-016 | Filiberto | Subir resumen, transcripción y grabación de esta sesión |
| A-017 | Todos | Revisar quién completó su PR |
| A-018 | Todos | Revisiones pendientes con fecha |
| A-019 | Filiberto | Cumplido al enviar la invitación |

- **Próxima sesión:** fecha y hora para revisar el avance del Sprint 2.
