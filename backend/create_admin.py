
from getpass import getpass

from app.core.database import SessionLocal
from app.models.user import User
from app.utils.security import hash_password


db = SessionLocal()

try:
    print("FoodLoop Admin Account Creation")

    full_name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()

    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if not full_name or not email:
        raise ValueError("Name and email cannot be empty")

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters")

    if password != confirm_password:
        raise ValueError("Passwords do not match")

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise ValueError("An account with this email already exists")

    admin = User(
        full_name=full_name,
        email=email,
        password_hash=hash_password(password),
        role="admin",
        is_active=True
    )

    db.add(admin)
    db.commit()

    print("\nAdmin account created successfully!")
    print("Email:", email)
    print("Role: admin")

except Exception as error:
    db.rollback()
    print("\nError:", error)

finally:
    db.close()
