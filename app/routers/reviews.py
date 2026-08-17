from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.product import Product
from app.models.review import Review
from app.schemas.review import ReviewCreate, ReviewOut
from app.dependencies.auth import get_current_user, get_current_admin

router = APIRouter(tags=["Reviews"])


def _recalc_rating(db: Session, product: Product):
    reviews = db.query(Review).filter(Review.product_id == product.id).all()
    if reviews:
        product.rating = round(sum(r.rating for r in reviews) / len(reviews), 2)
        product.rating_count = len(reviews)
    else:
        product.rating = 0
        product.rating_count = 0


def _review_out(r: Review) -> ReviewOut:
    return ReviewOut(
        id=r.id, product_id=r.product_id, user_id=r.user_id,
        user_name=r.user.full_name if r.user else None,
        rating=r.rating, comment=r.comment, created_at=r.created_at,
    )


@router.get("/api/products/{product_id}/reviews", response_model=list[ReviewOut])
def list_reviews(product_id: int, db: Session = Depends(get_db)):
    reviews = db.query(Review).filter(Review.product_id == product_id).order_by(Review.created_at.desc()).all()
    return [_review_out(r) for r in reviews]


@router.post("/api/products/{product_id}/reviews", response_model=ReviewOut, status_code=201)
def add_review(product_id: int, payload: ReviewCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    existing = db.query(Review).filter(Review.product_id == product_id, Review.user_id == current_user.id).first()
    if existing:
        existing.rating = payload.rating
        existing.comment = payload.comment
        review = existing
    else:
        review = Review(product_id=product_id, user_id=current_user.id, rating=payload.rating, comment=payload.comment)
        db.add(review)

    db.flush()
    _recalc_rating(db, product)
    db.commit()
    db.refresh(review)
    return _review_out(review)


@router.delete("/api/reviews/{review_id}")
def delete_review(review_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    if review.user_id != current_user.id and current_user.role.name != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    product = db.query(Product).filter(Product.id == review.product_id).first()
    db.delete(review)
    db.flush()
    if product:
        _recalc_rating(db, product)
    db.commit()
    return {"message": "Review deleted"}


@router.get("/api/admin/reviews", response_model=list[ReviewOut])
def admin_list_reviews(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    reviews = db.query(Review).order_by(Review.created_at.desc()).all()
    return [_review_out(r) for r in reviews]
