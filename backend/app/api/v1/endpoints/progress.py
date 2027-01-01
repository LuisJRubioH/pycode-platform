"""
User progress endpoints.
"""

from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import load_only

from app.core.database import get_db
from app.services.progress_service import (
    XP_POR_PUNTO,
    completed_exercise_ids,
    guardar_progreso,
)
from app.services.rutas_service import lecciones_completadas, sin_contenido
from app.core.rutas import ruta_por_slug
from app.core.security import get_current_active_user
from app.core.tracks import TRACK_TITLES
from app.models.user import User
from app.models.capstone import Capstone, CapstoneSubmission
from app.models.code_quality import CodeQualitySnapshot
from app.models.learning import UserProgress, Lesson, CodeSubmission, Exercise
from app.schemas.learning import (
    CodeQualityPoint,
    CodeQualityProgressOut,
    CodeQualitySummary,
    CompetencyLessonItem,
    CompetencyOut,
    ProgressResponse,
    ProgressUpdate,
    TrackStatusItem,
)

router = APIRouter()


@router.get("/", response_model=List[ProgressResponse])
async def get_user_progress(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get all progress for current user."""
    result = await db.execute(
        select(UserProgress).where(UserProgress.user_id == current_user.id)
    )
    return result.scalars().all()


@router.get("/stats")
async def get_progress_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get user progress statistics."""
    # Get counts
    progress_result = await db.execute(
        select(
            func.count(UserProgress.id).label("total_lessons"),
            func.sum(UserProgress.score).label("total_score"),
        ).where(UserProgress.user_id == current_user.id)
    )
    stats = progress_result.one()

    completed_result = await db.execute(
        select(func.count(UserProgress.id)).where(
            UserProgress.user_id == current_user.id, UserProgress.status == "completed"
        )
    )
    completed_lessons = completed_result.scalar()

    # Get submissions count
    submissions_result = await db.execute(
        select(func.count(CodeSubmission.id)).where(
            CodeSubmission.user_id == current_user.id
        )
    )
    submissions_count = submissions_result.scalar()

    # Get streak (simplified - days with activity)
    # For now, return placeholder
    streak_days = 0

    return {
        "total_lessons": stats.total_lessons or 0,
        "completed_lessons": completed_lessons or 0,
        "total_score": stats.total_score or 0,
        "total_submissions": submissions_count or 0,
        "streak_days": streak_days,
        "level": "beginner",
        "xp_points": (stats.total_score or 0) * XP_POR_PUNTO,
    }


@router.post("/update")
async def update_progress(
    update: ProgressUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Update progress for a lesson."""
    now = datetime.utcnow()
    cambios = {
        "status": update.status,
        "progress": update.progress,
        "time_spent": func.coalesce(UserProgress.time_spent, 0) + update.time_spent,
        "last_accessed": now,
    }
    if update.status == "completed":
        cambios["completed_at"] = func.coalesce(UserProgress.completed_at, now)
    progress = await guardar_progreso(
        db,
        current_user.id,
        update.lesson_id,
        cambios,
        al_crear={
            "time_spent": update.time_spent,
            "started_at": now if update.status == "in_progress" else None,
            "completed_at": now if update.status == "completed" else None,
        },
    )

    await db.commit()
    await db.refresh(progress)

    return progress


@router.get("/competencies", response_model=List[CompetencyOut])
async def get_competencies(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Mapa de competencias del Track 1 (Python).

    Agrupa todas las lecciones activas por `category` y, para el usuario
    actual, calcula:
    - lecciones completadas (UserProgress.status == "completed").
    - ejercicios completados (CodeSubmission.result == "success",
      deduplicado por exercise_id; un ejercicio cuenta una sola vez aun
      si el alumno tiene N submissions exitosas).

    Filtro por user_id en queries de progreso/submissions; un usuario
    nunca ve datos de otro.
    """
    lessons_q = (
        select(Lesson)
        .options(sin_contenido())
        .where(Lesson.is_active)
        .order_by(Lesson.order)
    )
    lessons = (await db.execute(lessons_q)).scalars().all()

    progress_rows = (
        (
            await db.execute(
                select(UserProgress).where(UserProgress.user_id == current_user.id)
            )
        )
        .scalars()
        .all()
    )
    progress_map = {p.lesson_id: p for p in progress_rows}

    ex_rows = (
        await db.execute(
            select(Exercise.lesson_id, Exercise.id).order_by(Exercise.lesson_id)
        )
    ).all()
    lesson_ex_ids: dict[int, list[int]] = {}
    for lesson_id, ex_id in ex_rows:
        lesson_ex_ids.setdefault(lesson_id, []).append(ex_id)

    successful_ex_ids = await completed_exercise_ids(
        db,
        current_user.id,
        [ex_id for ids in lesson_ex_ids.values() for ex_id in ids],
    )

    by_category: dict[str, dict] = {}
    for lesson in lessons:
        category = lesson.category or "otros"
        bucket = by_category.setdefault(
            category,
            {
                "category": category,
                "lessons_total": 0,
                "lessons_completed": 0,
                "exercises_total": 0,
                "exercises_completed": 0,
                "lessons": [],
            },
        )
        bucket["lessons_total"] += 1
        prog = progress_map.get(lesson.id)
        is_done = bool(prog and prog.status == "completed")
        if is_done:
            bucket["lessons_completed"] += 1
        ex_ids = lesson_ex_ids.get(lesson.id, [])
        bucket["exercises_total"] += len(ex_ids)
        completed_in_lesson = sum(1 for eid in ex_ids if eid in successful_ex_ids)
        bucket["exercises_completed"] += completed_in_lesson
        bucket["lessons"].append(
            CompetencyLessonItem(
                id=lesson.id,
                title=lesson.title,
                difficulty=lesson.difficulty,
                completed=is_done,
                exercises_completed=completed_in_lesson,
                exercises_total=len(ex_ids),
            )
        )

    return [CompetencyOut(**bucket) for bucket in by_category.values()]


@router.get("/track-status", response_model=List[TrackStatusItem])
async def get_track_status(
    route: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Estado agregado por Track para el usuario actual.

    Itera los tracks conocidos (TRACK_TITLES) filtrando lecciones por
    `Lesson.track` y eligiendo el capstone canonico del track por
    `Capstone.track == track` con `order_index` ascendente.

    Devuelve solo los tracks que tengan al menos una leccion activa o un
    capstone activo, para no exponer placeholders vacios de tracks futuros.

    El gate del certificado (`certificate_unlocked`) se computa server-side:
    queda True solo cuando existe una `CapstoneSubmission` del usuario
    actual con `status="passed"` para el capstone del track.

    Con `route=<slug>` devuelve solo los tracks de esa ruta, en su orden.
    """
    tracks = list(TRACK_TITLES)
    if route is not None:
        ruta = ruta_por_slug(route)
        if ruta is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="ruta desconocida",
            )
        tracks = list(ruta.tracks)

    lessons_all = (
        (
            await db.execute(
                select(Lesson)
                .options(sin_contenido())
                .where(Lesson.is_active.is_(True))
            )
        )
        .scalars()
        .all()
    )
    lessons_by_track: dict[str, list[Lesson]] = {}
    for lesson in lessons_all:
        lessons_by_track.setdefault(lesson.track or "track-1", []).append(lesson)

    cap_rows = (
        (
            await db.execute(
                select(Capstone)
                .options(
                    load_only(Capstone.slug, Capstone.title, Capstone.track),
                )
                .where(Capstone.is_active.is_(True))
                .order_by(Capstone.order_index.asc())
            )
        )
        .scalars()
        .all()
    )
    capstones_by_track: dict[str, Capstone] = {}
    for cap in cap_rows:
        # order_index asc + dict.setdefault => primer capstone por track
        capstones_by_track.setdefault(cap.track, cap)

    # Una consulta por dato, no por track: cada una cruza la red hasta la base.
    lecciones_hechas = await lecciones_completadas(db, current_user.id)
    ejercicios_por_leccion: dict[int, list[int]] = {}
    for lesson_id, ex_id in (
        await db.execute(select(Exercise.lesson_id, Exercise.id))
    ).all():
        ejercicios_por_leccion.setdefault(lesson_id, []).append(ex_id)
    ejercicios_hechos = await completed_exercise_ids(
        db,
        current_user.id,
        [ex_id for ids in ejercicios_por_leccion.values() for ex_id in ids],
    )
    entregas: dict[int, CapstoneSubmission] = {}
    for entrega in (
        await db.execute(
            select(CapstoneSubmission)
            .where(CapstoneSubmission.user_id == current_user.id)
            .order_by(CapstoneSubmission.created_at.desc())
        )
    ).scalars():
        entregas.setdefault(entrega.capstone_id, entrega)  # la más reciente

    items: list[TrackStatusItem] = []
    for track_key in tracks:
        track_title_value = TRACK_TITLES[track_key]
        lessons = lessons_by_track.get(track_key, [])
        capstone = capstones_by_track.get(track_key)
        if not lessons and capstone is None:
            continue  # no exponer tracks vacios (3-6 hoy)

        lesson_ids = [lesson.id for lesson in lessons]
        lessons_total = len(lesson_ids)

        completed_lessons = sum(1 for id_ in lesson_ids if id_ in lecciones_hechas)

        exercise_ids = [
            ex_id for id_ in lesson_ids for ex_id in ejercicios_por_leccion.get(id_, [])
        ]
        exercises_total = len(exercise_ids)
        completed_exercises = sum(1 for id_ in exercise_ids if id_ in ejercicios_hechos)

        capstone_slug = None
        capstone_title = None
        capstone_status = None
        capstone_tests_passed = None
        capstone_tests_total = None
        certificate_unlocked = False

        if capstone is not None:
            capstone_slug = capstone.slug
            capstone_title = capstone.title
            submission = entregas.get(capstone.id)
            if submission is not None:
                capstone_status = submission.status
                capstone_tests_passed = submission.tests_passed
                capstone_tests_total = submission.tests_total
                certificate_unlocked = submission.status == "passed"

        items.append(
            TrackStatusItem(
                track=track_key,
                title=track_title_value,
                lessons_total=lessons_total,
                lessons_completed=completed_lessons,
                exercises_total=exercises_total,
                exercises_completed=completed_exercises,
                capstone_slug=capstone_slug,
                capstone_title=capstone_title,
                capstone_status=capstone_status,
                capstone_tests_passed=capstone_tests_passed,
                capstone_tests_total=capstone_tests_total,
                certificate_unlocked=certificate_unlocked,
            )
        )

    return items


@router.get("/code-quality", response_model=CodeQualityProgressOut)
async def get_code_quality_progress(
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Progresión de calidad de código del usuario.

    Serie temporal de snapshots (logic/general del evaluador LLM + static del
    análisis estático) + medias agregadas. Filtro por user_id; un usuario
    nunca ve datos de otro.
    """
    limit = max(1, min(limit, 200))
    rows = (
        (
            await db.execute(
                select(CodeQualitySnapshot)
                .where(CodeQualitySnapshot.user_id == current_user.id)
                .order_by(CodeQualitySnapshot.created_at)
                .limit(limit)
            )
        )
        .scalars()
        .all()
    )

    def avg(values: list) -> float | None:
        nums = [v for v in values if v is not None]
        return round(sum(nums) / len(nums), 1) if nums else None

    points = [
        CodeQualityPoint(
            created_at=r.created_at,
            logic_score=r.logic_score,
            general_score=r.general_score,
            static_score=r.static_score,
        )
        for r in rows
    ]
    summary = CodeQualitySummary(
        count=len(rows),
        avg_logic=avg([r.logic_score for r in rows]),
        avg_general=avg([r.general_score for r in rows]),
        avg_static=avg([r.static_score for r in rows]),
        latest_static=rows[-1].static_score if rows else None,
    )
    return CodeQualityProgressOut(points=points, summary=summary)


@router.get("/recent-activity")
async def get_recent_activity(
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get recent user activity."""
    # Get recent submissions with lesson info
    result = await db.execute(
        select(CodeSubmission, Exercise, Lesson)
        .join(Exercise, CodeSubmission.exercise_id == Exercise.id)
        .join(Lesson, Exercise.lesson_id == Lesson.id)
        .where(CodeSubmission.user_id == current_user.id)
        .order_by(CodeSubmission.created_at.desc())
        .limit(limit)
    )

    activities = []
    for submission, exercise, lesson in result.all():
        activities.append(
            {
                "type": "exercise",
                "title": exercise.title,
                "lesson_title": lesson.title,
                "result": submission.result,
                "created_at": submission.created_at,
            }
        )

    return activities
