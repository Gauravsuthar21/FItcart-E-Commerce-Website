-- FitCart Database Schema (reference only; tables are auto-created by SQLAlchemy on app startup)
CREATE DATABASE IF NOT EXISTS fitcart CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE fitcart;

-- The application (SQLAlchemy models in app/models/) will create all tables
-- automatically the first time it runs (Base.metadata.create_all).
-- This file is kept for reference / manual inspection of the intended schema:
--
-- roles(id, name)
-- users(id, full_name, email, phone, hashed_password, role_id, is_active, created_at, updated_at)
-- categories(id, name, slug, description, created_at)
-- products(id, name, description, price, category_id, brand, stock, rating, rating_count, is_active, created_at, updated_at)
-- product_images(id, product_id, image_path, is_primary, created_at)
-- cart(id, user_id, created_at)
-- cart_items(id, cart_id, product_id, quantity, created_at)
-- wishlist(id, user_id, created_at)
-- wishlist_items(id, wishlist_id, product_id, created_at)
-- addresses(id, user_id, full_name, phone, line1, city, state, pincode, is_default, created_at)
-- orders(id, user_id, total_amount, full_name, phone, address_line, city, state, pincode, payment_method, status, created_at, updated_at)
-- order_items(id, order_id, product_id, product_name, unit_price, quantity)
-- reviews(id, product_id, user_id, rating, comment, created_at, updated_at)
-- contact_messages(id, name, email, subject, message, is_read, created_at)
