# CodeAlpha E-commerce Store

A beginner-friendly Django e-commerce demo with product listings/details, registration/login, session-based cart, checkout/order processing, order history, and Django admin product management.

## Requirements
- Python 3.10+
- pip
- VS Code (recommended)

## Run on Windows
```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/

## Add products
1. Visit http://127.0.0.1:8000/admin/
2. Log in with the superuser account.
3. Select Products > Add Product.
4. Enter name, description, price, stock. Image URL is optional.
5. Save, then visit the home page.

## Test the required features
1. Register a normal user.
2. Open a product and add it to cart.
3. Change quantity or remove an item in the cart.
4. Log in (if not already logged in), complete checkout with a name, phone, and address.
5. Open My Orders to see the placed order.
6. In admin, update order status if needed.

## Important
Checkout is a demonstration order flow only. No real payment gateway is connected and no payment is collected. Do not deploy this demo publicly with DEBUG=True or the sample SECRET_KEY. Before production, configure environment-based secrets, HTTPS, secure cookies, proper hosting, and a real payment provider if required.

## GitHub repository name
CodeAlpha_EcommerceStore
