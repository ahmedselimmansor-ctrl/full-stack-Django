"""Stripe gateway wrapper. When no secret key is configured the app runs in
"payments disabled" mode: checkout succeeds and orders are marked paid
immediately, which keeps the full flow testable without Stripe credentials."""
import logging
from decimal import Decimal

from django.conf import settings

logger = logging.getLogger(__name__)


def payments_enabled() -> bool:
    return bool(settings.STRIPE_SECRET_KEY)


def _stripe():
    import stripe

    stripe.api_key = settings.STRIPE_SECRET_KEY
    return stripe


def create_payment_intent(order) -> dict:
    """Return {client_secret, payment_intent_id} for a pending order."""
    if not payments_enabled():
        raise RuntimeError("Payments are not configured.")
    stripe = _stripe()
    intent = stripe.PaymentIntent.create(
        amount=int((order.total * Decimal("100")).quantize(Decimal("1"))),
        currency=settings.STRIPE_CURRENCY,
        metadata={"order_number": order.number, "user_id": str(order.user_id)},
        automatic_payment_methods={"enabled": True},
    )
    return {"client_secret": intent.client_secret, "payment_intent_id": intent.id}


def verify_webhook(payload: bytes, signature: str):
    """Validate and parse a Stripe webhook event. Raises on invalid signature."""
    stripe = _stripe()
    return stripe.Webhook.construct_event(
        payload, signature, settings.STRIPE_WEBHOOK_SECRET
    )
