"""
Pydantic schemas for the ELO API.
"""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class PuzzleOfTheDayOut(BaseModel):
    """Puzzle del día PÚBLICO. Nunca incluye la respuesta (`correct_output`)
    ni `explanation`/`hint`: el alumno debe resolverlo para verla."""

    id: int
    date: date
    title: str
    category: str
    topic: str
    code_snippet: str
    difficulty_label: str
    elo_rating: int
    solve_rate: float


class PuzzleOut(BaseModel):
    id: int
    title: str
    category: str
    topic: str
    code_snippet: str
    difficulty_label: str
    elo_rating: int
    solve_rate: float
    source_book: Optional[str] = None
    # Marcas de progreso del usuario actual sobre este puzzle.
    # `attempted`: ¿alguna vez lo intentó? · `solved`: ¿al menos un intento
    # correcto? Usadas por el frontend para pintar los checks de progreso.
    attempted: bool = False
    solved: bool = False
    # Vio la solución (la pidió o agotó los intentos).
    revealed: bool = False

    model_config = {"from_attributes": True}


class PuzzleListOut(BaseModel):
    items: list[PuzzleOut]
    total: int


class PuzzleAttemptIn(BaseModel):
    puzzle_id: int
    user_answer: str
    time_spent_seconds: Optional[int] = None


class PuzzleAttemptOut(BaseModel):
    correct: bool
    # None mientras queden intentos: el navegador no recibe la respuesta.
    correct_output: Optional[str] = None
    explanation: Optional[str] = None
    mismatch: Optional[str] = None
    hints: list[str] = []
    revealed: bool = False
    attempts_left: int = 0
    # False si este intento no movió el ELO (no era el primero).
    counted: bool = True
    user_elo_before: int
    user_elo_after: int
    elo_delta_user: int
    puzzle_elo_before: int
    puzzle_elo_after: int
    rank_before: str
    rank_after: str
    rank_changed: bool
    rank_color: str
    expected_probability: float
    win_probability_label: str


class EloProfileOut(BaseModel):
    elo_rating: int
    elo_peak: int
    rank: str
    rank_color: str
    puzzles_attempted: int
    puzzles_correct: int
    accuracy: float
    streak_current: int
    streak_best: int


class EloRatingItem(BaseModel):
    """Una track de rating (dominio + scope) con su estado actual."""

    domain: str
    scope: str
    elo_rating: int
    elo_peak: int
    rank: str
    rank_color: str
    attempts: int
    correct: int
    accuracy: float
    streak_current: int
    streak_best: int


class EloDomainSummary(BaseModel):
    """Agregado por dominio (promedio de sus tracks)."""

    domain: str
    overall_elo: int
    rank: str
    rank_color: str
    tracks: int
    attempts: int
    correct: int


class EloRatingsOut(BaseModel):
    """ELO multidominio: overall global + agregados por dominio + tracks hoja."""

    global_elo: int
    global_rank: str
    global_rank_color: str
    domains: list[EloDomainSummary]
    tracks: list[EloRatingItem]


class EloHistoryPoint(BaseModel):
    elo_value: int
    delta: int
    correct: bool
    rank_label: str
    puzzle_title: str
    category: str
    created_at: datetime

    model_config = {"from_attributes": True}


class EloHistoryOut(BaseModel):
    history: list[EloHistoryPoint]
    total_points: int


class EloTableRow(BaseModel):
    elo_min: int
    elo_max: Optional[int]
    rank: str
    color: str
    is_current: bool = False


class EloRankTableOut(BaseModel):
    rows: list[EloTableRow]
    user_elo: int
    user_rank: str


class PuzzleSolutionOut(BaseModel):
    correct_output: str
    explanation: str
    elo_delta_user: int
    user_elo_after: int


class PuzzleAttemptHistoryItem(BaseModel):
    """Entrada del historial de intentos del usuario sobre un puzzle ELO."""

    id: int
    correct: bool
    user_answer: Optional[str] = None
    user_elo_before: int
    user_elo_after: int
    elo_delta_user: int
    expected_probability: float
    time_spent_seconds: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class PuzzleAttemptHistoryOut(BaseModel):
    items: list[PuzzleAttemptHistoryItem]
    total: int
