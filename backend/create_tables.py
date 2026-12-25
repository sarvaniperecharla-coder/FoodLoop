

from app.core.database import Base, engine

# Import all models so SQLAlchemy registers their tables
from app.models.user import User
from app.models.donation import Donation
from app.models.ngo import NGO
from app.models.volunteer import Volunteer
from app.models.pickup import Pickup


def create_tables():
    print("Creating FoodLoop database tables...")

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")


if __name__ == "__main__":
    create_tables()
