"""
FitCart — Attach real product images via URL.

HOW TO USE:
1. Find a product photo online (Google Images -> right click -> "Copy image address").
   Make sure the URL ends with the actual image (usually .jpg/.png/.webp).
2. Paste that URL next to the matching product name in the IMAGE_URLS dict below.
   (Product names must match exactly what's in seed.py / your database.)
3. Run:  python database/download_images.py
4. Refresh your site — each product will now show its real photo instead of the
   placeholder/category icon.

You can run this script again anytime you add more URLs — it only replaces the
image for products you've listed, and leaves everything else untouched.
"""
import os
import sys
import requests
from urllib.parse import urlparse, parse_qs

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.product import Product, ProductImage
from app.config import settings

# ----------------------------------------------------------------------
# STEP 1: Paste product name -> image URL pairs here.
# Only products listed here will be updated; everything else stays as-is.
# ----------------------------------------------------------------------
IMAGE_URLS = {
    "Whey Gold Protein 2kg": "PASTE_IMAGE_URL_HERE",  # example: right-click the real product photo -> "Open image in new tab" -> copy that URL
    "Micronized Creatine Monohydrate 500g": "PASTE_IMAGE_URL_HERE",
    "Mass Gainer 3kg": "PASTE_IMAGE_URL_HERE",
    "BCAA Energy 300g": "PASTE_IMAGE_URL_HERE",
    "Adjustable Dumbbell Set 20kg": "PASTE_IMAGE_URL_HERE",
    "Foldable Weight Bench": "PASTE_IMAGE_URL_HERE",
    "Olympic Barbell 7ft": "PASTE_IMAGE_URL_HERE",
    "Resistance Bands Set (5pc)": "PASTE_IMAGE_URL_HERE",
    "Power Rack Cage": "PASTE_IMAGE_URL_HERE",
    "Men's Performance Tee": "PASTE_IMAGE_URL_HERE",
    "Women's Seamless Leggings": "PASTE_IMAGE_URL_HERE",
    "Men's Training Shorts": "PASTE_IMAGE_URL_HERE",
    "Compression Long Sleeve": "PASTE_IMAGE_URL_HERE",
    "Men's Training Shoes": "PASTE_IMAGE_URL_HERE",
    "Women's Running Shoes": "PASTE_IMAGE_URL_HERE",
    "Weightlifting Shoes": "PASTE_IMAGE_URL_HERE",
    "Leather Weightlifting Belt": "PASTE_IMAGE_URL_HERE",
    "Wrist Wraps (Pair)": "PASTE_IMAGE_URL_HERE",
    "Gym Gloves with Wrist Support": "PASTE_IMAGE_URL_HERE",
    "Lifting Straps": "PASTE_IMAGE_URL_HERE",
    "Premium Yoga Mat 6mm": "PASTE_IMAGE_URL_HERE",
    "Yoga Block Set (2pc)": "PASTE_IMAGE_URL_HERE",
    "Foam Roller": "PASTE_IMAGE_URL_HERE",
    "Resistance Loop Bands": "PASTE_IMAGE_URL_HERE",
    "Stainless Steel Shaker 700ml": "PASTE_IMAGE_URL_HERE",
    "Insulated Water Bottle 1L": "PASTE_IMAGE_URL_HERE",
    "Gallon Water Jug 2L": "PASTE_IMAGE_URL_HERE",
    "Smart Shaker with Storage": "PASTE_IMAGE_URL_HERE",
}
# ----------------------------------------------------------------------

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) FitCartImageDownloader/1.0"}


def resolve_real_image_url(url: str) -> str:
    """If someone pastes a Google Images 'imgres' viewer link by mistake,
    extract the actual image URL from its imgurl= query parameter."""
    parsed = urlparse(url)
    if "google." in parsed.netloc and parsed.path == "/imgres":
        qs = parse_qs(parsed.query)
        real = qs.get("imgurl")
        if real:
            return real[0]
    return url


def guess_extension(url: str, content_type: str) -> str:
    for ext in [".jpg", ".jpeg", ".png", ".webp", ".gif"]:
        if url.lower().split("?")[0].endswith(ext):
            return ext
    if "png" in content_type:
        return ".png"
    if "webp" in content_type:
        return ".webp"
    if "gif" in content_type:
        return ".gif"
    return ".jpg"


def main():
    db = SessionLocal()
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    updated, skipped, failed = 0, 0, 0

    for product_name, url in IMAGE_URLS.items():
        if not url or url == "PASTE_IMAGE_URL_HERE":
            skipped += 1
            continue

        product = db.query(Product).filter(Product.name == product_name).first()
        if not product:
            print(f"[SKIP] Product not found in database: {product_name}")
            skipped += 1
            continue

        real_url = resolve_real_image_url(url)
        if real_url != url:
            print(f"[INFO] Detected Google Images link, extracted real image URL for: {product_name}")

        try:
            resp = requests.get(real_url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            content_type = resp.headers.get("Content-Type", "")
            if "image" not in content_type:
                print(f"[FAIL] {product_name}: URL did not return an image (got {content_type or 'unknown type'}). "
                      f"Make sure you copied the direct image link, not a webpage link.")
                failed += 1
                continue
            ext = guess_extension(real_url, content_type)

            safe_name = "".join(c for c in product_name if c.isalnum() or c in (" ", "_")).strip()
            safe_name = safe_name.replace(" ", "_").lower()
            filename = f"{safe_name}{ext}"
            filepath = os.path.join(settings.UPLOAD_DIR, filename)

            with open(filepath, "wb") as f:
                f.write(resp.content)

            web_path = f"/uploads/products/{filename}"

            # remove old images for this product, add the new real one as primary
            db.query(ProductImage).filter(ProductImage.product_id == product.id).delete()
            db.add(ProductImage(product_id=product.id, image_path=web_path, is_primary=True))
            db.commit()

            print(f"[OK]   {product_name} -> {web_path}")
            updated += 1

        except Exception as e:
            print(f"[FAIL] {product_name}: {e}")
            failed += 1

    db.close()
    print("=" * 60)
    print(f"Updated: {updated} | Skipped (no URL / not found): {skipped} | Failed: {failed}")
    print("=" * 60)


if __name__ == "__main__":
    main()
