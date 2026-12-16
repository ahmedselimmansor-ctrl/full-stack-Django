import pytest

pytestmark = pytest.mark.django_db


@pytest.fixture
def pending_order(user, cart_with_item):
    from apps.orders.models import Order
    from apps.orders.services import create_order_from_cart

    return create_order_from_cart(user, "12 Main Street, Springfield")


def test_payment_disabled_marks_paid(auth_client, pending_order, settings):
    settings.STRIPE_SECRET_KEY = ""
    resp = auth_client.post(
        "/api/payments/intent/", {"order_number": pending_order.number}
    )
    assert resp.status_code == 200
    assert resp.data["status"] == "paid"
    pending_order.refresh_from_db()
    assert pending_order.status == "paid"


def test_payment_intent_not_payable(auth_client, pending_order):
    from apps.orders.models import OrderStatus

    pending_order.status = OrderStatus.PAID
    pending_order.save()
    resp = auth_client.post(
        "/api/payments/intent/", {"order_number": pending_order.number}
    )
    assert resp.status_code == 400


def test_webhook_requires_signature(api_client):
    resp = api_client.post("/api/payments/webhook/stripe/", data=b"{}", content_type="application/json")
    assert resp.status_code == 400


def test_webhook_invalid_signature(api_client, settings):
    settings.STRIPE_SECRET_KEY = "sk_test_dummy"
    settings.STRIPE_WEBHOOK_SECRET = "whsec_dummy"
    resp = api_client.post(
        "/api/payments/webhook/stripe/",
        data=b"{}",
        content_type="application/json",
        HTTP_STRIPE_SIGNATURE="bad",
    )
    assert resp.status_code == 400
