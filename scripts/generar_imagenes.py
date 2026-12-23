"""Genera las imágenes SVG del perfil, en versión clara y oscura.

Solo usa la biblioteca estándar. El texto se dibuja como trazados
(data/glifos.json, sacados de Dosis y Nunito, licencia OFL) para que se vea igual en cualquier dispositivo.
Los iconos se descargan una vez y se guardan en data/iconos.
"""

import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
MEDIA = ROOT / "media"
ICONOS = ROOT / "data" / "iconos"
ET.register_namespace("", "http://www.w3.org/2000/svg")


def leer_json(ruta):
    return json.loads((ROOT / ruta).read_text(encoding="utf-8"))


GLIFOS = leer_json("data/glifos.json")

TEMAS = {
    "claro": {
        "fondo": "#f5f7fb", "tarjeta": "#ffffff", "borde": "#e6e1f5",
        "texto": "#1d1d1f", "suave": "#51515a", "acento": "#6924ff",
        "tinte": "#f3eeff", "halo": 0.16, "sombra": "#6924ff", "sombra_op": 0.12,
    },
    "oscuro": {
        "fondo": "#0b0a1a", "tarjeta": "#14122a", "borde": "#2b2650",
        "texto": "#eceff8", "suave": "#b0bacd", "acento": "#b79dff",
        "tinte": "#211c42", "halo": 0.34, "sombra": "#000000", "sombra_op": 0.35,
    },
}

PROYECTOS = {
    "hikarune": {
        "titulo": "Hikarune",
        "texto": "Red social y comunidades con chat, voz y roles. Desarrollo, servidor y despliegue son cosa mía.",
        "enlace": "hikarune.online",
    },
    "linuxcore": {
        "titulo": "Linux Core",
        "texto": "Más de 400 comandos y documentación técnica de Linux en español, abierta y gratuita.",
        "enlace": "linuxcore.site",
    },
}


def ancho(texto, tam, fuente="texto"):
    datos = GLIFOS[fuente]
    return sum(datos["glifos"][c][0] for c in texto) * tam / datos["em"]


def escribir(texto, x, y, tam, color, fuente="texto", espaciado=0):
    datos = GLIFOS[fuente]
    escala = tam / datos["em"]
    trazos, avance = [], 0
    for c in texto:
        paso, d = datos["glifos"][c]
        if d:
            trazos.append(f'<path transform="translate({avance:.0f})" d="{d}"/>')
        avance += paso + espaciado / escala
    return (f'<g fill="{color}" transform="translate({x:.2f} {y:.2f}) '
            f'scale({escala:.5f} {-escala:.5f})">{"".join(trazos)}</g>')


def partir(texto, tam, maximo):
    lineas, linea = [], ""
    for palabra in texto.split():
        prueba = f"{linea} {palabra}".strip()
        if linea and ancho(prueba, tam) > maximo:
            lineas.append(linea)
            linea = palabra
        else:
            linea = prueba
    return lineas + [linea]


def icono(url, color, x, y, tam):
    nombre = re.sub(r"[^a-z0-9]+", "-", url.split("://", 1)[1].lower()).strip("-")
    archivo = ICONOS / f"{nombre}.svg"
    if not archivo.exists():
        peticion = urllib.request.Request(url, headers={"User-Agent": "profile-image-generator/1.0"})
        with urllib.request.urlopen(peticion, timeout=20) as respuesta:
            contenido = respuesta.read()
        ET.fromstring(contenido)
        ICONOS.mkdir(parents=True, exist_ok=True)
        archivo.write_bytes(contenido)
    raiz = ET.fromstring(archivo.read_text(encoding="utf-8"))
    hijos = "".join(ET.tostring(h, encoding="unicode") for h in raiz if not h.tag.endswith("title"))
    hijos = hijos.replace("currentColor", color)
    fijos = set(re.findall(r'fill="(#[0-9a-fA-F]{3,6})"', hijos))
    if len(fijos) == 1:
        hijos = hijos.replace(f'fill="{fijos.pop()}"', f'fill="{color}"')
    return (f'<svg x="{x}" y="{y}" width="{tam}" height="{tam}" fill="{color}" '
            f'viewBox="{raiz.get("viewBox", "0 0 24 24")}">{hijos}</svg>')


def color_visible(color, tema):
    """Aclara los colores de marca oscuros para que se lean sobre fondo oscuro."""
    if tema != "oscuro":
        return color
    rgb = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    while 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2] < 120:
        rgb = [round(v + (255 - v) * 0.12) for v in rgb]
    return "#" + "".join(f"{v:02x}" for v in rgb)


