"""
Metadatos de los Tracks de la plataforma.

Centraliza los títulos legibles de cada Track para que el endpoint de
progreso, los certificados y futuras features no dupliquen el diccionario.
"""

import sys

# Títulos legibles por Track. Track 0 es el tramo de entrada (no obligatorio:
# quien ya programa empieza en Track 1) y 1-6 son el pipeline completo
# ML/DL/AI Engineering (ver `project_norte_ml_ai`). Del 7 en adelante es la
# ruta de Estadistica.
TRACK_TITLES: dict[str, str] = {
    "track-0": "Lógica de programación y algoritmos",
    "track-1": "Track 1 · Python",
    "track-2": "Track 2 · Python para ciencia de datos",
    "track-3": "Track 3 · ML Clásico",
    "track-4": "Track 4 · Deep Learning",
    "track-5": "Track 5 · AI Engineering",
    "track-6": "Track 6 · MLOps",
    "track-7": "Estadística 1 · Estadística descriptiva con Python",
    "track-8": "Estadística 2 · Probabilidad con Python",
    "track-9": "Estadística 3 · Inferencia estadística con Python",
    "track-10": "Estadística 4 · Estadística bayesiana con Python",
}


def track_title(track: str) -> str:
    """Título legible del track, con fallback al propio identificador."""
    return TRACK_TITLES.get(track, track)


def orden_de_track(track: str) -> tuple[int, str]:
    """Clave para ordenar tracks por su numero: como texto, "track-10" iria antes
    que "track-2". Lo que no sea `track-N` va al final."""
    prefijo, _, numero = track.partition("-")
    if prefijo == "track" and numero.isdecimal():
        return (int(numero), track)
    return (sys.maxsize, track)
