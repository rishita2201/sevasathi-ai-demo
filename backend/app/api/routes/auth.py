from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.core.security import verify_password, create_access_token, hash_password
from app.schemas.profile import LoginRequest, TokenOut, UserOut

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenOut)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token(user.id)
    return TokenOut(access_token=token, user=UserOut.model_validate(user))


@router.post("/demo-login", response_model=TokenOut)
def demo_login(db: Session = Depends(get_db)):
    """One-click 'Launch Demo' entry point - no registration required."""
    user = db.query(User).filter(User.is_demo == True).first()  # noqa: E712
    if not user:
        user = User(full_name="Rishita Kumar", email="demo@sevasathi.ai",
                    hashed_password=hash_password("demo1234"), is_demo=True)
        db.add(user)
        db.commit()
        db.refresh(user)
    token = create_access_token(user.id)
    return TokenOut(access_token=token, user=UserOut.model_validate(user))