def tarjeta(t, x, y, w, h, r, sombra=True):
    filtro = ' filter="url(#sombra)"' if sombra else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
            f'fill="{t["tarjeta"]}" stroke="{t["borde"]}"{filtro}/>')


def documento(t, w, h, titulo, cuerpo):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<title>{escape(titulo)}</title>
<defs>
<linearGradient id="marca" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#6924ff"/><stop offset="1" stop-color="#ff30ac"/></linearGradient>
<linearGradient id="logo" x1="0" y1=".35" x2="1" y2=".65"><stop stop-color="#f02fb0"/><stop offset="1" stop-color="#7a24ea"/></linearGradient>
<linearGradient id="azul" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#506fff"/><stop offset="1" stop-color="#6924ff"/></linearGradient>
<filter id="sombra" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="{t["sombra"]}" flood-opacity="{t["sombra_op"]}"/></filter>
<mask id="hueco"><rect width="500" height="500" fill="#fff"/><circle cx="334" cy="184" r="87"/><circle cx="178" cy="315.500" r="87"/></mask>
</defs>
{cuerpo}
</svg>
'''
    ET.fromstring(svg)
    return svg


def logo_hikarune(x, y, tam):
    return (f'<g transform="translate({x} {y}) scale({tam / 500})" fill="none" stroke="url(#logo)">'
            '<circle cx="250" cy="250" r="232.500" stroke-width="35"/>'
            '<circle cx="250" cy="250" r="149" stroke-width="44" mask="url(#hueco)"/>'
            '<circle cx="334" cy="184" r="87" stroke-width="27"/>'
            '<circle cx="178" cy="315.500" r="87" stroke-width="27"/></g>')


def logo_terminal(x, y, tam):
    return (f'<g transform="translate({x} {y}) scale({tam / 48})"><rect width="48" height="48" rx="14" fill="url(#azul)"/>'
            '<path d="M14 16l8 8-8 8M26 33h9" fill="none" stroke="#fff" stroke-width="4" '
            'stroke-linecap="round" stroke-linejoin="round"/></g>')


def cabecera(t, dias):
    w, h = 840, 300
    p = [
        f'<defs><clipPath id="marco"><rect width="{w}" height="{h}" rx="28"/></clipPath>'
        f'<radialGradient id="h1"><stop stop-color="#6924ff" stop-opacity="{t["halo"]}"/><stop offset="1" stop-color="#6924ff" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="h2"><stop stop-color="#ff30ac" stop-opacity="{t["halo"]}"/><stop offset="1" stop-color="#ff30ac" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="nombre" gradientUnits="userSpaceOnUse" x1="44" x2="400" y1="0" y2="0">'
        '<stop stop-color="#8a3cff"/><stop offset=".5" stop-color="#ff30ac"/><stop offset="1" stop-color="#a83cf0"/></linearGradient>'
        f'<mask id="letras">{escribir("Nisamov.", 44, 142, 98, "#fff", "titulo", -1.5)}</mask></defs>',
        f'<g clip-path="url(#marco)"><rect width="{w}" height="{h}" fill="{t["fondo"]}"/>'
        '<ellipse cx="60" cy="20" rx="380" ry="260" fill="url(#h1)"/>'
        '<ellipse cx="780" cy="290" rx="380" ry="260" fill="url(#h2)"/></g>',
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="27.500" fill="none" stroke="{t["borde"]}"/>',
        '<rect x="40" y="40" width="380" height="120" fill="url(#nombre)" mask="url(#letras)"/>',
        escribir("Sistemas Linux, redes y seguridad", 47, 184, 21, t["texto"], "fuerte"),
        escribir("Monto servidores, los mantengo vivos", 47, 216, 17, t["suave"]),
        escribir("y documento lo que aprendo.", 47, 240, 17, t["suave"]),
    ]
    p.append('<g transform="rotate(-3 640 140)">')
    p.append(tarjeta(t, 468, 38, 326, 196, 20))
    for i, c in enumerate(("#6924ff", "#b42ad6", "#ff30ac")):
        p.append(f'<circle cx="{492 + i * 17}" cy="60" r="5" fill="{c}"/>')
    p.append(f'<path d="M468.500 81h325" stroke="{t["borde"]}"/>')
    y = 108
    for orden, salida in (("whoami", "técnico en sistemas"), ("ls proyectos/", "hikarune   linuxcore")):
        p.append(escribir("$", 490, y, 16, "#ff30ac", "fuerte"))
        p.append(escribir(orden, 508, y, 16, t["texto"], "fuerte"))
        p.append(escribir(salida, 508, y + 24, 16, t["suave"]))
        y += 52
    p.append('</g>')
    numero = f"{int(dias):,}".replace(",", ".")
    p.append(tarjeta(t, 640, 206, 158, 78, 20))
    p.append(escribir(numero, 660, 244, 34, t["acento"], "titulo"))
    p.append(escribir("días en GitHub", 660, 267, 14, t["suave"], "fuerte"))
    return documento(t, w, h, f"Nisamov. Sistemas Linux, redes y seguridad. {numero} días en GitHub.", "\n".join(p))


def tarjeta_proyecto(t, clave, datos):
    w, h = 400, 216
    p = [tarjeta(t, 8, 6, 384, 196, 22)]
    p.append(logo_hikarune(30, 28, 48) if clave == "hikarune" else logo_terminal(30, 28, 48))
    p.append(escribir(datos["titulo"], 92, 63, 32, t["texto"], "titulo"))
    for i, linea in enumerate(partir(datos["texto"], 15.5, 340)):
        p.append(escribir(linea, 30, 103 + i * 21, 15.5, t["suave"]))
    largo = ancho(datos["enlace"], 14, "fuerte")
    p.append(f'<rect x="30" y="160" width="{largo + 28:.1f}" height="28" rx="14" fill="url(#marca)"/>')
    p.append(escribir(datos["enlace"], 44, 179, 14, "#ffffff", "fuerte"))
    return documento(t, w, h, f'{datos["titulo"]}: {datos["texto"]}', "\n".join(p))


def tarjeta_grupo(t, tema, grupo, tecnologias):
    filas = (len(tecnologias) + 1) // 2
    w, h = 400, 78 + filas * 36
    p = [tarjeta(t, 8, 6, 384, h - 20, 22), escribir(grupo, 30, 43, 23, t["acento"], "titulo")]
    for i, tec in enumerate(tecnologias):
        x, y = 30 + (i % 2) * 176, 58 + (i // 2) * 36
        p.append(icono(tec["icon"], color_visible(tec["color"], tema), x, y, 22))
        p.append(escribir(tec["name"], x + 33, y + 16.5, 15.5, t["texto"], "fuerte"))
    nombres = ", ".join(tec["name"] for tec in tecnologias)
    return documento(t, w, h, f"{grupo}: {nombres}", "\n".join(p))


def tarjeta_enlace(t, datos):
    w, h = 264, 88
    p = [
        tarjeta(t, 6, 5, 252, 70, 20),
        '<rect x="19" y="18" width="44" height="44" rx="14" fill="url(#marca)"/>',
        icono(datos["icono"], "#ffffff", 29, 28, 24),
        escribir(datos["titulo"], 76, 38, 20, t["texto"], "titulo"),
        escribir(datos["texto"], 76, 58, 13.5, t["suave"]),
    ]
    return documento(t, w, h, f'{datos["titulo"]}: {datos["texto"]}', "\n".join(p))


def main():
    dias = (ROOT / "for.txt").read_text(encoding="utf-8").strip()
    grupos = {}
    for tec in leer_json("data/technologies.json"):
        if "grupo" in tec:
            grupos.setdefault(tec["grupo"], []).append(tec)
    orden = leer_json("data/grupos.json")
    if set(grupos) != set(orden.values()):
        raise ValueError("Los grupos de technologies.json y grupos.json no coinciden")

    salida = {}
    for tema, t in TEMAS.items():
        salida[f"cabecera-{tema}"] = cabecera(t, dias)
        for clave, datos in PROYECTOS.items():
            salida[f"proyectos/{clave}-{tema}"] = tarjeta_proyecto(t, clave, datos)
        for clave, grupo in orden.items():
            salida[f"tecnologias/{clave}-{tema}"] = tarjeta_grupo(t, tema, grupo, grupos[grupo])
        for clave, datos in leer_json("links.json").items():
            salida[f"enlaces/{clave}-{tema}"] = tarjeta_enlace(t, datos)

    for nombre, svg in salida.items():
        archivo = MEDIA / f"{nombre}.svg"
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_text(svg, encoding="utf-8", newline="\n")
    print(f"{len(salida)} imágenes generadas.")


if __name__ == "__main__":
    main()
