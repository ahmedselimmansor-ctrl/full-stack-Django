from rest_framework import serializers

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    line_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ("id", "product", "product_name", "unit_price", "quantity", "line_total")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            "id",
            "number",
            "status",
            "shipping_address",
            "subtotal",
            "shipping",
            "total",
            "stripe_payment_intent_id",
            "items",
            "created_at",
        )
        read_only_fields = ("id", "number", "status", "subtotal", "shipping", "total", "stripe_payment_intent_id")


class CheckoutSerializer(serializers.Serializer):
    shipping_address = serializers.CharField(min_length=10, max_length=1000)
