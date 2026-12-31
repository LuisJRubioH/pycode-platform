"""seccion de la leccion en la que se muestra cada practica

Revision ID: 0026
Revises: 0025
Create Date: 2026-12-31

Agrega `exercises.section_anchor`, nula por defecto: sin ella la practica sigue
al final de la leccion, como hasta ahora. El seed la llena al arrancar.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0026"
down_revision: Union[str, None] = "0025"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _limitar_espera_de_bloqueo() -> None:
    # Si otra transaccion retiene la tabla, fallar pronto en vez de dejar en
    # cola detras del ALTER a todas las consultas de exercises.
    if op.get_bind().dialect.name == "postgresql":
        op.execute("SET LOCAL lock_timeout = '10s'")


def upgrade() -> None:
    _limitar_espera_de_bloqueo()
    op.add_column(
        "exercises", sa.Column("section_anchor", sa.String(length=200), nullable=True)
    )


def downgrade() -> None:
    _limitar_espera_de_bloqueo()
    with op.batch_alter_table("exercises") as batch_op:
        batch_op.drop_column("section_anchor")
