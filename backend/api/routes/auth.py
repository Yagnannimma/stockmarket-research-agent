from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.schemas.auth import Token, LoginRequest
from backend.schemas.user import UserCreate, UserResponse
from backend.api.dependencies import get_db
from backend.db.crud import get_user_by_email, create_user
from backend.core.security import verify_password, create_access_token

router = APIRouter()


@router.post("/signup", response_model=UserResponse)
async def signup(user_create: UserCreate, db: AsyncSession = Depends(get_db)):
    existing = await get_user_by_email(db, user_create.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    user = await create_user(db, email=user_create.email, password=user_create.password, full_name=user_create.full_name)
    return user


@router.post("/login", response_model=Token)
async def login(credentials: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = await get_user_by_email(db, credentials.email)
    if user is None or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    token = create_access_token(subject=user.email)
    return {"access_token": token, "token_type": "bearer"}
