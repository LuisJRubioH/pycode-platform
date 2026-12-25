"""ruta de estudio activa del usuario

Revision ID: 0023
Revises: 0022
Create Date: 2026-12-25

Agrega `user_profiles.active_route`, nula por defecto (usuario sin ruta
elegida). Las rutas se definen en codigo (`app/core/rutas.py`), por eso no hay
tabla nueva ni CHECK.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0023"
down_revision: Union[str, None] = "0022"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _limitar_espera_de_bloqueo() -> None:
    # Si otra transaccion retiene la tabla, fallar pronto en vez de dejar en
    # cola detras del ALTER a todas las consultas de user_profiles.
    if op.get_bind().dialect.name == "postgresql":
        op.execute("SET LOCAL lock_timeout = '10s'")


def upgrade() -> None:
    _limitar_espera_de_bloqueo()
    with op.batch_alter_table("user_profiles") as batch_op:
        batch_op.add_column(
            sa.Column("active_route", sa.String(length=50), nullable=True)
        )


def downgrade() -> None:
    _limitar_espera_de_bloqueo()
    with op.batch_alter_table("user_profiles") as batch_op:
        batch_op.drop_column("active_route")
