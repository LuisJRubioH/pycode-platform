"""
FastAPI endpoints for the ELO puzzle system.
"""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.elo_models import EloHistory, EloRating, Puzzle, PuzzleAttempt
from app.models.user import User
from app.services.elo_rating_service import (
    DOMAIN_PUZZLE,
    apply_result_to_rating,
    get_or_init_rating,
)
from app.schemas.elo_schemas import (
    EloDomainSummary,
    EloHistoryOut,
    EloHistoryPoint,
    EloProfileOut,
    EloRankTableOut,
    EloRatingItem,
    EloRatingsOut,
    EloTableRow,
    PuzzleListOut,
    PuzzleAttemptHistoryItem,
    PuzzleAttemptHistoryOut,
    PuzzleAttemptIn,
    PuzzleAttemptOut,
    PuzzleOfTheDayOut,
    PuzzleOut,
    PuzzleSolutionOut,
)
from app.services.elo_service import (
    expected_score,
    get_rank,
    get_rank_color,
    process_attempt,
    win_probability_label,
)
from app.services.profile_service import get_or_create_profile
from app.services.puzzle_answer import describir_fallo, respuesta_correcta
from app.services.puzzle_hints import PUZZLE_HINTS
from app.services.puzzle_seed import seed_interview_puzzles

router = APIRouter()

# Con este número de fallos se muestra la solución.
MAX_FALLOS = 3


def _estado(filas) -> tuple[bool, bool, int]:
    """(resuelto, solución vista, fallos) a partir de (correct, user_answer).

    Una fila sin `user_answer` es un "Ver solución". No hay columnas nuevas:
    todo se deriva de `puzzle_attempts`.
    """
    resuelto = any(correct for correct, _ in filas)
    fallos = sum(1 for correct, answer in filas if not correct and answer is not None)
    vista = any(answer is None for _, answer in filas) or (
        not resuelto and fallos >= MAX_FALLOS
    )
    return resuelto, vista, fallos


def _pistas(puzzle: Puzzle) -> list[str]:
    pistas = PUZZLE_HINTS.get(puzzle.slug)
    if pistas:
        return list(pistas)
    return [puzzle.hint] if puzzle.hint else []


