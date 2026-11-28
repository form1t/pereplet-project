import uuid
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, Cookie, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from database import Base, engine, get_db, User, Session as SessionModel, Listing
import schemas

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

app = FastAPI(title="Переплёт — книжная лавка")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080", "http://127.0.0.1:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


Base.metadata.create_all(bind=engine)


def get_current_user(session_id: str = Cookie(None, alias="session_id"), db: Session = Depends(get_db)):
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if session is None:
        raise HTTPException(status_code=401, detail="Не авторизован")
    if session.expires_at < datetime.utcnow():
        db.delete(session)
        db.commit()
        raise HTTPException(status_code=401, detail="Сессия истекла")
    return db.query(User).filter(User.id == session.user_id).first()


@app.post("/auth/register", response_model=schemas.UserOut, status_code=201)
def register(data: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email уже занят")
    user = User(name=data.name, email=data.email, password_hash=pwd_context.hash(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=schemas.UserOut)
def login(data: schemas.UserLogin, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if user is None or not pwd_context.verify(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    session = SessionModel(
        id=uuid.uuid4().hex,
        user_id=user.id,
        expires_at=datetime.utcnow() + timedelta(hours=24),
    )
    db.add(session)
    db.commit()
    response.set_cookie("session_id", session.id, httponly=True, samesite="lax", max_age=86400)
    return user


@app.post("/auth/logout")
def logout(response: Response, session_id: str = Cookie(None, alias="session_id"), db: Session = Depends(get_db)):
    db.query(SessionModel).filter(SessionModel.id == session_id).delete()
    db.commit()
    response.delete_cookie("session_id")
    return {"detail": "Вы вышли"}


@app.get("/auth/me", response_model=schemas.UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@app.get("/listings/", response_model=list[schemas.ListingOut])
def get_listings(category: str = None, city: str = None, q: str = None, db: Session = Depends(get_db)):
    query = db.query(Listing)
    if category:
        query = query.filter(Listing.category == category)
    if city:
        query = query.filter(Listing.city == city)
    if q:
        query = query.filter(Listing.title.ilike("%" + q + "%"))
    return query.all()


@app.get("/listings/my", response_model=list[schemas.ListingOut])
def get_my_listings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Listing).filter(Listing.owner_id == user.id).all()


@app.get("/listings/{listing_id}", response_model=schemas.ListingOut)
def get_listing(listing_id: int, db: Session = Depends(get_db)):
    listing = db.get(Listing, listing_id)
    if not listing:
        raise HTTPException(404, "Книга не найдена")
    return listing


@app.post("/listings/", response_model=schemas.ListingOut, status_code=201)
def create_listing(data: schemas.ListingCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    listing = Listing(**data.dict(), owner_id=user.id)
    db.add(listing)
    db.commit()
    return listing


@app.put("/listings/{listing_id}", response_model=schemas.ListingOut)
def update_listing(listing_id: int, data: schemas.ListingUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    listing = db.get(Listing, listing_id)
    if not listing:
        raise HTTPException(404, "Книга не найдена")
    if listing.owner_id != user.id and user.role != "admin":
        raise HTTPException(403, "Нет доступа")
    for key, value in data.dict().items():
        setattr(listing, key, value)
    db.commit()
    return listing


@app.patch("/listings/{listing_id}/sold", response_model=schemas.ListingOut)
def toggle_sold(listing_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    listing = db.get(Listing, listing_id)
    if not listing:
        raise HTTPException(404, "Книга не найдена")
    if listing.owner_id != user.id and user.role != "admin":
        raise HTTPException(403, "Нет доступа")
    listing.is_sold = not listing.is_sold
    db.commit()
    return listing


@app.delete("/listings/{listing_id}", status_code=204)
def delete_listing(listing_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    listing = db.get(Listing, listing_id)
    if not listing:
        raise HTTPException(404, "Книга не найдена")
    if listing.owner_id != user.id and user.role != "admin":
        raise HTTPException(403, "Нет доступа")
    db.delete(listing)
    db.commit()


app.mount(
    "/",
    StaticFiles(directory=str(Path(__file__).parent / "frontend"), html=True),
    name="frontend",
)
