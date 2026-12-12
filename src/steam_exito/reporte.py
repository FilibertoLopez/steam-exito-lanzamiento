"""Ensamble del reporte final a partir de los archivos de `docs/` (S3-08).

Responsable: Alejandra. Issue #63. Acuerdo A-013.

Funciones puras: reciben y devuelven texto (Markdown) o estructuras simples.
No leen ni escriben archivos ni imprimen; eso lo hace
`scripts/armar_reporte.py`.

Qué resuelven:
- La estructura de 15 secciones de los lineamientos (§4.1.1) vive en
  `ESTRUCTURA_REPORTE`: qué archivo (y qué parte de él) va en cada sección.
- Cada archivo de `docs/` conserva su numeración propia (Tabla 8.1, 7b.9…).
  El ensamble las renumera de forma global y consecutiva (Tabla 1, 2, …) y
  corrige las referencias del texto.
- Los encabezados se numeran según la sección del reporte; los números que
  traigan los archivos fuente («## 7.1 …») se descartan.
- Se detectan los pendientes: `[PENDIENTE]`, notas de borrador, archivos o
  secciones que faltan, referencias que no se resuelven y figuras sin imagen.
"""

import posixpath
import re

# ---------------------------------------------------------------------------
# Estructura del reporte (lineamientos §4.1.1 y docs/equipo/sprint-3-tareas.md §1)
# ---------------------------------------------------------------------------
# Cada fuente: archivo (ruta desde la raíz del repo), y opcionalmente
#   seccion   -> número («8») o inicio del texto («Anexo técnico») del encabezado
#                cuyo subárbol se toma; sin `seccion` se toma el archivo entero
#                sin su título principal.
#   subtitulo -> si se da, la fuente entra como subsección con ese título.
# Las secciones con numerada=False no llevan número (portada y resumen).
ESTRUCTURA_REPORTE = [
    {"numero": 1, "titulo": "Portada", "tipo": "portada", "fuentes": [],
     "responsable": "Luis (S3-07)"},
    {"numero": 2, "titulo": "Resumen ejecutivo", "numerada": False,
     "responsable": "Luis (S3-07)",
     "fuentes": [{"archivo": "docs/00-resumen.md"}]},
    {"numero": 3, "titulo": "Introducción", "responsable": "Filiberto (S3-06)",
     "fuentes": [{"archivo": "docs/01-planteamiento.md", "seccion": "3"}]},
    {"numero": 4, "titulo": "Formulación del problema y objetivos",
     "responsable": "Filiberto (S3-06)",
     "fuentes": [{"archivo": "docs/01-planteamiento.md", "seccion": "4"}]},
    {"numero": 5, "titulo": "Fuentes de datos", "responsable": "Luis",
     "fuentes": [{"archivo": "docs/02-diccionario-datos.md", "seccion": "5"}]},
    {"numero": 6, "titulo": "Análisis exploratorio de datos",
     "responsable": "Diana",
     "fuentes": [{"archivo": "docs/06-analisis-exploratorio-reporte.md"}]},
    {"numero": 7, "titulo": "Preparación e ingeniería de variables",
     "responsable": "Alejandra",
     "fuentes": [{"archivo": "docs/05-ingenieria-variables.md"}]},
    {"numero": 8, "titulo": "Metodología y modelos",
     "responsable": "Filiberto (S3-01)",
     "fuentes": [{"archivo": "docs/07b-modelos-lineales-y-ajuste.md",
                  "seccion": "8"}]},
    {"numero": 9, "titulo": "Estrategia de evaluación y validación",
     "responsable": "Luis (S3-02)",
     "fuentes": [{"archivo": "docs/07-exploracion-modelos.md"}]},
    {"numero": 10, "titulo": "Resultados",
     "responsable": "Filiberto (S3-01), Diana (S3-04), Alejandra (S3-05)",
     "fuentes": [
         {"archivo": "docs/07b-modelos-lineales-y-ajuste.md", "seccion": "10"},
         {"archivo": "docs/06-seleccion-variables.md",
          "subtitulo": "Ablación de grupos de variables"},
         {"archivo": "docs/08-evaluacion-interpretacion.md",
          "subtitulo": "Resultado final en prueba, análisis de errores y clasificación"},
     ]},
    {"numero": 11, "titulo": "Interpretación y discusión",
     "responsable": "Luis (S3-03)",
     "fuentes": [{"archivo": "docs/08b-interpretacion.md"}]},
    {"numero": 12, "titulo": "Conclusiones y recomendaciones",
     "responsable": "Filiberto (S3-06)",
     "fuentes": [{"archivo": "docs/09-conclusiones.md"}]},
    {"numero": 13, "titulo": "Limitaciones y posibles extensiones",
     "responsable": "Diana (S3-04)",
     "fuentes": [{"archivo": "docs/09b-limitaciones.md"}]},
    {"numero": 14, "titulo": "Referencias", "tipo": "referencias",
     "responsable": "Luis (S3-07)", "fuentes": []},
    {"numero": 15, "titulo": "Anexos", "responsable": "Luis (S3-07)",
     "fuentes": [
         {"archivo": "docs/07b-modelos-lineales-y-ajuste.md",
          "seccion": "Anexo técnico",
          "subtitulo": "Modelos lineales y ajuste de hiperparámetros"},
         {"archivo": "docs/07d-clasificacion.md",
          "subtitulo": "Clasificación secundaria (y_bueno) en validación"},
         {"archivo": "docs/10-anexos.md"},
     ]},
]

