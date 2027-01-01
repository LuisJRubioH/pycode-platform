"""
AI Tutor endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.rate_limit import limiter
from app.core.security import fijar_usuario_rls, get_current_active_user
from app.models.code_evaluation import CodeEvaluation
from app.models.code_quality import CodeQualitySnapshot
from app.models.user import User
from app.schemas.evaluation import EvaluationRequest, EvaluationResponse
from app.services.ai_tutor import AITutorService
from app.services.code_quality_service import analyze_code
from app.services.evaluation_service import EvaluationService

router = APIRouter()
tutor_service = AITutorService()
evaluation_service = EvaluationService(tutor_service)


class TutorMessage(BaseModel):
    message: str
    context: dict = Field(default_factory=dict)


class TutorResponse(BaseModel):
    response: str


@router.post("/ask", response_model=TutorResponse)
@limiter.limit("50/day")
async def ask_tutor(
    request: Request,
    message: TutorMessage,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Ask the AI tutor a question (HTTP endpoint fallback)."""
    # Devuelve la conexión: el modelo puede tardar y el pool es pequeño.
    await db.commit()
    try:
        response = await tutor_service.get_response(message.message, message.context)
        return {"response": response}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting tutor response: {str(e)}",
        )


@router.post(
    "/evaluate",
    response_model=EvaluationResponse,
    status_code=status.HTTP_201_CREATED,
)
@limiter.limit("30/hour")
async def evaluate_code(
    request: Request,
    payload: EvaluationRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Evalúa un intento de código del estudiante de forma atómica.

    A diferencia del WS `/ws/tutor`, este endpoint NO mantiene historial
    conversacional: cada llamada produce una `CodeEvaluation` con su
    verdict, persistida en la DB para construir métricas de progreso.
    """
    # Devuelve la conexión: el modelo puede tardar y el pool es pequeño.
    await db.commit()
    try:
        verdict = await evaluation_service.evaluate(payload)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"El evaluador no pudo procesar el código: {exc}",
        )

    await fijar_usuario_rls(db, current_user.id)
    record = CodeEvaluation(
        user_id=current_user.id,
        exercise_id=payload.exercise_id,
        problem_description=payload.problem_description,
        code=payload.code,
        expected_output=payload.expected_output,
        actual_output=payload.actual_output,
        verdict=verdict.model_dump(),
        model_used=evaluation_service.model_used,
    )
    db.add(record)
    await db.flush()

    # Snapshot de calidad: combina los scores del LLM con el análisis estático
    # (ast, sin ejecutar) para construir la progresión en /progress/code-quality.
    analysis = analyze_code(payload.code)
    db.add(
        CodeQualitySnapshot(
            user_id=current_user.id,
            source="evaluation",
            reference_id=record.id,
            logic_score=verdict.logic_score,
            general_score=verdict.general_score,
            static_score=analysis.static_score,
            metrics=analysis.metrics,
        )
    )
    await db.commit()
    await db.refresh(record)
    return record


@router.post("/feedback")
async def submit_feedback(
    session_id: int,
    message_index: int,
    helpful_rating: int,
    feedback_text: str = "",
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Guarda la valoración de una respuesta del tutor.

    Solo acepta sesiones del usuario autenticado. Una sesión inexistente
    devuelve el mismo 403 que una ajena, para no revelar qué ids existen.
    """
    from app.models.learning import AIFeedback, TutorSession

    own_session_id = await db.scalar(
        select(TutorSession.id).where(
            TutorSession.id == session_id,
            TutorSession.user_id == current_user.id,
        )
    )
    if own_session_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="La sesión del tutor no pertenece al usuario",
        )

    feedback = AIFeedback(
        session_id=session_id,
        message_index=message_index,
        helpful_rating=helpful_rating,
        feedback_text=feedback_text,
    )
    db.add(feedback)
    await db.commit()

    return {"status": "success", "message": "Feedback recorded"}
