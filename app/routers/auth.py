from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, Role
from app.models.cart import Cart
from app.models.wishlist import Wishlist
from app.schemas.user import UserRegister, UserLogin, Token, UserOut, ChangePassword, ResetPassword
from app.utils.security import hash_password, verify_password, create_access_token
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/api/auth", tags=["Auth"])


def _user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        phone=user.phone,
        is_active=user.is_active,
        role=user.role.name,
        created_at=user.created_at,
    )


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, response: Response, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    customer_role = db.query(Role).filter(Role.name == "customer").first()
    if not customer_role:
        customer_role = Role(name="customer")
        db.add(customer_role)
        db.commit()
        db.refresh(customer_role)

    user = User(
        full_name=payload.full_name,
        email=payload.email,
        phone=payload.phone,
        hashed_password=hash_password(payload.password),
        role_id=customer_role.id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    db.add(Cart(user_id=user.id))
    db.add(Wishlist(user_id=user.id))
    db.commit()

    token = create_access_token({"sub": str(user.id)})
    response.set_cookie("access_token", token, httponly=True, max_age=60 * 60 * 24, samesite="lax")
    return Token(access_token=token, user=_user_out(user))


@router.post("/login", response_model=Token)
def login(payload: UserLogin, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Your account has been blocked")
    if user.role.name == "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin accounts must log in from the admin login page.",
        )

    token = create_access_token({"sub": str(user.id)})
    response.set_cookie("access_token", token, httponly=True, max_age=60 * 60 * 24, samesite="lax")
    return Token(access_token=token, user=_user_out(user))


@router.post("/admin-login", response_model=Token)
def admin_login(payload: UserLogin, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Your account has been blocked")
    if user.role.name != "admin":
        raise HTTPException(
            status_code=403,
            detail="This login is for admin accounts only. Please use the customer login page.",
        )

    token = create_access_token({"sub": str(user.id)})
    response.set_cookie("access_token", token, httponly=True, max_age=60 * 60 * 24, samesite="lax")
    return Token(access_token=token, user=_user_out(user))


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Logged out"}


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return _user_out(current_user)


@router.post("/change-password")
def change_password(
    payload: ChangePassword,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Old password is incorrect")
    current_user.hashed_password = hash_password(payload.new_password)
    db.commit()
    return {"message": "Password changed successfully"}


@router.post("/forgot-password")
def forgot_password(payload: ResetPassword, db: Session = Depends(get_db)):
    """Simple reset endpoint (no email server). Resets password directly
    since this project has no SMTP/payment integrations."""
    user = db.query(User).filter(User.email == payload.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="No account found with this email")
    user.hashed_password = hash_password(payload.new_password)
    db.commit()
    return {"message": "Password reset successfully. You can now login."}
