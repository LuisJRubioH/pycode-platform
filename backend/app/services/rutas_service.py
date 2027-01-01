"""Consultas de las rutas de estudio (definidas en `core/rutas.py`)."""

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import defer

from app.core.rutas import RUTAS, Ruta
from app.core.tracks import orden_de_track
from app.models.learning import Lesson, UserProgress


def sin_contenido():
    """Para los listados: el texto de todas las lecciones pesa más de 1 MB y
    ahí solo se muestran títulos. `raiseload` avisa si alguien lo lee."""
    return defer(Lesson.content, raiseload=True)


async def lecciones_de_ruta(db: AsyncSession, ruta: Ruta) -> list[Lesson]:
    """Lecciones activas de la ruta: por módulo y `order`; las compartidas, al
    final."""
    result = await db.execute(
        select(Lesson)
        .options(sin_contenido())
        .where(
            Lesson.is_active,
            or_(
                Lesson.track.in_(ruta.tracks),
                Lesson.title.in_(ruta.lecciones_compartidas),
            ),
        )
    )

    def posicion(lesson: Lesson) -> tuple[int, int, int]:
        modulo = (
            ruta.tracks.index(lesson.track)
            if lesson.track in ruta.tracks
            else len(ruta.tracks)
        )
        return (modulo, lesson.order or 0, lesson.id)

    return sorted(result.scalars().all(), key=posicion)


async def antes_de_empezar(db: AsyncSession, lecciones: list[Lesson]) -> list[Lesson]:
    """Prerrequisitos directos activos que no forman parte de `lecciones`
    (las de la ruta completa, compartidas incluidas)."""
    de_la_ruta = {lesson.id for lesson in lecciones}
    fuera = {
        previo
        for lesson in lecciones
        for previo in (lesson.prerequisites or [])
        if previo not in de_la_ruta
    }
    if not fuera:
        return []
    result = await db.execute(
        select(Lesson)
        .options(sin_contenido())
        .where(Lesson.is_active, Lesson.id.in_(fuera))
    )
    return sorted(
        result.scalars().all(),
        key=lambda t: (orden_de_track(t.track), t.order or 0, t.id),
    )


async def rutas_con_avance(
    db: AsyncSession, user_id: int
) -> tuple[dict[str, tuple[int, int]], str | None]:
    """Por ruta, cuántas lecciones tiene y cuántas completó el usuario; y la
    ruta sugerida. Son dos consultas, no una por ruta: cada una cruza la red.

    La sugerida es la más avanzada (por posición en `RUTAS`) con avance real.
    Abrir una lección sin resolver nada no cuenta.
    """
    lecciones = (
        await db.execute(
            select(Lesson.id, Lesson.track, Lesson.title).where(Lesson.is_active)
        )
    ).all()
    avance = {
        fila.lesson_id: fila
        for fila in await db.execute(
            select(
                UserProgress.lesson_id, UserProgress.status, UserProgress.progress
            ).where(UserProgress.user_id == user_id)
        )
    }
    hechas = {id_ for id_, fila in avance.items() if fila.status == "completed"}
    empezadas = hechas | {id_ for id_, fila in avance.items() if fila.progress}

    totales: dict[str, tuple[int, int]] = {}
    sugerida = None
    for ruta in RUTAS:
        de_la_ruta = {
            x.id
            for x in lecciones
            if x.track in ruta.tracks or x.title in ruta.lecciones_compartidas
        }
        totales[ruta.slug] = (len(de_la_ruta), len(de_la_ruta & hechas))
        if any(x.track in ruta.tracks and x.id in empezadas for x in lecciones):
            sugerida = ruta.slug
    return totales, sugerida


async def lecciones_completadas(db: AsyncSession, user_id: int) -> set[int]:
    result = await db.execute(
        select(UserProgress.lesson_id).where(
            UserProgress.user_id == user_id, UserProgress.status == "completed"
        )
    )
    return set(result.scalars().all())
