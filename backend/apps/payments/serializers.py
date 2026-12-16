from rest_framework import serializers

from apps.orders.models import Order


class PaymentIntentRequestSerializer(serializers.Serializer):
    order_number = serializers.CharField(max_length=32)


class PaymentIntentResponseSerializer(serializers.Serializer):
    client_secret = serializers.CharField(allow_blank=True)
    publishable_key = serializers.CharField(allow_blank=True)
    order_number = serializers.CharField()
