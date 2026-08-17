"""
FitCart — Remove dummy/demo data that was created by the old seed script.

This deletes:
- Demo customer accounts (customer@fitcart.com, customer1@fitcart.com ... customer8@fitcart.com)
- All orders placed by those demo accounts
- All reviews written by those demo accounts

It does NOT touch:
- Your admin account
- Categories or products
- Any real customer accounts, real orders, or real reviews

Run with:  python database/clean_dummy_data.py

You only need to run this ONCE, right after upgrading to the new seed.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.user import User
from app.models.order import Order, OrderItem
from app.models.review import Review
from app.models.cart import Cart, CartItem
from app.models.wishlist import Wishlist, WishlistItem
from app.models.address import Address
from app.models.product import Product

DEMO_EMAILS = ["customer@fitcart.com"] + [f"customer{i}@fitcart.com" for i in range(1, 9)]

db = SessionLocal()

demo_users = db.query(User).filter(User.email.in_(DEMO_EMAILS)).all()

if not demo_users:
    print("No dummy demo accounts found. Nothing to clean — you're already good.")
    db.close()
    sys.exit(0)

print(f"Found {len(demo_users)} dummy demo account(s). Removing their data...")

demo_user_ids = [u.id for u in demo_users]

# Remove reviews by demo users, then recalculate product ratings
reviews = db.query(Review).filter(Review.user_id.in_(demo_user_ids)).all()
affected_product_ids = {r.product_id for r in reviews}
for r in reviews:
    db.delete(r)
db.commit()

for pid in affected_product_ids:
    product = db.query(Product).filter(Product.id == pid).first()
    if product:
        remaining = db.query(Review).filter(Review.product_id == pid).all()
        if remaining:
            product.rating = round(sum(rv.rating for rv in remaining) / len(remaining), 2)
            product.rating_count = len(remaining)
        else:
            product.rating = 0
            product.rating_count = 0
db.commit()
print(f"Removed {len(reviews)} dummy review(s).")

# Remove orders by demo users (order items cascade automatically)
orders = db.query(Order).filter(Order.user_id.in_(demo_user_ids)).all()
order_count = len(orders)
for o in orders:
    db.delete(o)
db.commit()
print(f"Removed {order_count} dummy order(s).")

# Remove carts/wishlists/addresses tied to demo users
for model in [CartItem, WishlistItem]:
    pass  # cascades handled via cart/wishlist deletion below

carts = db.query(Cart).filter(Cart.user_id.in_(demo_user_ids)).all()
for c in carts:
    db.delete(c)

wishlists = db.query(Wishlist).filter(Wishlist.user_id.in_(demo_user_ids)).all()
for w in wishlists:
    db.delete(w)

addresses = db.query(Address).filter(Address.user_id.in_(demo_user_ids)).all()
for a in addresses:
    db.delete(a)

db.commit()

# Finally remove the demo user accounts themselves
for u in demo_users:
    db.delete(u)
db.commit()
print(f"Removed {len(demo_users)} dummy customer account(s).")

db.close()

print("=" * 60)
print("Cleanup complete. Your database now only has real data:")
print("- Admin account")
print("- Categories & products")
print("- Any real customers/orders/reviews you've created since going live")
print("=" * 60)
