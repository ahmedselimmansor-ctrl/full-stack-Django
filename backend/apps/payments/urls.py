from django.urls import path

from .views import PaymentIntentView, stripe_webhook

urlpatterns = [
    path("intent/", PaymentIntentView.as_view(), name="payment-intent"),
    path("webhook/stripe/", stripe_webhook, name="stripe-webhook"),
]
