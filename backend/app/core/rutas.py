"""
Rutas de estudio.

Una **ruta** es lo que el estudiante elige; un **módulo** es un track de
`core/tracks.py`. Una ruta es una lista ordenada de módulos: no mueve ni
renombra ninguna lección, y el progreso sigue guardándose por lección.

Se definen en código, igual que los tracks y las lecciones. La ruta activa de
cada usuario se guarda en `user_profiles.active_route` (migración 0023).
"""

from collections.abc import Iterable
from dataclasses import dataclass

from app.core.tracks import TRACK_TITLES


@dataclass(frozen=True)
class Ruta:
    slug: str
    titulo: str
    descripcion: str
    #: Módulos de la ruta, en el orden en que se estudian.
    tracks: tuple[str, ...]
    #: Subconjunto de `tracks` que se puede saltar.
    tracks_opcionales: tuple[str, ...] = ()
    #: Slug de la ruta previa (nivelación; no bloquea).
    requiere: str | None = None
    #: Títulos de lecciones de otros módulos que también forman parte de la ruta.
    lecciones_compartidas: tuple[str, ...] = ()


#: En el orden en que se recomiendan. «SQL con Python» irá después de
#: `analisis-datos`, y «Matemáticas con Python», antes de `estadistica`.
RUTAS: tuple[Ruta, ...] = (
    Ruta(
        slug="logica-algoritmos",
        titulo="Lógica de programación y algoritmos",
        descripcion=(
            "Pseudocódigo, diagramas de flujo, estructuras de datos y algoritmos "
            "clásicos, sin lenguaje de programación."
        ),
        tracks=("track-0",),
    ),
    Ruta(
        slug="python",
        titulo="Python",
        descripcion=("Para quien empieza a programar: el lenguaje Python desde cero."),
        tracks=("track-1",),
    ),
    Ruta(
        slug="analisis-datos",
        titulo="Python para ciencia de datos",
        descripcion=(
            "NumPy, pandas, matplotlib, análisis exploratorio (EDA) y estadística "
            "descriptiva: las herramientas de Python para trabajar con datos antes "
            "de los modelos."
        ),
        tracks=("track-2",),
        requiere="python",
    ),
    Ruta(
        slug="estadistica",
        titulo="Estadística con Python",
        descripcion=(
            "Describir, resumir y graficar datos con Python, y entender qué mide "
            "cada número. Estadística descriptiva, probabilidad, inferencia y "
            "estadística bayesiana."
        ),
        tracks=("track-7", "track-8", "track-9", "track-10"),
        requiere="analisis-datos",
    ),
    Ruta(
        slug="data-science",
        titulo="Data Science",
        descripcion="Modelos de Machine Learning y Deep Learning sobre datos.",
        tracks=("track-3", "track-4"),
        requiere="analisis-datos",
    ),
    Ruta(
        slug="ingenieria-ia",
        titulo="Ingeniería de IA",
        descripcion="Sistemas con LLM y cómo llevarlos a producción (MLOps).",
        tracks=("track-5", "track-6"),
        requiere="data-science",
    ),
)

#: Módulos que pueden aparecer en más de una ruta. Hoy ninguno.
TRACKS_COMPARTIDOS: frozenset[str] = frozenset()


def validar_rutas(
    rutas: Iterable[Ruta] = RUTAS,
    compartidos: frozenset[str] = TRACKS_COMPARTIDOS,
) -> None:
    """Comprueba que la definición de rutas es coherente; si no, `ValueError`."""
    rutas = tuple(rutas)
    por_slug = {ruta.slug: ruta for ruta in rutas}
    if len(por_slug) != len(rutas):
        raise ValueError("hay slugs de ruta repetidos")

    apariciones: dict[str, int] = {}
    for ruta in rutas:
        for track in ruta.tracks:
            if track not in TRACK_TITLES:
                raise ValueError(f"la ruta {ruta.slug} usa un track que no existe")
            apariciones[track] = apariciones.get(track, 0) + 1
        if len(set(ruta.tracks)) != len(ruta.tracks):
            raise ValueError(f"la ruta {ruta.slug} repite un track")
        if not set(ruta.tracks_opcionales) <= set(ruta.tracks):
            raise ValueError(f"la ruta {ruta.slug} marca opcional un track ajeno")
        if ruta.requiere is not None and ruta.requiere not in por_slug:
            raise ValueError(f"la ruta {ruta.slug} requiere una ruta que no existe")

    for track in TRACK_TITLES:
        veces = apariciones.get(track, 0)
        if veces == 0:
            raise ValueError(f"el {track} no está en ninguna ruta")
        if veces > 1 and track not in compartidos:
            raise ValueError(f"el {track} está en más de una ruta")

    for ruta in rutas:
        vistas: set[str] = set()
        actual: Ruta | None = ruta
        while actual is not None:
            if actual.slug in vistas:
                raise ValueError(f"hay un ciclo de requisitos en {ruta.slug}")
            vistas.add(actual.slug)
            actual = por_slug[actual.requiere] if actual.requiere else None


validar_rutas()


def ruta_por_slug(slug: str) -> Ruta | None:
    return next((ruta for ruta in RUTAS if ruta.slug == slug), None)


def ruta_de_track(track: str) -> Ruta | None:
    """Primera ruta que contiene el track; None si no está en ninguna."""
    return next((ruta for ruta in RUTAS if track in ruta.tracks), None)
