import pytest

pytestmark = pytest.mark.django_db


def test_add_to_cart(auth_client, product):
    resp = auth_client.post(
        "/api/cart/items/", {"product_id": product.id, "quantity": 2}
    )
    assert resp.status_code == 200
    assert resp.data["item_count"] == 2
    assert resp.data["subtotal"] == "2598.00"


def test_update_quantity_to_zero_removes(auth_client, product):
    auth_client.post("/api/cart/items/", {"product_id": product.id, "quantity": 1})
    resp = auth_client.post("/api/cart/items/", {"product_id": product.id, "quantity": 0})
    assert resp.data["item_count"] == 0


def test_cart_requires_auth(api_client):
    resp = api_client.get("/api/cart/")
    assert resp.status_code == 401


def test_checkout_creates_pending_order(auth_client, cart_with_item, user):
    resp = auth_client.post(
        "/api/orders/", {"shipping_address": "12 Main Street, Springfield"}
    )
    assert resp.status_code == 201
    assert resp.data["status"] == "pending"
    assert resp.data["subtotal"] == "2598.00"
    assert resp.data["shipping"] == "0.00"  # free over 100


def test_checkout_empty_cart_fails(auth_client):
    resp = auth_client.post(
        "/api/orders/", {"shipping_address": "12 Main Street, Springfield"}
    )
    assert resp.status_code == 400


def test_checkout_insufficient_stock(auth_client, product):
    auth_client.post("/api/cart/items/", {"product_id": product.id, "quantity": 99})
    product.stock = 1
    product.save(update_fields=["stock"])
    resp = auth_client.post(
        "/api/orders/", {"shipping_address": "12 Main Street, Springfield"}
    )
    assert resp.status_code == 400
    assert "Insufficient stock" in resp.data["detail"]


def test_order_list_scoped_to_user(auth_client, user, django_user_model):
    other = django_user_model.objects.create_user(
        username="bob", email="bob@example.com", password="x"
    )
    from apps.orders.models import Order

    Order.objects.create(
        user=other, shipping_address="x", subtotal=1, total=1
    )
    resp = auth_client.get("/api/orders/")
    assert resp.data["count"] == 0


def test_mark_paid_deducts_stock_and_sets_paid(user, product):
    from apps.orders.models import Order, OrderItem, OrderStatus
    from apps.orders.services import create_order_from_cart, mark_paid
    from apps.carts.models import Cart, CartItem

    cart, _ = Cart.objects.get_or_create(user=user)
    CartItem.objects.create(cart=cart, product=product, quantity=3)
    order = create_order_from_cart(user, "12 Main Street, Springfield")
    assert order.status == OrderStatus.PENDING

    mark_paid(order)
    assert order.status == OrderStatus.PAID
    product.refresh_from_db()
    assert product.stock == 7


def test_cancel_pending_order(auth_client, cart_with_item, user):
    auth_client.post("/api/orders/", {"shipping_address": "12 Main Street, Springfield"})
    number = auth_client.get("/api/orders/").data["results"][0]["number"]
    resp = auth_client.post(f"/api/orders/{number}/cancel/")
    assert resp.status_code == 200
    assert resp.data["status"] == "cancelled"
