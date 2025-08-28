from alembic import op
import sqlalchemy as sa

# Use the values Alembic gave you when it generated the file
revision = "0303225642c4"
down_revision = "217ff9b129e9"


branch_labels = None
depends_on = None

def upgrade():
    # 1) add new column
    op.add_column("attempt_answers", sa.Column("selected_option", sa.String(length=1), nullable=True))

    # 2) drop old FK (if exists)
    try:
        op.drop_constraint("fk_attempt_answers_selected_option_id", "attempt_answers", type_="foreignkey")
    except Exception:
        pass

    # 3) drop old integer column
    with op.batch_alter_table("attempt_answers") as batch_op:
        batch_op.drop_column("selected_option_id")

def downgrade():
    # add back integer column
    with op.batch_alter_table("attempt_answers") as batch_op:
        batch_op.add_column(sa.Column("selected_option_id", sa.Integer(), nullable=True))

    # drop letter column
    with op.batch_alter_table("attempt_answers") as batch_op:
        batch_op.drop_column("selected_option")
