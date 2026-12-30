from app.database import Base, engine
from app.models.user import User
from app.models.memory import Memory

Base.metadata.create_all(bind=engine)
print("Tables are ready")