@router.get("/profile", response_model=EloProfileOut)
async def get_elo_profile(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    profile = await get_or_create_profile(db, current_user.id)
    await db.commit()
    return EloProfileOut(
        elo_rating=profile.elo_rating,
        elo_peak=profile.elo_peak,
        rank=profile.rank,
        rank_color=get_rank_color(get_rank(profile.elo_rating)),
        puzzles_attempted=profile.puzzles_attempted,
        puzzles_correct=profile.puzzles_correct,
        accuracy=profile.accuracy,
        streak_current=profile.streak_current,
        streak_best=profile.streak_best,
    )


@router.get("/ratings", response_model=EloRatingsOut)
async def get_elo_ratings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """ELO multidominio del usuario: overall global + agregados por dominio +
    todas las tracks hoja (puzzle:<categoria>, challenge:<dificultad>)."""
    profile = await get_or_create_profile(db, current_user.id)
    rows = (
        (
            await db.execute(
                select(EloRating)
                .where(EloRating.user_id == current_user.id)
                .order_by(EloRating.domain, EloRating.scope)
            )
        )
        .scalars()
        .all()
    )
    await db.commit()

    tracks: list[EloRatingItem] = []
    by_domain: dict[str, dict] = {}
    for r in rows:
        tracks.append(
            EloRatingItem(
                domain=r.domain,
                scope=r.scope,
                elo_rating=r.elo_rating,
                elo_peak=r.elo_peak,
                rank=r.rank,
                rank_color=get_rank_color(get_rank(r.elo_rating)),
                attempts=r.attempts,
                correct=r.correct,
                accuracy=r.accuracy,
                streak_current=r.streak_current,
                streak_best=r.streak_best,
            )
        )
        agg = by_domain.setdefault(r.domain, {"elos": [], "attempts": 0, "correct": 0})
        agg["elos"].append(r.elo_rating)
        agg["attempts"] += r.attempts
        agg["correct"] += r.correct

    domains: list[EloDomainSummary] = []
    for domain, agg in by_domain.items():
        overall = round(sum(agg["elos"]) / len(agg["elos"]))
        rank_enum = get_rank(overall)
        domains.append(
            EloDomainSummary(
                domain=domain,
                overall_elo=overall,
                rank=rank_enum.value,
                rank_color=get_rank_color(rank_enum),
                tracks=len(agg["elos"]),
                attempts=agg["attempts"],
                correct=agg["correct"],
            )
        )

    global_rank = get_rank(profile.elo_rating)
    return EloRatingsOut(
        global_elo=profile.elo_rating,
        global_rank=global_rank.value,
        global_rank_color=get_rank_color(global_rank),
        domains=domains,
        tracks=tracks,
    )


@router.get("/history", response_model=EloHistoryOut)
async def get_elo_history(
    limit: int = 50,
    domain: str | None = None,
    scope: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Timeline ELO del usuario. Opcionalmente filtra por track (`domain` +
    `scope`) para graficar la progresión de una categoría concreta. Sin
    filtros devuelve todos los puntos (compatibilidad con la UI anterior)."""
    profile = await get_or_create_profile(db, current_user.id)
    query = select(EloHistory).where(EloHistory.user_profile_id == profile.id)
    if domain is not None:
        query = query.where(EloHistory.domain == domain)
    if scope is not None:
        query = query.where(EloHistory.category == scope)
    result = await db.execute(query.order_by(EloHistory.created_at).limit(limit))
    history = result.scalars().all()
    await db.commit()
    return EloHistoryOut(
        history=[EloHistoryPoint.model_validate(point) for point in history],
        total_points=len(history),
    )


@router.get("/rank-table", response_model=EloRankTableOut)
async def get_rank_table(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    profile = await get_or_create_profile(db, current_user.id)
    user_elo = profile.elo_rating
    await db.commit()

    rows_source = [
        (2500, None, "World Class"),
        (2400, 2500, "Grandmaster"),
        (2300, 2400, "International Master"),
        (2200, 2300, "Master"),
        (2100, 2200, "National Master"),
        (2000, 2100, "Master Candidate"),
        (1900, 2000, "Authority"),
        (1800, 1900, "Professional"),
        (1700, 1800, "Expert"),
        (1600, 1700, "Experienced Intermediate"),
        (1500, 1600, "Intermediate"),
        (1400, 1500, "Experienced Learner"),
        (1300, 1400, "Learner"),
        (1200, 1300, "Scholar"),
        (1100, 1200, "Autodidact"),
        (1000, 1100, "Beginner"),
        (0, 1000, "Basic Knowledge"),
    ]

    rows = []
    for elo_min, elo_max, rank_name in rows_source:
        current_rank = get_rank(elo_min)
        rows.append(
            EloTableRow(
                elo_min=elo_min,
                elo_max=elo_max,
                rank=rank_name,
                color=get_rank_color(current_rank),
                is_current=user_elo >= elo_min
                and (elo_max is None or user_elo < elo_max),
            )
        )

    return EloRankTableOut(
        rows=rows, user_elo=user_elo, user_rank=get_rank(user_elo).value
    )


@router.get("/puzzle-of-the-day", response_model=PuzzleOfTheDayOut)
async def get_puzzle_of_the_day(db: AsyncSession = Depends(get_db)):
    """Puzzle del día PÚBLICO (sin auth).

    Selección determinista por fecha UTC sobre los puzzles activos no
    avanzados: cambia cada día y es estable durante todo el día. Sirve de
    gancho en la landing — cualquiera lo ve, pero para resolverlo y ganar
    ELO hay que registrarse.

    Guard rail: la respuesta NUNCA incluye `correct_output`/`explanation`.
    """
    result = await db.execute(
        select(Puzzle)
        .where(Puzzle.is_active.is_(True), Puzzle.is_advanced.is_(False))
        .order_by(Puzzle.id.asc())
    )
    puzzles = result.scalars().all()
    if not puzzles:
        raise HTTPException(status_code=404, detail="No puzzles available")

    today = datetime.utcnow().date()
    puzzle = puzzles[today.toordinal() % len(puzzles)]
    return PuzzleOfTheDayOut(
        id=puzzle.id,
        date=today,
        title=puzzle.title,
        category=puzzle.category,
        topic=puzzle.topic,
        code_snippet=puzzle.code_snippet,
        difficulty_label=puzzle.difficulty_label,
        elo_rating=puzzle.elo_rating,
        solve_rate=puzzle.solve_rate,
    )


@router.get("/next-puzzle", response_model=PuzzleOut)
async def get_next_puzzle(
    category: str = "python",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    profile = await get_or_create_profile(db, current_user.id)
    user_elo = profile.elo_rating

    target_min = max(0, user_elo - 200)
    target_max = user_elo + 300

    result = await db.execute(
        select(Puzzle)
        .where(
            and_(
                Puzzle.category == category,
                Puzzle.is_active.is_(True),
                Puzzle.elo_rating >= target_min,
                Puzzle.elo_rating <= target_max,
            )
        )
        .order_by(func.random())
        .limit(1)
    )
    puzzle = result.scalar_one_or_none()

    if not puzzle:
        fallback_result = await db.execute(
            select(Puzzle)
            .where(and_(Puzzle.category == category, Puzzle.is_active.is_(True)))
            .order_by(func.random())
            .limit(1)
        )
        puzzle = fallback_result.scalar_one_or_none()

    await db.commit()

    if not puzzle:
        raise HTTPException(status_code=404, detail="No puzzles available")

    return PuzzleOut.model_validate(puzzle)


@router.get("/puzzles", response_model=PuzzleListOut)
async def list_puzzles(
    category: str = "python",
    limit: int = 24,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    query = (
        select(Puzzle)
        .where(and_(Puzzle.category == category, Puzzle.is_active.is_(True)))
        .order_by(Puzzle.elo_rating.asc(), Puzzle.id.asc())
        .limit(max(1, min(limit, 100)))
    )
    result = await db.execute(query)
    items = result.scalars().all()

    # Progreso del user actual: una query plana y agregamos en Python para
    # ser cross-dialect (bool_or no existe en SQLite y los tests corren
    # contra SQLite). El conjunto está acotado por `limit` puzzles.
    puzzle_ids = [p.id for p in items]
    filas: dict[int, list] = {}
    if puzzle_ids:
        progress_rows = await db.execute(
            select(
                PuzzleAttempt.puzzle_id,
                PuzzleAttempt.correct,
                PuzzleAttempt.user_answer,
            ).where(
                and_(
                    PuzzleAttempt.user_id == current_user.id,
                    PuzzleAttempt.puzzle_id.in_(puzzle_ids),
                )
            )
        )
        for puzzle_id, correct, answer in progress_rows:
            filas.setdefault(puzzle_id, []).append((correct, answer))

    await db.commit()

    out_items: list[PuzzleOut] = []
    for puzzle in items:
        po = PuzzleOut.model_validate(puzzle)
        po.attempted = puzzle.id in filas
        po.solved, po.revealed, _ = _estado(filas.get(puzzle.id, []))
        out_items.append(po)
    return PuzzleListOut(items=out_items, total=len(out_items))


@router.get("/interview-problems", response_model=PuzzleListOut)
async def list_interview_problems(
    limit: int = 24,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await list_puzzles(
        category="interview",
        limit=limit,
        db=db,
        current_user=current_user,
    )
    if result.total > 0:
        return result

    # Self-heal: if interview bank is empty, try seeding and return again.
    await seed_interview_puzzles(db)
    return await list_puzzles(
        category="interview",
        limit=limit,
        db=db,
        current_user=current_user,
    )


@router.get("/puzzles/{puzzle_id}/attempts", response_model=PuzzleAttemptHistoryOut)
async def get_puzzle_attempts(
    puzzle_id: int,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Historial de intentos del usuario actual sobre este puzzle ELO.

    Filtro por user_id; un usuario nunca ve intentos de otro.
    """
    limit = max(1, min(limit, 100))
    result = await db.execute(
        select(PuzzleAttempt)
        .where(
            and_(
                PuzzleAttempt.user_id == current_user.id,
                PuzzleAttempt.puzzle_id == puzzle_id,
            )
        )
        .order_by(PuzzleAttempt.created_at.desc())
        .limit(limit)
    )
    items = result.scalars().all()
    return PuzzleAttemptHistoryOut(
        items=[PuzzleAttemptHistoryItem.model_validate(a) for a in items],
        total=len(items),
    )


async def _puzzle_activo(db: AsyncSession, puzzle_id: int) -> Puzzle:
    puzzle = await db.get(Puzzle, puzzle_id)
    if not puzzle or not puzzle.is_active:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    return puzzle


async def _filas(db: AsyncSession, user_id: int, puzzle_id: int) -> list:
    rows = await db.execute(
        select(PuzzleAttempt.correct, PuzzleAttempt.user_answer).where(
            and_(
                PuzzleAttempt.user_id == user_id,
                PuzzleAttempt.puzzle_id == puzzle_id,
            )
        )
    )
    return [tuple(row) for row in rows]


def _sin_cambio(profile, puzzle: Puzzle) -> dict:
    """Campos de ELO de un intento que no puntúa."""
    rank = get_rank(profile.elo_rating)
    probabilidad = expected_score(profile.elo_rating, puzzle.elo_rating)
    return dict(
        counted=False,
        user_elo_before=profile.elo_rating,
        user_elo_after=profile.elo_rating,
        elo_delta_user=0,
        puzzle_elo_before=puzzle.elo_rating,
        puzzle_elo_after=puzzle.elo_rating,
        rank_before=rank.value,
        rank_after=rank.value,
        rank_changed=False,
        rank_color=get_rank_color(rank),
        expected_probability=probabilidad,
        win_probability_label=win_probability_label(probabilidad),
    )


async def _registrar_primero(
    db: AsyncSession,
    profile,
    puzzle: Puzzle,
    user_id: int,
    correct: bool,
    answer: str | None,
    seconds: int | None,
) -> dict:
    """Primer intento del alumno en el puzzle: el único que mueve el ELO."""
    result = process_attempt(
        user_elo=profile.elo_rating,
        puzzle_elo=puzzle.elo_rating,
        correct=correct,
        advanced=puzzle.is_advanced,
    )

    profile.elo_rating = result.user_elo_after
    profile.elo_peak = max(profile.elo_peak, result.user_elo_after)
    profile.rank = result.rank_after.value
    profile.puzzles_attempted += 1
    profile.last_activity = datetime.utcnow()
    if correct:
        profile.puzzles_correct += 1
        profile.streak_current += 1
        profile.streak_best = max(profile.streak_best, profile.streak_current)
    else:
        profile.streak_current = 0

    puzzle.elo_rating = result.puzzle_elo_after
    puzzle.times_attempted += 1
    if correct:
        puzzle.times_correct += 1

    attempt = PuzzleAttempt(
        user_id=user_id,
        puzzle_id=puzzle.id,
        correct=correct,
        user_answer=answer,
        user_elo_before=result.user_elo_before,
        user_elo_after=result.user_elo_after,
        puzzle_elo_before=result.puzzle_elo_before,
        puzzle_elo_after=result.puzzle_elo_after,
        elo_delta_user=result.delta_user,
        elo_delta_puzzle=result.delta_puzzle,
        expected_probability=result.expected_probability,
        time_spent_seconds=seconds,
    )
    db.add(attempt)
    await db.flush()

    # Rating por track (dominio "puzzle", scope = categoría del puzzle).
    # Calcula independiente del overall global: usa el ELO de la track como
    # user_elo y el ELO del puzzle ANTES del intento. Lazy-init heredando el
    # ELO global para dar continuidad al separar.
    track = await get_or_init_rating(
        db,
        user_id,
        DOMAIN_PUZZLE,
        puzzle.category,
        fallback_elo=result.user_elo_before,
    )
    track_result = process_attempt(
        user_elo=track.elo_rating,
        puzzle_elo=result.puzzle_elo_before,
        correct=correct,
        advanced=puzzle.is_advanced,
    )
    apply_result_to_rating(track, track_result)

    # El timeline vive por track: elo_value/delta/rank son los de la track.
    db.add(
        EloHistory(
            user_profile_id=profile.id,
            puzzle_id=puzzle.id,
            attempt_id=attempt.id,
            elo_value=track_result.user_elo_after,
            delta=track_result.delta_user,
            correct=correct,
            rank_label=track_result.rank_after.value,
            puzzle_title=puzzle.title,
            category=puzzle.category,
            domain=DOMAIN_PUZZLE,
        )
    )

    return dict(
        counted=True,
        user_elo_before=result.user_elo_before,
        user_elo_after=result.user_elo_after,
        elo_delta_user=result.delta_user,
        puzzle_elo_before=result.puzzle_elo_before,
        puzzle_elo_after=result.puzzle_elo_after,
        rank_before=result.rank_before.value,
        rank_after=result.rank_after.value,
        rank_changed=result.rank_changed,
        rank_color=get_rank_color(result.rank_after),
        expected_probability=result.expected_probability,
        win_probability_label=win_probability_label(result.expected_probability),
    )


def _fila_sin_puntos(profile, puzzle: Puzzle, user_id: int, **campos) -> PuzzleAttempt:
    probabilidad = expected_score(profile.elo_rating, puzzle.elo_rating)
    return PuzzleAttempt(
        user_id=user_id,
        puzzle_id=puzzle.id,
        user_elo_before=profile.elo_rating,
        user_elo_after=profile.elo_rating,
        puzzle_elo_before=puzzle.elo_rating,
        puzzle_elo_after=puzzle.elo_rating,
        elo_delta_user=0,
        elo_delta_puzzle=0,
        expected_probability=probabilidad,
        **campos,
    )


@router.post("/attempt", response_model=PuzzleAttemptOut)
async def submit_puzzle_attempt(
    payload: PuzzleAttemptIn,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Califica una respuesta.

    Solo el primer intento cambia ELO y racha. La solución y la explicación no
    salen hasta acertar, pedirlas o llegar a `MAX_FALLOS`. Con el puzzle ya
    cerrado se califica como práctica y no se guarda.
    """
    puzzle = await _puzzle_activo(db, payload.puzzle_id)
    profile = await get_or_create_profile(db, current_user.id)
    user_answer = payload.user_answer.strip()
    is_correct = respuesta_correcta(user_answer, puzzle.correct_output)

    filas = await _filas(db, current_user.id, puzzle.id)
    resuelto, vista, fallos = _estado(filas)

    if not filas:
        elo = await _registrar_primero(
            db,
            profile,
            puzzle,
            current_user.id,
            is_correct,
            user_answer,
            payload.time_spent_seconds,
        )
    else:
        elo = _sin_cambio(profile, puzzle)
        if not (resuelto or vista):
            db.add(
                _fila_sin_puntos(
                    profile,
                    puzzle,
                    current_user.id,
                    correct=is_correct,
                    user_answer=user_answer,
                    time_spent_seconds=payload.time_spent_seconds,
                )
            )
    await db.commit()

    if not is_correct and not (resuelto or vista):
        fallos += 1
    mostrar = is_correct or resuelto or vista or fallos >= MAX_FALLOS

    return PuzzleAttemptOut(
        correct=is_correct,
        correct_output=puzzle.correct_output if mostrar else None,
        explanation=puzzle.explanation if mostrar else None,
        mismatch=(
            None if is_correct else describir_fallo(user_answer, puzzle.correct_output)
        ),
        hints=[] if is_correct else _pistas(puzzle),
        revealed=vista or (not is_correct and not resuelto and fallos >= MAX_FALLOS),
        attempts_left=0 if mostrar else MAX_FALLOS - fallos,
        **elo,
    )


@router.post("/puzzles/{puzzle_id}/solution", response_model=PuzzleSolutionOut)
async def reveal_puzzle_solution(
    puzzle_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Muestra la solución. Antes de cualquier intento cuenta como fallo."""
    puzzle = await _puzzle_activo(db, puzzle_id)
    profile = await get_or_create_profile(db, current_user.id)
    filas = await _filas(db, current_user.id, puzzle.id)
    resuelto, vista, _ = _estado(filas)

    delta = 0
    if not filas:
        elo = await _registrar_primero(
            db, profile, puzzle, current_user.id, False, None, None
        )
        delta = elo["elo_delta_user"]
    elif not (resuelto or vista):
        db.add(
            _fila_sin_puntos(
                profile, puzzle, current_user.id, correct=False, user_answer=None
            )
        )
    await db.commit()

    return PuzzleSolutionOut(
        correct_output=puzzle.correct_output,
        explanation=puzzle.explanation,
        elo_delta_user=delta,
        user_elo_after=profile.elo_rating,
    )
