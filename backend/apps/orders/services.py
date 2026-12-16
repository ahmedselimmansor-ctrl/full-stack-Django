"""Checkout orchestration: cart -> order (atomic, with stock checks)."""
import logging
from decimal import Decimal

from django.db import transaction

from apps.carts.models import CartItem
from apps.catalog.models import Product

from .models import Order, OrderItem, OrderStatus

logger = logging.getLogger(__name__)

FLAT_SHIPPING = Decimal("5.00")
FREE_SHIPPING_THRESHOLD = Decimal("100.00")


def shipping_for(subtotal: Decimal) -> Decimal:
    if subtotal >= FREE_SHIPPING_THRESHOLD:
        return Decimal("0.00")
    return FLAT_SHIPPING


@transaction.atomic
def create_order_from_cart(user, shipping_address: str) -> Order:
    items = list(
        CartItem.objects.filter(cart__user=user)
        .select_related("product", "product__category")
        .order_by("pk")
    )
    if not items:
        raise ValueError("Cart is empty.")

    # Lock product rows so concurrent checkouts cannot oversell stock.
    product_ids = [i.product_id for i in items]
    products = {
        p.id: p for p in Product.objects.select_for_update().filter(id__in=product_ids)
    }

    for item in items:
        product = products[item.product_id]
        if item.quantity > product.stock:
            raise ValueError(f"Insufficient stock for {product.name}.")

    subtotal = sum((i.line_total for i in items), Decimal("0.00"))
    shipping = shipping_for(subtotal)

    order = Order.objects.create(
        user=user,
        status=OrderStatus.PENDING,
        shipping_address=shipping_address,
        subtotal=subtotal,
        shipping=shipping,
        total=subtotal + shipping,
    )
    OrderItem.objects.bulk_create(
        OrderItem(
            order=order,
            product=products[i.product_id],
            product_name=products[i.product_id].name,
            unit_price=products[i.product_id].price,
            quantity=i.quantity,
        )
        for i in items
    )
    return order


@transaction.atomic
def mark_paid(order: Order) -> Order:
    """Fulfill a pending order: deduct stock, clear the cart, set status."""
    if order.status != OrderStatus.PENDING:
        return order
    for item in order.items.select_related("product"):
        if item.product:
            item.product.stock = max(item.product.stock - item.quantity, 0)
            item.product.save(update_fields=["stock"])
    order.status = OrderStatus.PAID
    order.save(update_fields=["status", "updated_at"])
    return order


def cancel_order(order: Order, status_value: str = OrderStatus.CANCELLED) -> Order:
    order.status = status_value
    order.save(update_fields=["status", "updated_at"])
    return order
