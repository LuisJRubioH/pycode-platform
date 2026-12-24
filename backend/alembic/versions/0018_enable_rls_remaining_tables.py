"""enable RLS on the remaining public tables

Revision ID: 0018
Revises: 0017
Create Date: 2026-12-24

Activa Row Level Security en las 8 tablas de `public` que seguían sin ella.
En Supabase, `anon` y `authenticated` tienen privilegios completos sobre las
tablas de `public`, así que sin RLS la API REST (PostgREST) las deja leer y
modificar a cualquiera que tenga la anon key.

Además se retiran todos los privilegios de esos dos roles sobre las 8 tablas,
porque RLS no cubre TRUNCATE. Los roles son propios de Supabase: en un Postgres
que no los tenga (docker-compose, CI) se omite ese paso.

**Sin políticas, a propósito**: RLS sin políticas deniega todo a `anon` y
`authenticated`. El frontend no consulta Supabase (todo pasa por FastAPI), así
que ningún acceso legítimo necesita una política.

**Sin FORCE, a propósito**: el backend y Alembic conectan como `postgres`,
propietario de las tablas y con BYPASSRLS, y por eso no les afecta. Con FORCE,
un propietario sin BYPASSRLS perdería el acceso, incluido el de Alembic a
`alembic_version` y el del flujo de recuperación de contraseña, que ocurre sin
sesión (ver 0017). Si algún día el backend pasa a un rol que no sea propietario
ni tenga BYPASSRLS, hay que crear antes políticas para ese rol.

No toca columnas ni datos. No-op fuera de PostgreSQL (los tests usan SQLite).
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0018"
down_revision: Union[str, None] = "0017"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


TABLES = [
    "coding_challenges",
    "elo_history",
    "ai_feedback",
    "certificates",
    "capstones",
    "datasets",
    "password_reset_tokens",
    "alembic_version",
]
API_ROLES = ["anon", "authenticated"]
PRIVILEGES = "SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER"


def _execute_if_role_exists(role: str, statement: str) -> None:
    """La comprobación va dentro del SQL para que sirva también en modo offline."""
    op.execute(
        f"DO $$ BEGIN "
        f"IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '{role}') THEN "
        f"{statement}; "
        f"END IF; END $$"
    )


def upgrade() -> None:
    if op.get_bind().dialect.name != "postgresql":
        return

    # ALTER TABLE pide un bloqueo exclusivo: si otra transacción retiene la
    # tabla, mejor fallar (y revertir entero) que dejar la app en espera.
    op.execute("SET LOCAL lock_timeout = '10s'")
    for t in TABLES:
        op.execute(f'ALTER TABLE "{t}" ENABLE ROW LEVEL SECURITY')
        for role in API_ROLES:
            _execute_if_role_exists(role, f'REVOKE ALL ON "{t}" FROM {role}')


def downgrade() -> None:
    """Vuelve a dejar las 8 tablas expuestas a `anon` y `authenticated`."""
    if op.get_bind().dialect.name != "postgresql":
        return

    op.execute("SET LOCAL lock_timeout = '10s'")
    for t in reversed(TABLES):
        for role in API_ROLES:
            _execute_if_role_exists(role, f'GRANT {PRIVILEGES} ON "{t}" TO {role}')
        op.execute(f'ALTER TABLE "{t}" DISABLE ROW LEVEL SECURITY')
