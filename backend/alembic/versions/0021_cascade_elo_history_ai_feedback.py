"""cascade on delete for elo_history and ai_feedback

Revision ID: 0021
Revises: 0020
Create Date: 2026-12-24

Completa 0003. Borrar una cuenta fallaba (error 500) porque tres claves de
segundo nivel seguían sin `ON DELETE CASCADE`:

- elo_history.user_profile_id -> user_profiles
- elo_history.attempt_id -> puzzle_attempts
- ai_feedback.session_id -> tutor_sessions

`users` arrastra perfil, intentos y sesiones, pero esas filas no se podían
borrar mientras tuvieran hijas. Las claves hacia `lessons`, `exercises` y
`puzzles` no cambian: borrar contenido no debe borrar historial de alumnos.

En PostgreSQL son DROP y ADD CONSTRAINT: no se tocan columnas ni datos, y ADD
valida las filas existentes. En SQLite, que no puede alterar claves, el modo
batch recrea la tabla copiando filas e índices; `naming_convention` da nombre a
las claves de 0001, que allí no lo tienen. A diferencia de 0003 no es no-op en
SQLite, para que los tests puedan comprobar la cascada.
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0021"
down_revision: Union[str, None] = "0020"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Nombres que PostgreSQL asignó a las claves de 0001.
NAMING_CONVENTION = {"fk": "%(table_name)s_%(column_0_name)s_fkey"}
# tabla -> [(columna, tabla referenciada)]
FOREIGN_KEYS = {
    "elo_history": [
        ("user_profile_id", "user_profiles"),
        ("attempt_id", "puzzle_attempts"),
    ],
    "ai_feedback": [("session_id", "tutor_sessions")],
}


def _recreate_foreign_keys(ondelete: Union[str, None]) -> None:
    if op.get_bind().dialect.name == "postgresql":
        op.execute("SET LOCAL lock_timeout = '10s'")
    for table, keys in FOREIGN_KEYS.items():
        with op.batch_alter_table(
            table, naming_convention=NAMING_CONVENTION
        ) as batch_op:
            for column, referred in keys:
                name = f"{table}_{column}_fkey"
                batch_op.drop_constraint(name, type_="foreignkey")
                batch_op.create_foreign_key(
                    name, referred, [column], ["id"], ondelete=ondelete
                )


def upgrade() -> None:
    _recreate_foreign_keys("CASCADE")


def downgrade() -> None:
    _recreate_foreign_keys(None)
