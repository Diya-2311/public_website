from django.urls import path
from . import views

app_name = 'paymentapp'

urlpatterns = [
    path('', views.payment_list, name='payment_list'),
    path('<str:transaction_id>/', views.payment_detail, name='payment_detail'),
]
