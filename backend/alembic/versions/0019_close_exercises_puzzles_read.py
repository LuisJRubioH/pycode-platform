"""close public read of exercises and puzzles

Revision ID: 0019
Revises: 0018
Create Date: 2026-12-24

La migración 0004 dio a `exercises` y `puzzles` una política de lectura
`USING (true)` para todos los roles. Con ella, la API REST de Supabase deja leer
con la anon key justo lo que FastAPI oculta: `exercises.hidden_tests`,
`answer_key` y `solution_code`, y `puzzles.correct_output`.

Se eliminan esas dos políticas y se retiran los privilegios de `anon` y
`authenticated` sobre las dos tablas. RLS sigue activado: sin políticas deniega
todo a quien no sea propietario ni tenga BYPASSRLS.

Al backend no le afecta: conecta como `postgres`, propietario y con BYPASSRLS, y
ninguna de las dos tablas tiene FORCE. El frontend no consulta Supabase.

No toca columnas ni datos. No-op fuera de PostgreSQL (los tests usan SQLite).
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0019"
down_revision: Union[str, None] = "0018"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


TABLES = ["exercises", "puzzles"]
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

    op.execute("SET LOCAL lock_timeout = '10s'")
    for t in TABLES:
        op.execute(f'DROP POLICY IF EXISTS "{t}_public_read" ON "{t}"')
        for role in API_ROLES:
            _execute_if_role_exists(role, f'REVOKE ALL ON "{t}" FROM {role}')


def downgrade() -> None:
    """Vuelve a exponer las respuestas de ejercicios y puzzles a la anon key."""
    if op.get_bind().dialect.name != "postgresql":
        return

    op.execute("SET LOCAL lock_timeout = '10s'")
    for t in reversed(TABLES):
        for role in API_ROLES:
            _execute_if_role_exists(role, f'GRANT {PRIVILEGES} ON "{t}" TO {role}')
        # Idéntica a la de 0004.
        op.execute(f'CREATE POLICY "{t}_public_read" ON "{t}" FOR SELECT USING (true)')
