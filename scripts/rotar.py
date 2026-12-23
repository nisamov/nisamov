"""Genera README.md desde la plantilla y rota el orden de los enlaces."""

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def leer_json(ruta):
    return json.loads((ROOT / ruta).read_text(encoding="utf-8"))


def imagen(ruta, alt, ancho):
    return (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="media/{ruta}-oscuro.svg">'
        f'<img src="media/{ruta}-claro.svg" alt="{alt}" width="{ancho}"></picture>'
    )


enlaces = list(leer_json("links.json").items())
random.shuffle(enlaces)

tecnologias = leer_json("data/technologies.json")
grupos = []
for clave, grupo in leer_json("data/grupos.json").items():
    nombres = ", ".join(t["name"] for t in tecnologias if t.get("grupo") == grupo)
    grupos.append(imagen(f"tecnologias/{clave}", f"{grupo}: {nombres}", 400))

huecos = {
    "DIAS": (ROOT / "for.txt").read_text(encoding="utf-8").strip(),
    "TECNOLOGIAS": "\n  ".join(grupos),
    "ENLACES": "\n  ".join(
        f'<a href="{e["url"]}">{imagen(f"enlaces/{clave}", e["titulo"], 264)}</a>'
        for clave, e in enlaces
    ),
}

texto = (ROOT / "README.template.md").read_text(encoding="utf-8")
for hueco, valor in huecos.items():
    texto = texto.replace(f"{{{{{hueco}}}}}", valor)

(ROOT / "README.md").write_text(texto, encoding="utf-8", newline="\n")
