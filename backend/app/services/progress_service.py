"""Servicio único de completitud de lecciones.

Fuente de verdad de "lección completada" y del porcentaje de progreso.
Se aplica en UN solo lugar (este módulo) y el resto del backend/frontend solo
lo consume. Regla:

- Un ejercicio cuenta como *hecho* cuando el usuario tiene al menos una
  ``CodeSubmission`` con ``result == "success"`` para ese ejercicio (dedup por
  ``exercise_id``: N submissions exitosas cuentan una sola vez). Esa regla vive
  en ``completed_exercise_ids`` y **nadie la reimplementa**: la llaman este
  módulo, ``GET /lessons/{id}`` y ``GET /exercises/lesson/{id}``.
- ``progress`` (0-100) = ejercicios_hechos / ejercicios_totales de la lección.
- ``status`` = ``"completed"`` cuando *todos* los ejercicios de la lección
  están hechos; ``"in_progress"`` en cualquier otro caso una vez que hay fila.
- ``score`` = Σ ``points`` de los ejercicios hechos. Es un valor **derivado**
  (no un acumulador), así reintentar un ejercicio ya aprobado nunca duplica XP.

Nota de contenido: dos lecciones puramente conceptuales ("Testing con pytest"
y "Módulos, Paquetes y Entornos") tienen su único ejercicio SIN ``hidden_tests``,
por lo que el cliente nunca puede reportar ``success`` y no se auto-completan
(quedan en 0% / in_progress). Es una deuda de contenido: necesitan
``hidden_tests`` para poder cerrarse (pendiente Bloque 4).
"""

from datetime import datetime
from typing import Any, Iterable

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.learning import CodeSubmission, Exercise, UserProgress

# Decisión de producto: 1 punto de ejercicio = 10 XP. El `score` que se
# persiste son puntos; el XP del dashboard es esa conversión, no otro contador.
XP_POR_PUNTO = 10


async def completed_exercise_ids(
    db: AsyncSession, user_id: int, exercise_ids: Iterable[int]
) -> set[int]:
    """Cuáles de ``exercise_ids`` tiene *hechos* ``user_id``.

    Fuente de verdad única de "ejercicio completado": al menos una
    ``CodeSubmission`` con ``result == "success"``, deduplicado por
    ``exercise_id``. Un intento fallido posterior a uno exitoso NO lo
    des-completa.

    Cualquier endpoint que necesite el flag debe llamar aquí en vez de
    repetir la query: si la regla cambia (p. ej. ejercicios opcionales),
    cambia en un solo sitio.
    """
    ids = list(exercise_ids)
    if not ids:
        return set()
    rows = (
        await db.execute(
            select(CodeSubmission.exercise_id)
            .where(
                CodeSubmission.user_id == user_id,
                CodeSubmission.exercise_id.in_(ids),
                CodeSubmission.result == "success",
            )
            .distinct()
        )
    ).all()
    return {row[0] for row in rows}


async def guardar_progreso(
    db: AsyncSession,
    user_id: int,
    lesson_id: int,
    cambios: dict[str, Any],
    al_crear: dict[str, Any] | None = None,
) -> UserProgress:
    """Crea o actualiza la única fila de progreso de la pareja.

    Es una sola sentencia apoyada en el índice único: dos ventanas que abren la
    lección a la vez acaban en la misma fila. Leer primero e insertar después
    dejaba hueco para duplicarla. No hace commit.
    """
    insert: Any = (
        pg_insert if db.get_bind().dialect.name == "postgresql" else sqlite_insert
    )
    valores = {
        "user_id": user_id,
        "lesson_id": lesson_id,
        **cambios,
        **(al_crear or {}),
    }
    sentencia = (
        insert(UserProgress)
        .values(**valores)
        .on_conflict_do_update(
            index_elements=[UserProgress.user_id, UserProgress.lesson_id],
            set_=cambios,
        )
        .returning(UserProgress)
    )
    return (
        await db.execute(sentencia, execution_options={"populate_existing": True})
    ).scalar_one()


async def recompute_lesson_progress(
    db: AsyncSession,
    user_id: int,
    lesson_id: int,
    exercises: Iterable[Exercise] | None = None,
    completed_ids: set[int] | None = None,
) -> UserProgress:
    """Recalcula y persiste el progreso de ``user_id`` en ``lesson_id``.

    Crea la fila ``UserProgress`` si no existe. Idempotente: llamarla N veces
    con el mismo estado de submissions produce el mismo resultado. No hace
    commit (lo decide el caller).

    Quien ya tenga los ejercicios de la lección y los hechos puede pasarlos
    para no volver a consultarlos.
    """
    if exercises is None:
        ex_rows = (
            await db.execute(
                select(Exercise.id, Exercise.points).where(
                    Exercise.lesson_id == lesson_id
                )
            )
        ).all()
        points_by_ex = {row[0]: (row[1] or 0) for row in ex_rows}
    else:
        points_by_ex = {ex.id: (ex.points or 0) for ex in exercises}
    total = len(points_by_ex)

    if completed_ids is None:
        completed_ids = await completed_exercise_ids(db, user_id, points_by_ex.keys())

    completed = len(completed_ids)
    score = sum(points_by_ex[eid] for eid in completed_ids)
    pct = 0 if total == 0 else round(completed / total * 100)
    is_complete = total > 0 and completed == total

    now = datetime.utcnow()
    nuevos = {
        "score": score,
        "progress": pct,
        "last_accessed": now,
        "status": "completed" if is_complete else "in_progress",
    }
    if is_complete:
        # La primera vez que se completó manda sobre las siguientes.
        nuevos["completed_at"] = func.coalesce(UserProgress.completed_at, now)
    return await guardar_progreso(
        db,
        user_id,
        lesson_id,
        nuevos,
        al_crear={"started_at": now, "completed_at": now if is_complete else None},
    )
