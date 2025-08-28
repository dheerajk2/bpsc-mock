"""add FK attempt_answers.selected_option_id -> options.id

Revision ID: 217ff9b129e9
Revises: 
Create Date: 2025-08-28 19:14:07.169740

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
#revision: str = '217ff9b129e9'
revision = "217ff9b129e9"
down_revision = "0a139cb7efd8"

#down_revision: Union[str, Sequence[str], None] = ''
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
