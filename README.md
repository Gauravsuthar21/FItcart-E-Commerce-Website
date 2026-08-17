# FitCart — Premium Gym E-Commerce Website

**"Push Your Limits"**

A complete, production-style gym e-commerce platform with a customer storefront and a full admin dashboard with real-time MySQL-backed analytics.

## Features

**Customer**
- JWT authentication (register/login/logout), password hashing, change/forgot password, profile management
- Product catalog: search, category/brand/price/rating/stock filters, sorting, pagination
- Product detail pages with image gallery, reviews & ratings
- Cart (add/update/remove/clear, stock validation), Wishlist (add/remove/move to cart)
- Multi-address book with default address
- Checkout with Cash on Delivery / demo "Online Payment" (no real payment gateway)
- Order history, order details, order cancellation with automatic stock restock
- Product reviews (1–5 stars, one review per user per product)
- Contact form + FAQ page

**Admin**
- Dashboard with live MySQL-driven analytics: total users/products/orders/revenue, pending orders, low stock
- Chart.js visualizations: daily sales, monthly sales, best-selling products, revenue by category, new users, orders by status
- Full CRUD: Products (with image upload), Categories
- User management: view, edit, block/unblock, role management
- Order management: view, search, filter, update status (auto-restocks on cancellation)
- Review moderation (delete)
- Inventory view: low stock / out of stock
- Contact message inbox (mark read / delete)

## Tech Stack

- **Backend:** Python 3, FastAPI, Uvicorn, SQLAlchemy, MySQL (PyMySQL), Pydantic, python-jose (JWT), Passlib/bcrypt
- **Frontend:** HTML5, CSS3 (custom premium dark theme), Vanilla JavaScript, Jinja2, Chart.js, Font Awesome
- Fonts: Space Grotesk (headings) + Inter (body)

Swagger docs available at **`/docs`**.

## Folder Structure

```
FitCart/
├── app/
│   ├── main.py            # FastAPI app, routers, error handlers
│   ├── config.py          # env-based settings
│   ├── database.py        # SQLAlchemy engine/session
│   ├── models/             # SQLAlchemy models
│   ├── schemas/            # Pydantic schemas
│   ├── routers/             # API + page routers
│   ├── services/            # helper business logic
│   ├── dependencies/        # auth dependencies
│   └── utils/                # security, uploads
├── frontend/
│   ├── templates/            # Jinja2 templates (auth, shop, cart, orders, profile, admin)
│   └── static/                # css, js, images
├── database/
│   ├── schema.sql             # reference schema
│   └── seed.py                 # demo data seeder
├── uploads/products/            # uploaded product images
├── .env.example
├── requirements.txt
├── README.md
└── run.py
```

## Setup (Windows)

### 1. Install MySQL & create the database
Make sure MySQL Server is running, then create the database (or let it auto-create — see below):
```sql
CREATE DATABASE fitcart;
```

### 2. Clone / extract the project, then set up a virtual environment
```
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies
```
pip install -r requirements.txt
```

### 4. Configure environment variables
```
copy .env.example .env
```
Edit `.env` and set your MySQL credentials and a strong `SECRET_KEY`.

### 5. Seed the database
This creates all tables automatically (via SQLAlchemy) and inserts demo data:
```
python database/seed.py
```

### 6. Run the app
```
python run.py
```

Visit:
- Storefront: http://localhost:8000
- Admin panel: http://localhost:8000/admin
- API docs (Swagger): http://localhost:8000/docs

## macOS / Linux setup
```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python database/seed.py
python run.py
```

## Demo Credentials

| Role     | Email                 | Password    |
|----------|------------------------|-------------|
| Admin    | admin@fitcart.com      | Admin@123   |
| Customer | customer@fitcart.com   | Customer@123|

## Troubleshooting

- **`Access denied for user` / DB connection errors** — double check `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST`, `MYSQL_PORT` in `.env`, and that MySQL is running.
- **`Unknown database 'fitcart'`** — create it manually: `CREATE DATABASE fitcart;` (or the app/seed script needs the DB to already exist, since SQLAlchemy only creates tables, not the schema itself).
- **`ModuleNotFoundError`** — make sure your virtual environment is activated and `pip install -r requirements.txt` completed without errors.
- **Charts empty on admin dashboard** — run `python database/seed.py` to populate demo orders; analytics are 100% derived from real MySQL data, not hardcoded.
- **Port already in use** — change the port in `run.py`, e.g. `uvicorn.run("app.main:app", port=8001)`.
- **Images not loading** — the `uploads/products` folder is created automatically on first run; ensure the app has write permission to it.

## Notes

- No real payment gateway is integrated (Cash on Delivery / demo "Online Payment" only), per project scope.
- No coupon/discount system, per project scope.
- All passwords are hashed with bcrypt; JWT secrets and DB credentials are loaded from `.env` and never hardcoded.
