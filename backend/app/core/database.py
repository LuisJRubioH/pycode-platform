"""
Database configuration. Postgres + asyncpg en prod, SQLite solo en dev/test.
"""

import time
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from sqlalchemy import event
from sqlalchemy.exc import DisconnectionError
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool, Pool, QueuePool, StaticPool

from app.core.config import settings

# Reutilizar conexiones evita pagar en cada petición la apertura contra Supabase
# (unos 2 s medidos desde Render). Los topes son bajos a propósito: durante un
# despliegue conviven dos instancias y el modo sesión del pooler de Supabase
# admite 15 conexiones en el plan gratuito (2 x 7 = 14). Se conservan las siete:
# una página lanza hasta siete peticiones a la vez, y las de `max_overflow` se
# cierran al terminar, con lo que la siguiente página las vuelve a pagar.
POOL_ARGS = {
    "pool_size": 7,
    "max_overflow": 0,
    "pool_timeout": 20,
    "pool_recycle": 300,
}
# Supabase puede cerrar una conexión en reposo, así que se comprueba antes de
# reutilizarla. Solo si llevaba un rato quieta: `pool_pre_ping` lo hace siempre
# y son tres viajes de red (medio segundo) por petición.
SEGUNDOS_SIN_COMPROBAR = 30
# Pooler de Supabase en modo transacción: ya reparte las conexiones y no admite
# las sentencias preparadas que asyncpg guarda en una conexión reutilizada.
PUERTO_POOLER_TRANSACCION = 6543


def _normalize_pg_url(db_url: str) -> tuple[str, dict]:
    """Convierte sslmode=require (psycopg) en ssl=require (asyncpg) via connect_args.

    Supabase y otros providers entregan la URL en formato libpq con `?sslmode=require`.
    asyncpg no entiende ese parámetro; usa `ssl` en connect_args.
    """
    if "+asyncpg" not in db_url:
        db_url = db_url.replace("postgresql://", "postgresql+asyncpg://")

    parts = urlsplit(db_url)
    query_pairs = parse_qsl(parts.query, keep_blank_values=True)
    connect_args: dict = {}

    remaining = []
    for key, value in query_pairs:
        if key == "sslmode":
            connect_args["ssl"] = value or "require"
        else:
            remaining.append((key, value))

    new_query = urlencode(remaining)
    cleaned_url = urlunsplit(
        (parts.scheme, parts.netloc, parts.path, new_query, parts.fragment)
    )
    return cleaned_url, connect_args


def _get_engine_args(db_url: str | None = None, environment: str | None = None) -> dict:
    db_url = db_url or settings.DATABASE_URL
    environment = environment or settings.ENVIRONMENT

    if db_url.startswith("sqlite"):
        if environment == "production":
            raise RuntimeError("SQLite no permitido en producción — usar Postgres.")
        if "+aiosqlite" not in db_url:
            db_url = db_url.replace("sqlite://", "sqlite+aiosqlite://")
        return {
            "url": db_url,
            "poolclass": StaticPool,
            "echo": settings.DEBUG,
            "connect_args": {"check_same_thread": False},
        }

    if db_url.startswith("postgresql"):
        cleaned_url, connect_args = _normalize_pg_url(db_url)
        args: dict = {
            "url": cleaned_url,
            "echo": settings.DEBUG,
        }
        if urlsplit(cleaned_url).port == PUERTO_POOLER_TRANSACCION:
            args["poolclass"] = NullPool
        else:
            args.update(POOL_ARGS)
        if connect_args:
            args["connect_args"] = connect_args
        return args

    raise RuntimeError(f"DATABASE_URL no soportado: {db_url[:30]}...")


_engine_args = _get_engine_args()
engine = create_async_engine(**_engine_args)


def comprobar_en_reposo(pool: Pool) -> None:
    """Descarta las conexiones cerradas antes de entregarlas."""

    @event.listens_for(pool, "checkin")
    def anotar(dbapi_connection, record):
        record.info["devuelta"] = time.monotonic()

    @event.listens_for(pool, "checkout")
    def comprobar(dbapi_connection, record, proxy):
        # Si el servidor avisó del cierre, asyncpg ya lo sabe sin preguntar.
        if dbapi_connection.driver_connection.is_closed():
            raise DisconnectionError("conexión cerrada por el servidor")
        devuelta = record.info.get("devuelta")
        if devuelta is None or time.monotonic() - devuelta < SEGUNDOS_SIN_COMPROBAR:
            return
        try:
            dbapi_connection.ping()
        except Exception as exc:
            # El pool descarta la conexión y reintenta con una nueva.
            raise DisconnectionError("conexión cerrada en reposo") from exc


if isinstance(engine.sync_engine.pool, QueuePool):
    comprobar_en_reposo(engine.sync_engine.pool)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

Base = declarative_base()


async def get_db() -> AsyncSession:
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()
