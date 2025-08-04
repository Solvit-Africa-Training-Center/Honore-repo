from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_inbox, name='chat_inbox'),
    path('<int:order_id>/', views.chat_inbox, name='chat_inbox_order'),
]
