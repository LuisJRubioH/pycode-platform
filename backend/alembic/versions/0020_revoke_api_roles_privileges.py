"""revoke anon/authenticated privileges on tables and sequences

Revision ID: 0020
Revises: 0019
Create Date: 2026-12-24

Completa 0018 y 0019: retira los privilegios de `anon` y `authenticated` sobre
las 13 tablas de `public` que aún los tenían y sobre todas las secuencias. Las
tablas tienen RLS, pero RLS no cubre TRUNCATE. También elimina
`lessons_public_read`, la última política `USING (true)`: el frontend no
consulta Supabase.

Además cambia los privilegios por defecto para que las tablas y secuencias
futuras no nazcan abiertas a esos roles. `ALTER DEFAULT PRIVILEGES` sin
`FOR ROLE` solo afecta a lo que cree el rol que ejecuta la migración (`postgres`
en Supabase, el mismo que usa Alembic). Los que tiene `supabase_admin` no se
pueden cambiar desde `postgres`. Una tabla nueva sigue necesitando su propio
`ENABLE ROW LEVEL SECURITY`.

OJO con las funciones: PostgreSQL concede EXECUTE a PUBLIC de forma global, y un
REVOKE limitado a un esquema no lo anula. Una función nueva en `public` sigue
siendo ejecutable por `anon` salvo que su migración haga
`REVOKE EXECUTE ON FUNCTION ... FROM PUBLIC`.

No toca columnas ni datos. Las políticas `*_own` se conservan. No-op fuera de
PostgreSQL (los tests usan SQLite).
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0020"
down_revision: Union[str, None] = "0019"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


TABLES = [
    "users",
    "user_profiles",
    "user_progress",
    "refresh_tokens",
    "code_submissions",
    "code_evaluations",
    "code_quality_snapshots",
    "tutor_sessions",
    "puzzle_attempts",
    "elo_ratings",
    "challenge_completions",
    "capstone_submissions",
    "lessons",
]
API_ROLES = ["anon", "authenticated"]
DEFAULT_PRIVILEGES = "ALTER DEFAULT PRIVILEGES IN SCHEMA public"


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

    op.execute("SET LOCAL lock_timeout = '10s'")
    op.execute('DROP POLICY IF EXISTS "lessons_public_read" ON "lessons"')
    for role in API_ROLES:
        for t in TABLES:
            _execute_if_role_exists(role, f'REVOKE ALL ON "{t}" FROM {role}')
        _execute_if_role_exists(
            role, f"{DEFAULT_PRIVILEGES} REVOKE ALL ON TABLES FROM {role}"
        )
        _execute_if_role_exists(
            role, f"REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM {role}"
        )
        _execute_if_role_exists(
            role, f"{DEFAULT_PRIVILEGES} REVOKE ALL ON SEQUENCES FROM {role}"
        )
        _execute_if_role_exists(
            role, f"{DEFAULT_PRIVILEGES} REVOKE EXECUTE ON FUNCTIONS FROM {role}"
        )
    op.execute(f"{DEFAULT_PRIVILEGES} REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC")


def downgrade() -> None:
    """Devuelve a `anon` y `authenticated` todos los privilegios que tenían.

    Usa ALL, y no la lista de 0018 y 0019, porque incluye MAINTAIN (Postgres 17)
    y es exactamente lo que había. A PUBLIC no se le devuelve nada: no tenía
    ningún privilegio por defecto propio del esquema.
    """
    if op.get_bind().dialect.name != "postgresql":
        return

    op.execute("SET LOCAL lock_timeout = '10s'")
    for role in API_ROLES:
        _execute_if_role_exists(
            role, f"{DEFAULT_PRIVILEGES} GRANT EXECUTE ON FUNCTIONS TO {role}"
        )
        _execute_if_role_exists(
            role, f"{DEFAULT_PRIVILEGES} GRANT ALL ON SEQUENCES TO {role}"
        )
        _execute_if_role_exists(
            role, f"GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO {role}"
        )
        _execute_if_role_exists(
            role, f"{DEFAULT_PRIVILEGES} GRANT ALL ON TABLES TO {role}"
        )
        for t in TABLES:
            _execute_if_role_exists(role, f'GRANT ALL ON "{t}" TO {role}')
    # Idéntica a la de 0004.
    op.execute(
        'CREATE POLICY "lessons_public_read" ON "lessons" FOR SELECT USING (true)'
    )
