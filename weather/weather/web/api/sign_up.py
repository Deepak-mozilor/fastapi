from fastapi import APIRouter, Depends
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from weather.db.dependencies import get_db_session
from weather.db.models.user_model import User


class UserLogin(BaseModel):
    email: EmailStr
    username: str
    password: str


router = APIRouter()


@router.post("/signup")
async def sign_up(user: UserLogin, db: AsyncSession = Depends(get_db_session)):

    new_entry = User(
        email=user.email,
        username=user.username,
        hashed_password=hashed(user.password),
    )

    db.add(new_entry)
    await db.commit()
    await db.refresh(new_entry)

    return {"message": "User created successfully", "user_id": new_entry.id}


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hashed(password: str):
    return pwd_context.hash(password)
