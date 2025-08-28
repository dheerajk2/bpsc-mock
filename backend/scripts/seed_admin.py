import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/..")


from passlib.hash import bcrypt
from sqlalchemy.orm import Session

from app.db.session import SessionLocal, engine
from app.db.base import Base
from app.models.user import User, Role

def main():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        email = "admin@bpsc.local"
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            print("Admin already exists.")
            return
        user = User(
            email=email,
            password_hash=bcrypt.hash("ChangeMe123!"),
            role=Role.ADMIN,
            is_active=True,
        )
        db.add(user)
        db.commit()
        print("Seeded admin user:", email, "password: ChangeMe123!")
    finally:
        db.close()

if __name__ == "__main__":
    main()

