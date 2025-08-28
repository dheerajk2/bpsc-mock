from sqlalchemy.orm import declarative_base
Base = declarative_base()

# import models so Base.metadata is populated for Alembic
from app.models import user,  subject, topic, question # noqa: F401
