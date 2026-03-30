from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from jose import jwt
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from weather.db.dependencies import get_db_session
from weather.db.models.user_model import User

SECRET_KEY = "dsjufhewufhcousdhnf38ey23uhd"
ALGORITHM = "HS256"


class UserLogin(BaseModel):
    email: EmailStr
    password: str


router = APIRouter()


@router.post("/login")
async def send_login(user: UserLogin, db: AsyncSession = Depends(get_db_session)):
    db_user = await authenticate_user(db, user.email, user.password)

    if not db_user:
        return {"error": "Invalid credentials"}

    token = create_token({"user_id": db_user.id})

    return {"access_token": token}


async def authenticate_user(db: AsyncSession, email: str, password: str):

    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user.is_active:
        return None
    
    if not user:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    return user


def create_token(data):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=30)

    to_encode.update({"exp": expire})

    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)
