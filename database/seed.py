"""
FitCart seed script.
Run with: python database/seed.py

Creates ONLY what's needed to get the store running:
- Roles (admin, customer)
- Admin account:  admin@fitcart.com / Admin@123
- Categories
- Products (with category images)

Does NOT create any dummy customers, dummy orders, or dummy reviews.
Your admin dashboard analytics will start at zero and grow only from
real signups, real orders, and real reviews placed through the site.

Safe to re-run any time — it only adds what's missing, never duplicates.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import Base, engine, SessionLocal
from app.models.user import User, Role
from app.models.product import Category, Product, ProductImage
from app.models.cart import Cart
from app.models.wishlist import Wishlist
from app.services.slugify import slugify
from app.utils.security import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()

print("Seeding FitCart database (real-data mode: no dummy customers/orders/reviews)...")

# ---------- Roles ----------
roles = {}
for name in ["admin", "customer"]:
    role = db.query(Role).filter(Role.name == name).first()
    if not role:
        role = Role(name=name)
        db.add(role)
        db.commit()
        db.refresh(role)
    roles[name] = role

# ---------- Admin account ----------
def get_or_create_user(full_name, email, password, role, phone="9999999999"):
    user = db.query(User).filter(User.email == email).first()
    if user:
        return user
    user = User(
        full_name=full_name, email=email, phone=phone,
        hashed_password=hash_password(password), role_id=role.id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    db.add(Cart(user_id=user.id))
    db.add(Wishlist(user_id=user.id))
    db.commit()
    return user

admin = get_or_create_user("FitCart Admin", "admin@fitcart.com", "Admin@123", roles["admin"])

# ---------- Categories ----------
category_names = [
    ("Protein & Supplements", "High quality whey, creatine and mass gainers"),
    ("Gym Equipment", "Dumbbells, benches, racks and more"),
    ("Workout Clothes", "Performance apparel for training"),
    ("Shoes", "Training and running shoes"),
    ("Accessories", "Gloves, belts, straps and gear"),
    ("Yoga & Fitness", "Mats, blocks and recovery tools"),
    ("Shakers & Bottles", "Shakers, bottles and hydration gear"),
]
categories = {}
for name, desc in category_names:
    cat = db.query(Category).filter(Category.name == name).first()
    if not cat:
        cat = Category(name=name, slug=slugify(name), description=desc)
        db.add(cat)
        db.commit()
        db.refresh(cat)
    categories[name] = cat

# ---------- Products ----------
PRODUCTS = [
    ("Whey Gold Protein 2kg", "Protein & Supplements", "FitCart Nutrition", 2499, 40, "Chocolate flavor, 24g protein per serving"),
    ("Micronized Creatine Monohydrate 500g", "Protein & Supplements", "FitCart Nutrition", 899, 60, "Pure creatine for strength and power"),
    ("Mass Gainer 3kg", "Protein & Supplements", "BulkUp", 1999, 25, "High calorie gainer for lean bulking"),
    ("BCAA Energy 300g", "Protein & Supplements", "FitCart Nutrition", 1199, 35, "Intra-workout amino acid support"),
    ("Adjustable Dumbbell Set 20kg", "Gym Equipment", "IronCore", 4999, 15, "Pair of adjustable dumbbells, 2-20kg"),
    ("Foldable Weight Bench", "Gym Equipment", "IronCore", 6999, 10, "Multi-position foldable bench"),
    ("Olympic Barbell 7ft", "Gym Equipment", "SteelForce", 8999, 8, "700lb rated Olympic barbell"),
    ("Resistance Bands Set (5pc)", "Gym Equipment", "FlexFit", 799, 80, "Progressive resistance bands"),
    ("Power Rack Cage", "Gym Equipment", "SteelForce", 24999, 4, "Heavy duty squat rack cage"),
    ("Men's Performance Tee", "Workout Clothes", "FitCart Wear", 699, 100, "Breathable moisture-wicking tee"),
    ("Women's Seamless Leggings", "Workout Clothes", "FlexFit", 1299, 90, "High-waist seamless training leggings"),
    ("Men's Training Shorts", "Workout Clothes", "FitCart Wear", 899, 70, "Lightweight training shorts"),
    ("Compression Long Sleeve", "Workout Clothes", "FlexFit", 1099, 60, "Compression fit for muscle support"),
    ("Men's Training Shoes", "Shoes", "StrideMax", 3499, 45, "Stable cross-training shoe"),
    ("Women's Running Shoes", "Shoes", "StrideMax", 3799, 40, "Cushioned lightweight running shoe"),
    ("Weightlifting Shoes", "Shoes", "IronCore", 5499, 20, "Elevated heel for squats and lifts"),
    ("Leather Weightlifting Belt", "Accessories", "IronCore", 1599, 50, "4-inch support belt"),
    ("Wrist Wraps (Pair)", "Accessories", "IronCore", 499, 100, "Heavy duty wrist support"),
    ("Gym Gloves with Wrist Support", "Accessories", "FlexFit", 699, 80, "Padded palm training gloves"),
    ("Lifting Straps", "Accessories", "IronCore", 399, 90, "Cotton lifting straps"),
    ("Premium Yoga Mat 6mm", "Yoga & Fitness", "ZenFit", 1499, 55, "Non-slip extra thick yoga mat"),
    ("Yoga Block Set (2pc)", "Yoga & Fitness", "ZenFit", 599, 65, "High density foam blocks"),
    ("Foam Roller", "Yoga & Fitness", "ZenFit", 999, 45, "Muscle recovery foam roller"),
    ("Resistance Loop Bands", "Yoga & Fitness", "FlexFit", 549, 75, "Set of 5 loop bands"),
    ("Stainless Steel Shaker 700ml", "Shakers & Bottles", "FitCart Gear", 399, 120, "Leak-proof protein shaker"),
    ("Insulated Water Bottle 1L", "Shakers & Bottles", "FitCart Gear", 799, 90, "Keeps water cold for 24 hours"),
    ("Gallon Water Jug 2L", "Shakers & Bottles", "FitCart Gear", 599, 70, "Motivational time-marked jug"),
    ("Smart Shaker with Storage", "Shakers & Bottles", "FitCart Gear", 649, 60, "Shaker with supplement storage compartment"),
]

CATEGORY_IMAGES = {
    "Protein & Supplements": "/static/images/categories/supplements.svg",
    "Gym Equipment": "/static/images/categories/equipment.svg",
    "Workout Clothes": "/static/images/categories/apparel.svg",
    "Shoes": "/static/images/categories/shoes.svg",
    "Accessories": "/static/images/categories/accessories.svg",
    "Yoga & Fitness": "/static/images/categories/yoga.svg",
    "Shakers & Bottles": "/static/images/categories/shakers.svg",
}

products = []
for name, cat_name, brand, price, stock, desc in PRODUCTS:
    p = db.query(Product).filter(Product.name == name).first()
    image_path = CATEGORY_IMAGES.get(cat_name, "/static/images/placeholder.svg")
    if not p:
        p = Product(
            name=name, description=desc, price=price, category_id=categories[cat_name].id,
            brand=brand, stock=stock, is_active=True,
        )
        db.add(p)
        db.commit()
        db.refresh(p)
        db.add(ProductImage(product_id=p.id, image_path=image_path, is_primary=True))
        db.commit()
    else:
        # backfill/fix image for products seeded before this update, but never
        # overwrite a real photo you've already uploaded/downloaded
        existing_img = db.query(ProductImage).filter(ProductImage.product_id == p.id).first()
        if not existing_img:
            db.add(ProductImage(product_id=p.id, image_path=image_path, is_primary=True))
            db.commit()
        elif existing_img.image_path == "/static/images/placeholder.svg":
            existing_img.image_path = image_path
            db.commit()
    products.append(p)

print("=" * 60)
print("Seed complete! (real-data mode)")
print(f"Categories: {len(categories)} | Products: {len(products)}")
print("No dummy customers, orders, or reviews were created.")
print("Admin dashboard analytics will populate as real users register,")
print("place orders, and leave reviews.")
print("-" * 60)
print("Admin login: admin@fitcart.com / Admin@123")
print("=" * 60)

db.close()
