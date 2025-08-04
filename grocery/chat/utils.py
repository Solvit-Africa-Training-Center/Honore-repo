from .models import ChatMessage
from storeApp.models import Order

def get_unread_message_count(user):
    from_customer = ChatMessage.objects.filter(order__customer=user, is_read=False).exclude(sender=user)
    seller_orders = Order.objects.filter(orderitem__product__seller=user).distinct()
    from_seller = ChatMessage.objects.filter(order__in=seller_orders, is_read=False).exclude(sender=user)
    
    return from_customer.count() + from_seller.count()