"""
Cuadernos: un `.ipynb` por cuaderno en `app/data/cuadernos/`, sin tablas.

Se escriben en Jupyter. Las etiquetas (`tags`) de una celda de codigo dicen que
puede hacer el alumno con ella; sin etiqueta, la celda es fija:

- `completar`: la edita el alumno.
- `solucion`: la respuesta de la celda `completar` anterior. Nunca sale de la API.
- `verificar`: comprueba lo anterior. Tampoco sale: la verificacion es otra etapa.

El titulo y el resumen van en `metadata.pycode`. Se valida al leer: un cuaderno
mal armado falla en las pruebas en vez de llegar al alumno.
"""

import json
import re
from functools import lru_cache
from pathlib import Path

CARPETA = Path(__file__).resolve().parents[1] / "data" / "cuadernos"
CUADERNOS = ("optimizadores",)
ETIQUETAS = {"completar", "solucion", "verificar"}
PRIVADAS = {"solucion", "verificar"}


class CuadernoInvalido(ValueError):
    """Un `.ipynb` de la carpeta esta mal armado."""


def fuente(celda: dict) -> str:
    """El texto de la celda: Jupyter lo guarda como lista de lineas."""
    origen = celda["source"]
    return origen if isinstance(origen, str) else "".join(origen)


def etiqueta(celda: dict) -> str | None:
    propias = ETIQUETAS.intersection(celda["metadata"].get("tags", []))
    return next(iter(propias), None)


def validar_cuaderno(nombre: str, datos: dict) -> None:
    def exigir(condicion: bool, problema: str) -> None:
        if not condicion:
            raise CuadernoInvalido(f"{nombre}: {problema}")

    exigir(
        (datos["nbformat"], datos["nbformat_minor"]) >= (4, 5),
        "hace falta nbformat 4.5 o mas, que da un id a cada celda",
    )
    portada = datos["metadata"].get("pycode", {})
    exigir(
        bool(portada.get("titulo") and portada.get("resumen")),
        "faltan titulo o resumen en metadata.pycode",
    )

    ids = [c.get("id", "") for c in datos["cells"]]
    exigir(len(ids) == len(set(ids)), "hay ids repetidos")

    anterior = None
    for celda in datos["cells"]:
        quien = f"celda '{celda.get('id', '')}'"
        exigir(
            bool(re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", celda.get("id", ""))),
            f"{quien}: id invalido",
        )
        exigir(
            celda["cell_type"] in ("markdown", "code"),
            f"{quien}: tipo '{celda['cell_type']}' no admitido",
        )
        tags = celda["metadata"].get("tags", [])
        exigir(set(tags) <= ETIQUETAS, f"{quien}: etiqueta desconocida en {tags}")
        exigir(len(tags) <= 1, f"{quien}: lleva mas de una etiqueta")
        actual = etiqueta(celda)
        if celda["cell_type"] == "code":
            exigir(
                not celda.get("outputs") and celda.get("execution_count") is None,
                f"{quien}: tiene salidas; limpialas antes de guardar",
            )
        else:
            exigir(actual is None, f"{quien}: el texto no lleva etiquetas")
        exigir(
            (actual == "solucion") == (anterior == "completar"),
            f"{quien}: cada celda 'completar' va seguida de su 'solucion'",
        )
        anterior = actual
    exigir(anterior != "completar", "la ultima celda 'completar' no tiene 'solucion'")


def leer_cuaderno(nombre: str) -> dict:
    datos = json.loads((CARPETA / f"{nombre}.ipynb").read_text(encoding="utf-8"))
    validar_cuaderno(nombre, datos)
    return datos


@lru_cache
def obtener_cuaderno(nombre: str) -> dict | None:
    """El cuaderno que ve el alumno, sin soluciones ni comprobaciones."""
    if nombre not in CUADERNOS:
        return None
    datos = leer_cuaderno(nombre)
    return {
        "slug": nombre,
        "titulo": datos["metadata"]["pycode"]["titulo"],
        "resumen": datos["metadata"]["pycode"]["resumen"],
        "celdas": [
            {
                "id": c["id"],
                "tipo": "texto" if c["cell_type"] == "markdown" else "codigo",
                "modo": etiqueta(c) or "fija",
                "fuente": fuente(c),
            }
            for c in datos["cells"]
            if etiqueta(c) not in PRIVADAS
        ],
    }
