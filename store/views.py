from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from .forms import RegisterForm, CheckoutForm
from .models import Product, Order, OrderItem

def home(request):
    products = Product.objects.all().order_by("-created_at")
    return render(request, "store/home.html", {"products": products})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "store/product_detail.html", {"product": product})

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your account was created.")
            return redirect("home")
    else:
        form = RegisterForm()
    return render(request, "store/register.html", {"form": form})

def _cart_items(request):
    cart_data = request.session.get("cart", {})
    items, total = [], Decimal("0.00")
    for product_id, quantity in cart_data.items():
        product = Product.objects.filter(pk=product_id).first()
        if product and int(quantity) > 0:
            line_total = product.price * int(quantity)
            items.append({"product": product, "quantity": int(quantity), "line_total": line_total})
            total += line_total
    return items, total

def cart(request):
    items, total = _cart_items(request)
    return render(request, "store/cart.html", {"items": items, "total": total})

def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        cart_data = request.session.get("cart", {})
        current = int(cart_data.get(str(pk), 0))
        if current < product.stock:
            cart_data[str(pk)] = current + 1
            request.session["cart"] = cart_data
            messages.success(request, f"{product.name} added to cart.")
        else:
            messages.error(request, "Requested quantity exceeds available stock.")
    return redirect("cart")

def update_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        try:
            quantity = int(request.POST.get("quantity", "1"))
        except ValueError:
            quantity = 1
        cart_data = request.session.get("cart", {})
        if quantity <= 0:
            cart_data.pop(str(pk), None)
        elif quantity <= product.stock:
            cart_data[str(pk)] = quantity
        else:
            messages.error(request, f"Only {product.stock} items are available.")
        request.session["cart"] = cart_data
    return redirect("cart")

def remove_from_cart(request, pk):
    if request.method == "POST":
        cart_data = request.session.get("cart", {})
        cart_data.pop(str(pk), None)
        request.session["cart"] = cart_data
    return redirect("cart")

@login_required
def checkout(request):
    items, total = _cart_items(request)
    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect("home")
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                # Re-check stock at order time.
                for item in items:
                    product = Product.objects.select_for_update().get(pk=item["product"].pk)
                    if product.stock < item["quantity"]:
                        messages.error(request, f"Not enough stock for {product.name}.")
                        return redirect("cart")
                order = Order.objects.create(
                    user=request.user, full_name=form.cleaned_data["full_name"],
                    phone=form.cleaned_data["phone"], address=form.cleaned_data["address"], total=total
                )
                for item in items:
                    product = Product.objects.get(pk=item["product"].pk)
                    OrderItem.objects.create(order=order, product=product, quantity=item["quantity"], price=product.price)
                    product.stock -= item["quantity"]
                    product.save()
            request.session["cart"] = {}
            messages.success(request, f"Order #{order.pk} placed successfully. Demo checkout; no payment was collected.")
            return redirect("order_history")
    else:
        form = CheckoutForm()
    return render(request, "store/checkout.html", {"form": form, "items": items, "total": total})

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items").order_by("-created_at")
    return render(request, "store/orders.html", {"orders": orders})
