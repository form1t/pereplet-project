from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Float, DateTime, Boolean
from sqlalchemy.orm import sessionmaker, declarative_base, relationship
from datetime import datetime

engine = create_engine("sqlite:///./pereplet.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db          
    finally:
        db.close()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key = True, autoincrement = True)
    name = Column(String, nullable = False)
    email = Column(String, unique = True, nullable = False)
    password_hash = Column(String, nullable = False)
    role = Column(String, default = "user", nullable = False)
    created_at = Column(DateTime, default = datetime.now)

    sessions = relationship("Session", back_populates = "user", cascade = "all, delete-orphan")
    listings = relationship("Listing", back_populates = "owner", cascade = "all, delete-orphan")


class Session(Base):
    __tablename__ = "sessions"

    id = Column(String, primary_key = True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable = False)
    expires_at = Column(DateTime, nullable = False)

    user = relationship("User", back_populates = "sessions")


class Listing(Base):
    __tablename__ = "listings"

    id = Column(Integer, primary_key = True, autoincrement = True)
    title = Column(String, nullable = False)
    description = Column(String, nullable = True)
    price = Column(Float, nullable = False)
    category = Column(String, nullable = False)
    city = Column(String, nullable = False)
    image_url = Column(String, nullable = True)
    is_sold = Column(Boolean, nullable = False, default = False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable = False)
    created_at = Column(DateTime, default = datetime.now)

    owner = relationship("User", back_populates = "listings")

    @property
    def owner_name(self):
        return self.owner.name
    
    @property
    def owner_email(self):
        return self.owner.email
