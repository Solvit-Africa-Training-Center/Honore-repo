from django.shortcuts import render, redirect
from .models import Category, Product, CartItem, Order, OrderItem
from .forms import ProductForm, CheckoutForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, F
from django.utils import timezone
from datetime import timedelta
from django.db.models.functions import TruncDate
# Create your views here.
def home_view(request):
    category = Category.objects.all()
    products = Product.objects.all()
    querry = request.GET.get('q')
    if querry:
        products = Product.objects.filter(name__icontains=querry)
    context = {'category':category, 'products':products, 'querry':querry}
    return render(request, 'storeApp/home.html', context) 

@login_required
def seller_dashboard(request):
    if not request.user.is_seller:
        return redirect("home")
    seller_products = Product.objects.filter(seller=request.user)

    seller_orders = Order.objects.filter(orderitem__product__seller=request.user).distinct().order_by('-created_at')

    total_revenue = sum(
        item.product.price * item.quantity
        for order in seller_orders
        for item in order.orderitem_set.filter(product__seller=request.user)
    )
    my_customers = seller_orders.values("customer").distinct().count()

    
    last_7_days = timezone.now() - timedelta(days=7)
    daily_data = (
        seller_orders
        .filter(created_at__gte=last_7_days)
        .annotate(day=TruncDate('created_at'))
        .values('day')
        .annotate(order_count=Count('id'))
        .order_by('day')
    )

    
    dates = []
    order_counts = []
    revenues = []

    for entry in daily_data:
        day = entry['day']
        dates.append(day.strftime('%Y-%m-%d'))
        order_counts.append(entry['order_count'])

        day_orders = seller_orders.filter(created_at__date=day)
        day_revenue = sum(
            item.product.price * item.quantity
            for order in day_orders
            for item in order.orderitem_set.filter(product__seller=request.user)
        )
        revenues.append(float(day_revenue or 0))

    top_products = (
        OrderItem.objects.filter(product__seller=request.user)
        .values("product__name")
        .annotate(total_sold=Sum("quantity"))
        .order_by("-total_sold")[:5]
    )

    product_names = [p["product__name"] for p in top_products]
    product_quantities = [p["total_sold"] for p in top_products]

    context = {
        "seller_products": seller_products,
        "seller_orders": seller_orders,
        "total_revenue": total_revenue,
        "my_customers": my_customers,
        "dates": dates,
        "order_counts": order_counts,
        "revenues": revenues,
        "product_names": product_names,
        "product_quantities": product_quantities,
    }

    return render(request, "storeApp/seller_dashboard.html", context)


@login_required
def my_products(request):
    if not request.user.is_seller:
        return redirect("home")
    products = Product.objects.filter(seller=request.user)
    context = {'products':products}
    return render(request, "storeApp/my_products.html", context)


@login_required
def add_product(request):
    if not request.user.is_seller:
        return redirect("home")
    
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            return redirect("my_products")
    else:
        form = ProductForm()
    context = {"form":form} 
    return render(request, "storeApp/add_product.html", context)



@login_required
def update_product(request, pk):
    if not request.user.is_seller:
        return redirect("home")
    
    product = Product.objects.get(id=pk)
    form = ProductForm(instance=product)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product deleted successfully.")
            return redirect("my_products")
    
    else:
        form = ProductForm(instance=product)
    context = {'form':form}
    return render(request, "storeApp/update_product.html", context)


@login_required
def delete_product(request, pk):
    if not request.user.is_seller:
        return redirect("home")
    
    product = Product.objects.get(id=pk, seller=request.user)
    product.delete()
    messages.success(request, "Product deleted successfully.")
    return redirect("my_products")

def product_detail(request, product_id):
    product = Product.objects.get(id=product_id)
    context = {'product':product}
    return render(request, "storeApp/product_detail.html", context)

@login_required
def add_to_cart(request, product_id):
    product = Product.objects.get(id=product_id)
    

    cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product, defaults={'quantity': 1})
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect("cart")

@login_required
def cart_view(request):
    items = CartItem.objects.filter(user=request.user)
    total = sum(item.total() for item in items)
    context = {'items':items, 'total':total}
    return render(request, "storeApp/cart.html", context)

@login_required
def remove_from_cart(request, item_id):
    item = CartItem.objects.get(id=item_id)
    item.delete()
    return redirect("cart")
    

@login_required
def checkout(request):
    cart_items = CartItem.objects.filter(user=request.user)
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            address = form.cleaned_data['address']
            phone = form.cleaned_data['phone']
            order = Order.objects.create(customer=request.user, phone=phone, address=address)
            for item in cart_items:
                if item.product is not None:
                    OrderItem.objects.create(order=order, product=item.product, quantity=item.quantity)
                item.delete()
            messages.success(request, "Order placed successfully.")
            return redirect("my_orders")
    else:
        form = CheckoutForm()
    context = {"cart_items": cart_items, "form": form}
    return render(request, "storeApp/checkout.html", context)

@login_required
def my_orders(request):
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    order_totals = {}
    for order in orders:
        total = sum(
            item.product.price * item.quantity
            for item in order.orderitem_set.all()
        )
        order_totals[order.id] = total
    context = {"orders":orders, "order_totals":order_totals}
    return render(request, "storeApp/my_orders.html", context)

@login_required
def seller_orders(request):
    orders = Order.objects.filter(orderitem__product__seller=request.user).distinct().order_by('-created_at')
    order_totals = {}
    for order in orders:
        total = sum(
            item.product.price * item.quantity
            for item in order.orderitem_set.all()
        )
        order_totals[order.id] = total
    context = {"orders":orders, "order_totals":order_totals}
    return render(request, "storeApp/seller_orders.html", context)