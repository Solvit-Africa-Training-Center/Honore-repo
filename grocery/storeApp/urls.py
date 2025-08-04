from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    
    path('seller_dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('add_product/', views.add_product, name='add_product'),
    path('my_products/', views.my_products, name='my_products'),
    path('seller_orders/', views.seller_orders, name='seller_orders'),
    path('update_product/<int:pk>/', views.update_product, name='update_product'),
    path('delete_product/<int:pk>/', views.delete_product, name='delete_product'),
    path('product_detail/<int:product_id>/', views.product_detail, name='product_detail'),
    path('cart_add/<int:product_id>/', views.add_to_cart, name='cart_add'),
    path('cart_remove/<int:item_id>/', views.remove_from_cart, name='cart_remove'),
    path('cart/', views.cart_view, name='cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('my_orders/', views.my_orders, name='my_orders'),
]
