"""
PyCode Platform - Backend Application

FastAPI backend for the Python learning platform with AI tutor.
"""

import re

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.core.config import settings
from app.api.v1.router import api_router
from app.core.database import engine
from app.core.logging_config import configure_logging
from app.core.observability import init_sentry
from app.core.rate_limit import limiter, rate_limit_exceeded_handler
from app.core.security_headers import SecurityHeadersMiddleware
from app.models import capstone  # noqa: F401
from app.models import certificate  # noqa: F401
from app.models import challenge  # noqa: F401
from app.models import challenge_completion  # noqa: F401
from app.models import code_evaluation  # noqa: F401
from app.models import code_quality  # noqa: F401
from app.models import dataset  # noqa: F401
from app.models import elo_models  # noqa: F401
from app.models import learning  # noqa: F401
from app.models import password_reset  # noqa: F401
from app.models import refresh_token  # noqa: F401
from app.models import user  # noqa: F401
from app.services.capstone_seed import seed_capstones_if_empty
from app.services.dataset_seed import seed_datasets_if_empty
from app.services.challenge_importer import import_external_challenges
from app.services.curated_retos import seed_curated_retos
from app.services.estadistica_retos import seed_estadistica_retos
from app.services.generated_bank import (
    seed_generated_challenges,
    seed_generated_puzzles,
)
from app.services.lesson_seed import seed_lessons_with_exercises
from app.services.logica_retos import seed_logica_retos
from app.services.puzzle_seed import seed_interview_puzzles, seed_puzzles_if_empty
from app.services.referencia_service import obtener_referencia
from app.websockets.code_execution import code_execution_ws
from app.websockets.tutor_chat import tutor_chat_ws

configure_logging()
init_sentry()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    # Un JSON de la referencia mal armado detiene el arranque.
    obtener_referencia()
    # Schema gestionado por Alembic. Aplica `alembic upgrade head` antes del startup.
    from app.core.database import async_session_maker

    async with async_session_maker() as session:
        await seed_puzzles_if_empty(session)
        await seed_interview_puzzles(session)
        await seed_generated_puzzles(session)
        await import_external_challenges(session)
        await seed_generated_challenges(session)
        await seed_curated_retos(session)
        await seed_estadistica_retos(session)
        await seed_logica_retos(session)
        await seed_lessons_with_exercises(session)
        await seed_capstones_if_empty(session)
        await seed_datasets_if_empty(session)
    yield
    # Shutdown
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)


#: Pydantic antepone "Value error, " al texto de un validador propio, y mete en
#: cada error un `input` con el valor que se envió: en /auth/register eso
#: significa devolver la contraseña en claro dentro del 422, que acaba en logs y
#: en cualquier proxy del camino. Este handler limpia las dos cosas y deja
#: `loc` intacto, que es lo que el formulario usa para pintar el mensaje en su
#: campo (la causa del lío: un alumno leyó un error de `username` como si fuera
#: de la contraseña, porque el aviso no decía de qué campo hablaba).
_PREFIJO_PYDANTIC = "Value error, "


@app.exception_handler(RequestValidationError)
async def validacion_sin_eco(request: Request, exc: RequestValidationError):
    detalle = []
    for error in exc.errors():
        mensaje = str(error.get("msg", ""))
        if mensaje.startswith(_PREFIJO_PYDANTIC):
            mensaje = mensaje[len(_PREFIJO_PYDANTIC) :]
        detalle.append(
            {
                "loc": [str(parte) for parte in error.get("loc", [])],
                "msg": mensaje,
                "type": error.get("type", "value_error"),
            }
        )
    return JSONResponse(status_code=422, content={"detail": detalle})


app.add_middleware(SecurityHeadersMiddleware)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Requested-With"],
    max_age=600,
)

# API routes
app.include_router(api_router, prefix="/api/v1")

# WebSocket routes
app.add_api_websocket_route("/ws/code", code_execution_ws)
app.add_api_websocket_route("/ws/tutor", tutor_chat_ws)


@app.get("/")
async def root():
    return {"message": "PyCode Platform"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/health/db")
async def health_check_db():
    """Health check que toca la DB con un `SELECT 1`.

    UptimeRobot debe pinguear ESTE endpoint (no solo `/health`) para mantener
    viva la conexión a Supabase: el free tier pausa el proyecto tras ~7 días
    de inactividad de la base, y `/health` no genera actividad de DB.
    """
    from sqlalchemy import text

    from app.core.database import async_session_maker

    try:
        async with async_session_maker() as session:
            await session.execute(text("SELECT 1"))
        return {"status": "healthy", "db": "up"}
    except Exception:
        return JSONResponse(
            status_code=503, content={"status": "unhealthy", "db": "down"}
        )


#: Cualquier cosa con pinta de credencial que pudiera venir en el mensaje de
#: error del proveedor: el endpoint es publico, asi que no se reenvia tal cual.
_RE_CREDENCIAL = re.compile(r"\b(gsk_|sk-|Bearer\s+)\S+", re.IGNORECASE)


@app.get("/health/llm")
async def health_check_llm(ping: bool = False):
    """Diagnóstico del proveedor LLM (nunca expone la API key).

    Existe porque este fallo es **invisible desde fuera**: si el modelo deja de
    servirse —Groq retiró `llama-3.3-70b-versatile` el 2026-08-16— el tutor
    captura la excepción y devuelve su respuesta de reserva, que se parece
    bastante a una respuesta real. La plataforma estuvo semanas "funcionando"
    con el tutor muerto. `/health` y `/health/db` seguían en verde.

    Sin `?ping=1` solo dice qué hay configurado (barato, apto para monitor).
    Con `?ping=1` hace una llamada mínima al modelo, que es lo único que
    distingue "configurado" de "responde".
    """
    from app.services.llm_provider import StubProvider, get_provider

    base = {"provider": settings.LLM_PROVIDER, "model": settings.LLM_MODEL}

    try:
        provider = get_provider(settings)
    except ValueError as exc:
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "reason": str(exc), **base},
        )

    if isinstance(provider, StubProvider):
        return JSONResponse(
            status_code=503,
            content={
                "status": "degraded",
                "api_key_configured": False,
                "reason": "sin API key: el tutor responde con su texto de reserva",
                **base,
            },
        )

    if not ping:
        return {"status": "configured", "api_key_configured": True, **base}

    try:
        # El presupuesto no es simbolico: los modelos que razonan gastan de aqui
        # antes de escribir nada, y con un tope minusculo devuelven texto vacio
        # aunque la llamada vaya bien.
        muestra = await provider.chat(
            system="Responde unicamente con la palabra ok.",
            user="ok",
            max_tokens=256,
            temperature=0.0,
        )
    except Exception as exc:
        detalle = _RE_CREDENCIAL.sub("[redacted]", f"{type(exc).__name__}: {exc}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "api_key_configured": True,
                "reason": detalle[:400],
                **base,
            },
        )

    # Una respuesta vacia cuenta como fallo: el tutor la trata igual que un
    # error y cae a su texto de reserva, que es el sintoma que perseguimos.
    if not muestra.strip():
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "api_key_configured": True,
                "reason": (
                    "el modelo respondió vacío: el tutor caería a su texto de "
                    "reserva igual que si fallara"
                ),
                **base,
            },
        )

    return {
        "status": "healthy",
        "api_key_configured": True,
        "sample": muestra.strip()[:80],
        **base,
    }
