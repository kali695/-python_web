# Shop Outfit Website

A modern Flask-based fashion storefront for **Shop Outfit** with a real backend:
- Home page with hero and featured products
- Shop page with category filters
- Product detail pages
- About and Contact pages
- SQLite database backend (products + saved contact messages)
- Simple admin inbox at `/admin/messages`
- Shopping cart with working **Add to Cart** and **Remove** buttons

## Run locally

```bash
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Backend details

- The app auto-creates the SQLite DB (`shop_outfit.db`) on startup.
- Default products are seeded only once when the product table is empty.
- Contact form submissions are stored in `contact_message` table and visible at `/admin/messages`.

- Cart is session-backed and reflects added/removed items immediately.
