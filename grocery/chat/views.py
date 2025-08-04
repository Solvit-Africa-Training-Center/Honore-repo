from django.shortcuts import render, get_object_or_404, redirect
from .models import ChatMessage
from storeApp.models import Order
from django.contrib.auth.decorators import login_required
from django.db.models import Q

# Create your views here.
@login_required
def chat_inbox(request, order_id=None):
    user = request.user
    customer_orders = Order.objects.filter(customer=user)
    seller_orders = Order.objects.filter(orderitem__product__seller=user).distinct()
    orders = customer_orders.union(seller_orders)

    selected_order = None
    messages = []

    if order_id:
        selected_order = get_object_or_404(Order, id=order_id)

        is_seller = selected_order.orderitem_set.filter(product__seller=user).exists()
        if selected_order.customer != user and not is_seller:
            return redirect("chat_inbox")
        
        messages = ChatMessage.objects.filter(order=selected_order).order_by("timestamp")
    ChatMessage.objects.filter(order=selected_order, is_read=False).exclude(sender=user).update(is_read=True)
    if request.method == "POST":
        msg = request.POST.get("message")
        if msg.strip():
            ChatMessage.objects.create(order=selected_order, sender=user, message=msg)
            return redirect("chat_inbox_order", order_id=order_id)
    
    context = {"orders":orders, "selected_order":selected_order, "messages":messages}
    return render(request, "chat/inbox.html", context)

# def chat_inbox(request, order_id=None):
#     orders = Order.objects.filter(
#         Q(customer=request.user) | Q(product__seller=request.user)
#     ).distinct().order_by('-created_at')
#     orders = orders.distinct().order_by('-created_at')
#     selected_order = None
#     messages = []

#     if order_id:
#         selected_order = get_object_or_404(Order, id=order_id)
#         if request.user != selected_order.customer and request.user != selected_order.product.seller:
#             return redirect("chat_inbox")
#         ChatMessage.objects.filter(order=selected_order, is_read=False).exclude(sender=request.user).update(is_read=True)
        
#     if request.method == "POST":
#         msg = request.POST.get("message")
#         if msg.strip():
#             ChatMessage.objects.create(sender=request.user, order=selected_order, message=msg)
#         return redirect("chat_inbox_order", order_id=order_id)
#     messages = ChatMessage.objects.filter(order=selected_order).order_by("timestamp")
#     context = {"orders":orders, "selected_order":selected_order, "messages":messages}
#     return render(request, "chat/inbox.html", context)