MARCA_PENDIENTE = "[PENDIENTE"
ANCHO_FIGURA_INSERTADA = "80%"
PROFUNDIDAD_INDICE = 2
PROFUNDIDAD_NUMERACION = 3  # 10, 10.1 y 10.1.1 llevan número; 10.1.1.1 no

_ETIQUETA = r"\d+[a-z]?(?:\.\d+[a-z]?)?"
_RE_FENCE = re.compile(r"^\s*(```|~~~)")
_RE_ENCABEZADO = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_RE_NUMERO_ENCABEZADO = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+")
_RE_DEF_NEGRITA = re.compile(r"\*\*(Tabla|Figura)\s+(" + _ETIQUETA + r")(?![\w.]*\d)")
_RE_DEF_IMAGEN = re.compile(r"!\[(Figura)\s+(" + _ETIQUETA + r")(?![\w.]*\d)")
_RE_REFERENCIA = re.compile(
    r"(?<![\w*\[])(Tablas?|Figuras?|tablas?|figuras?)(\s+)("
    + _ETIQUETA + r"(?:\s*(?:,|y|e|a|–|-)\s*" + _ETIQUETA + r")*)(?![\w]|\.\d)"
)
_RE_ETIQUETA_SUELTA = re.compile(_ETIQUETA)
_RE_IMAGEN = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)((?:\s+\"[^\"]*\")?)\)")
_RE_ENLACE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_RE_WIKILINK = re.compile(r"!?\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]")
_RE_CALLOUT = re.compile(r"^(\s*>\s*)\[!(\w+)\][+-]?\s*(.*)$")
_RE_PENDIENTE_TEXTO = re.compile(r"^_?Pendiente\.?_?\s*$", flags=re.MULTILINE)
_RE_PNG = re.compile(r"`?((?:reports/figures/)?[\w\-.]+\.png)`?")


# ---------------------------------------------------------------------------
# Lectura de la estructura del Markdown
# ---------------------------------------------------------------------------

def separarFrontMatter(texto):
    """Quita el bloque YAML inicial (`---` … `---`) de un archivo de docs/.

    Entrada: texto completo del archivo.
    Salida: tupla (front_matter, cuerpo); front_matter es "" si no hay.
    """
    texto = texto.lstrip("﻿")
    if not texto.startswith("---"):
        return "", texto
    lineas = texto.split("\n")
    for i in range(1, len(lineas)):
        if lineas[i].strip() in ("---", "..."):
            return "\n".join(lineas[1:i]), "\n".join(lineas[i + 1:])
    return "", texto


def listarEncabezados(texto):
    """Lista los encabezados ATX fuera de bloques de código.

    Salida: lista de tuplas (indice_linea, nivel, texto_del_encabezado).
    """
    encabezados = []
    enCodigo = False
    for i, linea in enumerate(texto.split("\n")):
        if _RE_FENCE.match(linea):
            enCodigo = not enCodigo
            continue
        if enCodigo:
            continue
        m = _RE_ENCABEZADO.match(linea)
        if m:
            encabezados.append((i, len(m.group(1)), m.group(2)))
    return encabezados


def quitarNumeroEncabezado(titulo):
    """Quita el número inicial de un encabezado («7.1 Limpieza» -> «Limpieza»)."""
    return _RE_NUMERO_ENCABEZADO.sub("", titulo, count=1)


def _coincideSelector(titulo, selector):
    """Regla de selección: número exacto o inicio del texto (sin mayúsculas)."""
    m = _RE_NUMERO_ENCABEZADO.match(titulo)
    if selector.replace(".", "").isdigit():
        return bool(m) and m.group(1) == selector.rstrip(".")
    return titulo.lower().startswith(selector.lower())


def extraerSeccion(texto, selector):
    """Devuelve el subárbol del primer encabezado que coincide con `selector`.

    `selector` es un número («8», «4.6») que debe coincidir exactamente con el
    número del encabezado, o el inicio de su texto («Anexo técnico»).
    El subárbol va desde ese encabezado hasta el siguiente de nivel igual o
    menor. Salida: el texto, con el encabezado incluido, o None si no existe.
    """
    lineas = texto.split("\n")
    encabezados = listarEncabezados(texto)
    for k, (i, nivel, titulo) in enumerate(encabezados):
        if _coincideSelector(titulo, selector):
            fin = len(lineas)
            for j, nivelSig, _ in encabezados[k + 1:]:
                if nivelSig <= nivel:
                    fin = j
                    break
            return "\n".join(lineas[i:fin])
    return None


def reubicarEncabezados(texto, nivelHijos):
    """Quita el título principal del bloque y reacomoda los niveles.

    Si el bloque empieza (antes de cualquier otro encabezado) con un único
    encabezado del nivel mínimo, ese encabezado es el título del bloque y se
    elimina; sus hijos pasan a `nivelHijos`. Si no, todo el contenido se
    desplaza para que el nivel mínimo quede en `nivelHijos`. Además se quitan
    los números que traigan los encabezados.

    Salida: tupla (texto, titulo_original o None).
    """
    lineas = texto.split("\n")
    encabezados = listarEncabezados(texto)
    if not encabezados:
        return texto, None
    nivelMin = min(n for _, n, _ in encabezados)
    tituloOriginal = None
    quitar = None
    primero = encabezados[0]
    if primero[1] == nivelMin and sum(1 for _, n, _ in encabezados if n == nivelMin) == 1:
        tituloOriginal = quitarNumeroEncabezado(primero[2])
        quitar = primero[0]
        restantes = encabezados[1:]
        nivelBase = min((n for _, n, _ in restantes), default=nivelMin + 1)
    else:
        restantes = encabezados
        nivelBase = nivelMin
    desplazamiento = nivelHijos - nivelBase
    for i, nivel, titulo in restantes:
        nuevo = max(1, min(6, nivel + desplazamiento))
        lineas[i] = "#" * nuevo + " " + quitarNumeroEncabezado(titulo)
    if quitar is not None:
        lineas.pop(quitar)
    return "\n".join(lineas).strip("\n"), tituloOriginal


def numerarEncabezados(texto, numeroSeccion, inicioSubseccion=0):
    """Numera los encabezados de nivel 2 y 3 dentro de una sección.

    Entrada: texto de la sección sin su encabezado de nivel 1, número de la
    sección y número de la última subsección ya usada (para secciones que
    se arman con varias fuentes).
    Salida: tupla (texto, ultima_subseccion).
    """
    lineas = texto.split("\n")
    sub = inicioSubseccion
    subsub = 0
    for i, nivel, titulo in listarEncabezados(texto):
        if nivel == 2:
            sub += 1
            subsub = 0
            lineas[i] = f"## {numeroSeccion}.{sub} {titulo}"
        elif nivel == 3 and PROFUNDIDAD_NUMERACION >= 3:
            if sub == 0:
                continue
            subsub += 1
            lineas[i] = f"### {numeroSeccion}.{sub}.{subsub} {titulo}"
    return "\n".join(lineas), sub


# ---------------------------------------------------------------------------
# Limpieza de sintaxis de Obsidian y de rutas
# ---------------------------------------------------------------------------

def _esRutaLocal(ruta):
    return not re.match(r"^(?:[a-z]+:|#|/)", ruta, flags=re.IGNORECASE)


def ajustarRutasImagenes(texto, dirFuente, dirSalida):
    """Reescribe las rutas relativas de las imágenes para el archivo ensamblado.

    Entrada: texto, carpeta del archivo fuente y carpeta donde se escribe el
    Markdown ensamblado (ambas relativas a la raíz del repo, con `/`).
    Salida: tupla (texto, lista de rutas de imagen relativas a la raíz).
    """
    usadas = []

    def reemplazar(m):
        alt, ruta, titulo = m.group(1), m.group(2), m.group(3)
        if not _esRutaLocal(ruta):
            return m.group(0)
        desdeRaiz = posixpath.normpath(posixpath.join(dirFuente, ruta))
        usadas.append(desdeRaiz)
        nueva = posixpath.relpath(desdeRaiz, dirSalida)
        return f"![{alt}]({nueva}{titulo})"

    return _RE_IMAGEN.sub(reemplazar, texto), usadas


def limpiarSintaxis(texto):
    """Convierte la sintaxis de Obsidian y los enlaces internos a Markdown simple.

    - `[[archivo|texto]]` -> texto (o el nombre del archivo).
    - `[texto](otro.md)` y enlaces a archivos del repo -> texto (en el PDF no
      llevan a ningún lado), igual que las anclas internas (`#…`), que pueden
      apuntar a partes que no entran al reporte; se conservan los enlaces web.
    - `> [!note] Título` -> `> **Título.**`

    Salida: tupla (texto, numero_de_notas_de_borrador).
    """
    texto = _RE_WIKILINK.sub(lambda m: (m.group(2) or posixpath.basename(m.group(1))), texto)

    def enlace(m):
        etiqueta, ruta = m.group(1), m.group(2)
        if re.match(r"^(?:https?|mailto):", ruta, flags=re.IGNORECASE):
            return m.group(0)
        return etiqueta

    texto = _RE_ENLACE.sub(enlace, texto)
    borradores = 0
    lineas = texto.split("\n")
    for i, linea in enumerate(lineas):
        m = _RE_CALLOUT.match(linea)
        if m:
            titulo = m.group(3).strip() or m.group(2).capitalize()
            if re.search(r"borrador|borrar antes", titulo, flags=re.IGNORECASE):
                borradores += 1
            lineas[i] = f"{m.group(1)}**{titulo.rstrip('.')}.**"
    return "\n".join(lineas), borradores


# ---------------------------------------------------------------------------
# Tablas y figuras
# ---------------------------------------------------------------------------

def _tipoBase(palabra):
    return "Tabla" if palabra.lower().startswith("tabla") else "Figura"


def _lineasFueraDeCodigo(texto):
    enCodigo = False
    for i, linea in enumerate(texto.split("\n")):
        if _RE_FENCE.match(linea):
            enCodigo = not enCodigo
            continue
        if not enCodigo:
            yield i, linea


def encontrarDefiniciones(texto):
    """Encuentra los títulos de tablas y figuras, en orden de aparición.

    Un título es `**Tabla X…` / `**Figura X…` en cualquier parte de la línea,
    o una imagen cuyo texto alternativo empieza con «Figura X».
    Salida: lista de dicts {tipo, etiqueta, linea, descripcion}.
    """
    definiciones = []
    for i, linea in _lineasFueraDeCodigo(texto):
        hallados = []
        for m in _RE_DEF_NEGRITA.finditer(linea):
            hallados.append((m.start(), m.group(1), m.group(2), m.end()))
        for m in _RE_DEF_IMAGEN.finditer(linea):
            hallados.append((m.start(), m.group(1), m.group(2), m.end()))
        for inicio, tipo, etiqueta, fin in sorted(hallados):
            resto = linea[fin:]
            resto = re.sub(r"^[.:]?\**\s*", "", resto)
            resto = re.split(r"\]\(|\*\*\s|\(fuente|Fuente:", resto, maxsplit=1)[0]
            resto = re.sub(r"\([^)]*\.(?:png|csv|json)`?\)", "", resto)
            resto = resto.replace("**", "").replace("`", "").replace("\\*", "*")
            resto = re.split(r"\.\s+(?=[A-ZÁÉÍÓÚÑ¿])|\s(?=(?:Tabla|Figura)\s\d)", resto,
                             maxsplit=1)[0]
            resto = re.sub(r"\s{2,}", " ", resto)
            resto = re.sub(r",?\s*[\w/\-.]+\.(?:png|csv)\s*$", "", resto)
            resto = re.sub(r"^[\s.:]+", "", resto).strip().rstrip(".:, ")
            resto = resto[:1].upper() + resto[1:]
            if len(resto) > 110:
                resto = resto[:110].rsplit(" ", 1)[0] + "…"
            definiciones.append({"tipo": tipo, "etiqueta": etiqueta,
                                 "linea": i, "descripcion": resto})
    return definiciones


def insertarImagenesFaltantes(texto, dirSalida):
    """Inserta la imagen de las figuras que solo mencionan su archivo .png.

    Si una línea define una figura (`**Figura X.** … reports/figures/a.png`)
    y no hay una imagen en esa línea ni en las dos anteriores o siguientes,
    se inserta `![](…/a.png)` antes de la línea.
    Salida: tupla (texto, rutas_insertadas, figuras_sin_imagen).
    """
    lineas = texto.split("\n")
    salida = []
    insertadas = []
    sinImagen = []
    for i, linea in enumerate(lineas):
        figuras = [m for m in _RE_DEF_NEGRITA.finditer(linea) if m.group(1) == "Figura"]
        if figuras:
            vecindad = "\n".join(lineas[max(0, i - 2):i + 3])
            if "![" not in vecindad:
                pngs = [p if p.startswith("reports/") else "reports/figures/" + p
                        for p in _RE_PNG.findall(linea)]
                if pngs:
                    for png in dict.fromkeys(pngs):
                        insertadas.append(png)
                        salida.append(f"![]({posixpath.relpath(png, dirSalida)})"
                                      f"{{width={ANCHO_FIGURA_INSERTADA}}}")
                        salida.append("")
                else:
                    sinImagen.extend(m.group(2) for m in figuras)
        salida.append(linea)
    return "\n".join(salida), insertadas, sinImagen


def renumerarDefiniciones(texto, mapa):
    """Cambia las etiquetas de los títulos de tablas y figuras.

    `mapa` va de (tipo, etiqueta_vieja) a número global nuevo.
    """
    def negrita(m):
        nuevo = mapa.get((m.group(1), m.group(2)))
        return m.group(0) if nuevo is None else f"**{m.group(1)} {nuevo}"

    def imagen(m):
        nuevo = mapa.get((m.group(1), m.group(2)))
        return m.group(0) if nuevo is None else f"![{m.group(1)} {nuevo}"

    lineas = texto.split("\n")
    for i, linea in _lineasFueraDeCodigo(texto):
        linea = _RE_DEF_NEGRITA.sub(negrita, linea)
        lineas[i] = _RE_DEF_IMAGEN.sub(imagen, linea)
    return "\n".join(lineas)


def renumerarReferencias(texto, mapaLocal, mapaGlobal):
    """Corrige las referencias del texto («la Tabla 8.4», «Tablas 8b.1 y 8b.2»).

    Busca primero en las tablas y figuras del mismo archivo (`mapaLocal`) y
    luego en las de los demás archivos cuando la etiqueta es única
    (`mapaGlobal`). Salida: tupla (texto, referencias_sin_resolver).
    """
    sinResolver = []

    def reemplazar(m):
        palabra, espacio, etiquetas = m.group(1), m.group(2), m.group(3)
        tipo = _tipoBase(palabra)

        def una(e):
            etiqueta = e.group(0)
            clave = (tipo, etiqueta)
            if clave in mapaLocal:
                return str(mapaLocal[clave])
            if clave in mapaGlobal:
                return str(mapaGlobal[clave])
            sinResolver.append(f"{tipo} {etiqueta}")
            return etiqueta

        return palabra + espacio + _RE_ETIQUETA_SUELTA.sub(una, etiquetas)

    lineas = texto.split("\n")
    for i, linea in _lineasFueraDeCodigo(texto):
        lineas[i] = _RE_REFERENCIA.sub(reemplazar, linea)
    return "\n".join(lineas), sinResolver


# ---------------------------------------------------------------------------
# Ensamble
# ---------------------------------------------------------------------------

def _bloquePendiente(descripcion):
    return f"{MARCA_PENDIENTE}: {descripcion}]"


def prepararFuentes(estructura, textos):
    """Extrae y limpia el bloque de cada fuente de la estructura.

    Entrada: la estructura (`ESTRUCTURA_REPORTE`) y un dict
    {ruta_archivo: texto} con los archivos que existen.
    Salida: lista de dicts por fuente {seccion, archivo, texto, avisos} donde
    `texto` ya no tiene front matter y conserva sus encabezados originales;
    si falta el archivo o la parte pedida, `texto` es un aviso [PENDIENTE].
    """
    bloques = []
    for seccion in estructura:
        for fuente in seccion.get("fuentes", []):
            archivo = fuente["archivo"]
            avisos = []
            if archivo not in textos:
                texto = _bloquePendiente(
                    f"falta `{archivo}` ({seccion.get('responsable', 'sin responsable')})")
                avisos.append(f"falta el archivo {archivo}")
            else:
                _, cuerpo = separarFrontMatter(textos[archivo])
                if "seccion" in fuente:
                    parte = extraerSeccion(cuerpo, fuente["seccion"])
                    if parte is None:
                        texto = _bloquePendiente(
                            f"no se encontró el encabezado «{fuente['seccion']}» "
                            f"en `{archivo}` ({seccion.get('responsable', '')})")
                        avisos.append(f"no se encontró «{fuente['seccion']}» en {archivo}")
                    else:
                        texto = parte
                else:
                    texto = cuerpo
            bloques.append({"seccion": seccion["numero"], "archivo": archivo,
                            "fuente": fuente, "texto": texto, "avisos": avisos})
    return bloques


def construirMapas(bloques):
    """Asigna números globales a tablas y figuras en el orden del reporte.

    Salida: tupla (mapas_por_archivo, mapa_global_unico, lista_de_titulos)
    donde lista_de_titulos tiene {tipo, numero, descripcion, seccion}.
    """
    contador = {"Tabla": 0, "Figura": 0}
    porArchivo = {}
    vistas = {}
    titulos = []
    for bloque in bloques:
        mapa = porArchivo.setdefault(bloque["archivo"], {})
        for d in encontrarDefiniciones(bloque["texto"]):
            clave = (d["tipo"], d["etiqueta"])
            if clave in mapa:
                continue
            contador[d["tipo"]] += 1
            mapa[clave] = contador[d["tipo"]]
            vistas.setdefault(clave, []).append(contador[d["tipo"]])
            titulos.append({"tipo": d["tipo"], "numero": contador[d["tipo"]],
                            "descripcion": d["descripcion"],
                            "seccion": bloque["seccion"]})
    unicos = {clave: nums[0] for clave, nums in vistas.items() if len(nums) == 1}
    return porArchivo, unicos, titulos


def _saltoDePagina():
    return ("\n```{=openxml}\n<w:p><w:r><w:br w:type=\"page\"/></w:r></w:p>\n```\n\n"
            "```{=typst}\n#pagebreak(weak: true)\n```\n")


def ensamblarReporte(estructura, textos, dirSalida):
    """Arma el Markdown completo del reporte.

    Entrada: estructura, dict {ruta: texto} de los archivos de docs/ que
    existen y carpeta de salida (relativa a la raíz) para ajustar las rutas
    de las imágenes.
    Salida: dict con `markdown`, `titulos` (tablas y figuras), `imagenes`
    (rutas relativas a la raíz que deben existir) y `avisos` (lista de str).
    """
    bloques = prepararFuentes(estructura, textos)
    avisos = [a for b in bloques for a in b["avisos"]]
    imagenes = []

    # 1) limpieza y figuras sin imagen, antes de numerar
    for b in bloques:
        dirFuente = posixpath.dirname(b["archivo"])
        texto, borradores = limpiarSintaxis(b["texto"])
        if borradores:
            avisos.append(f"{b['archivo']}: {borradores} nota(s) de borrador")
        texto, usadas = ajustarRutasImagenes(texto, dirFuente, dirSalida)
        texto, insertadas, sinImagen = insertarImagenesFaltantes(texto, dirSalida)
        imagenes.extend(usadas + insertadas)
        for etiqueta in sinImagen:
            avisos.append(f"{b['archivo']}: Figura {etiqueta} sin imagen (.png) asociada")
        b["texto"] = texto

    # 2) numeración global de tablas y figuras
    porArchivo, unicos, titulos = construirMapas(bloques)
    for b in bloques:
        mapa = porArchivo.get(b["archivo"], {})
        texto = renumerarDefiniciones(b["texto"], mapa)
        texto, sinResolver = renumerarReferencias(texto, mapa, unicos)
        for ref in dict.fromkeys(sinResolver):
            avisos.append(f"{b['archivo']}: referencia sin resolver «{ref}»")
        b["texto"] = texto

    # 3) secciones y encabezados
    partes = []
    porSeccion = {}
    for b in bloques:
        porSeccion.setdefault(b["seccion"], []).append(b)
    for seccion in estructura:
        tipo = seccion.get("tipo")
        if tipo == "portada":
            continue
        numerada = seccion.get("numerada", True)
        n = seccion["numero"]
        encabezado = f"{n}. {seccion['titulo']}" if numerada else seccion["titulo"]
        atributos = "" if numerada else " {.unnumbered}"
        partes.append(_saltoDePagina())
        partes.append(f"# {encabezado}{atributos}\n")
        if tipo == "referencias":
            partes.append("::: {#refs}\n:::\n")
            continue
        ultima = 0
        for b in porSeccion.get(n, []):
            fuente = b["fuente"]
            if "subtitulo" in fuente:
                cuerpo, _ = reubicarEncabezados(b["texto"], 3)
                cuerpo = f"## {fuente['subtitulo']}\n\n{cuerpo}"
            else:
                cuerpo, _ = reubicarEncabezados(b["texto"], 2)
            if numerada:
                cuerpo, ultima = numerarEncabezados(cuerpo, n, ultima)
            partes.append(cuerpo.strip("\n") + "\n")

    # 4) índices de tablas y figuras
    indices = []
    for tipo, nombre in (("Tabla", "Índice de tablas"), ("Figura", "Índice de figuras")):
        filas = [t for t in titulos if t["tipo"] == tipo]
        indices.append(f"# {nombre} {{.unnumbered .unlisted}}\n")
        if not filas:
            indices.append("_Sin elementos._\n")
        for t in filas:
            indices.append(f"- {tipo} {t['numero']}. {t['descripcion']} (§{t['seccion']})")
        indices.append("")
    cuerpo = "\n".join(partes)
    # Resumen primero, luego índices de tablas y figuras, luego §3 en adelante
    marca = "# Resumen ejecutivo {.unnumbered}\n"
    if marca in cuerpo:
        cabeza, cola = cuerpo.split(marca, 1)
        siguiente = cola.find(_saltoDePagina())
        resumen, resto = (cola, "") if siguiente < 0 else (cola[:siguiente], cola[siguiente:])
        cuerpo = (cabeza + marca + resumen + _saltoDePagina()
                  + "\n".join(indices) + resto)
    else:
        cuerpo = _saltoDePagina() + "\n".join(indices) + cuerpo
    # En el PDF (Typst) el índice va en su propia página, después de la portada;
    # en Word lo pone pandoc con --toc.
    indiceTypst = ("```{=typst}\n#pagebreak()\n"
                   f"#outline(title: [Índice], depth: {PROFUNDIDAD_INDICE})\n```\n")
    cuerpo = indiceTypst + cuerpo

    pendientes = cuerpo.count(MARCA_PENDIENTE) + len(_RE_PENDIENTE_TEXTO.findall(cuerpo))
    if pendientes:
        avisos.append(f"{pendientes} marca(s) de pendiente ({MARCA_PENDIENTE}] o _Pendiente._) en el reporte")
    return {"markdown": cuerpo.strip() + "\n", "titulos": titulos,
            "imagenes": list(dict.fromkeys(imagenes)), "avisos": avisos}


def contarPendientesPorArchivo(textos):
    """Cuenta las marcas [PENDIENTE y las notas de borrador por archivo.

    Salida: dict {ruta: numero} solo con los archivos que tienen alguna.
    """
    conteo = {}
    for ruta, texto in textos.items():
        n = texto.count(MARCA_PENDIENTE) + len(_RE_PENDIENTE_TEXTO.findall(texto))
        n += sum(1 for linea in texto.split("\n")
                 if _RE_CALLOUT.match(linea)
                 and re.search(r"borrador|borrar antes", linea, flags=re.IGNORECASE))
        if n:
            conteo[ruta] = n
    return conteo
