from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Role, User
from app.security import get_password_hash


def seed_data():
    db: Session = SessionLocal()
    try:
        if db.query(Role).count() == 0:
            admin_role = Role(name="Admin", description="Administrator")
            user_role = Role(name="User", description="Regular user")
            db.add_all([admin_role, user_role])
            db.commit()
            db.refresh(admin_role)
            db.refresh(user_role)
        else:
            admin_role = db.query(Role).filter(Role.name == "Admin").first()
            user_role = db.query(Role).filter(Role.name == "User").first()

        if db.query(User).filter(User.username == "admin").first() is None:
            admin_user = User(
                username="admin",
                email="admin@example.com",
                password_hash=get_password_hash("admin123"),
                role_id=admin_role.id,
            )
            db.add(admin_user)
        if db.query(User).filter(User.username == "user").first() is None:
            regular_user = User(
                username="user",
                email="user@example.com",
                password_hash=get_password_hash("user123"),
                role_id=user_role.id,
            )
            db.add(regular_user)
        db.commit()
    finally:
        db.close()
