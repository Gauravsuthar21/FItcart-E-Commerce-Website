from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, Role
from app.schemas.user import UserOut, UserAdminUpdate
from app.dependencies.auth import get_current_admin

router = APIRouter(prefix="/api/admin/users", tags=["Admin - Users"])


def _user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id, full_name=user.full_name, email=user.email, phone=user.phone,
        is_active=user.is_active, role=user.role.name, created_at=user.created_at,
    )


@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    return [_user_out(u) for u in db.query(User).order_by(User.created_at.desc()).all()]


@router.put("/{user_id}", response_model=UserOut)
def update_user(user_id: int, payload: UserAdminUpdate, db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if payload.full_name is not None:
        user.full_name = payload.full_name
    if payload.is_active is not None:
        if user.id == admin.id and payload.is_active is False:
            raise HTTPException(status_code=400, detail="You cannot block yourself")
        user.is_active = payload.is_active
    if payload.role is not None:
        role = db.query(Role).filter(Role.name == payload.role).first()
        if not role:
            raise HTTPException(status_code=400, detail="Invalid role")
        if user.id == admin.id and payload.role != "admin":
            raise HTTPException(status_code=400, detail="You cannot remove your own admin role")
        user.role_id = role.id
    db.commit()
    db.refresh(user)
    return _user_out(user)


@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="You cannot delete your own account")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return {"message": "User deleted"}
