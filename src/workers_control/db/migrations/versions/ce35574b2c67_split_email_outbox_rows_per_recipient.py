"""Split email_outbox rows into one row per recipient

Revision ID: ce35574b2c67
Revises: b7d4e9a2c613
Create Date: 2026-12-19 12:00:00.000000

"""

from typing import Sequence, Union
from uuid import uuid4

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "ce35574b2c67"
down_revision: Union[str, None] = "b7d4e9a2c613"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


email_outbox = sa.table(
    "email_outbox",
    sa.column("id", sa.Uuid()),
    sa.column("created_at", sa.DateTime()),
    sa.column("recipient", sa.String()),
    sa.column("sender", sa.String()),
    sa.column("subject", sa.String()),
    sa.column("html", sa.Text()),
    sa.column("sent_at", sa.DateTime()),
    sa.column("retry_count", sa.Integer()),
    sa.column("last_error", sa.Text()),
)


def upgrade() -> None:
    connection = op.get_bind()
    rows = (
        connection.execute(
            sa.select(email_outbox).where(email_outbox.c.recipient.contains(","))
        )
        .mappings()
        .all()
    )
    for row in rows:
        first_recipient, *other_recipients = row["recipient"].split(",")
        connection.execute(
            email_outbox.update()
            .where(email_outbox.c.id == row["id"])
            .values(recipient=first_recipient)
        )
        connection.execute(
            email_outbox.insert(),
            [
                dict(row, id=uuid4(), recipient=recipient)
                for recipient in other_recipients
            ],
        )


def downgrade() -> None:
    # The previous code splits recipient at commas, so it can send split rows too.
    pass
