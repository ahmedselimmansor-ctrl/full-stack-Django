from django.urls import path

from .views import OrderCancelView, OrderDetailView, OrderListCreateView

urlpatterns = [
    path("", OrderListCreateView.as_view(), name="orders"),
    path("<str:number>/", OrderDetailView.as_view(), name="order-detail"),
    path("<str:number>/cancel/", OrderCancelView.as_view(), name="order-cancel"),
]
