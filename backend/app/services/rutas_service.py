"""Consultas de las rutas de estudio (definidas en `core/rutas.py`)."""

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import defer

from app.core.rutas import RUTAS, Ruta, ruta_de_track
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


async def lecciones_completadas(db: AsyncSession, user_id: int) -> set[int]:
    result = await db.execute(
        select(UserProgress.lesson_id).where(
            UserProgress.user_id == user_id, UserProgress.status == "completed"
        )
    )
    return set(result.scalars().all())


async def ruta_sugerida(db: AsyncSession, user_id: int) -> str | None:
    """Ruta más avanzada (por posición en `RUTAS`) en la que el usuario tiene
    avance real. Abrir una lección sin resolver nada no cuenta."""
    result = await db.execute(
        select(Lesson.track)
        .join(UserProgress, UserProgress.lesson_id == Lesson.id)
        .where(
            UserProgress.user_id == user_id,
            Lesson.is_active,
            or_(UserProgress.progress > 0, UserProgress.status == "completed"),
        )
        .distinct()
    )
    posiciones = [
        RUTAS.index(ruta)
        for track in result.scalars().all()
        if (ruta := ruta_de_track(track)) is not None
    ]
    return RUTAS[max(posiciones)].slug if posiciones else None
