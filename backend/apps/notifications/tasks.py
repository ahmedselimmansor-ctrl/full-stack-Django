import logging

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def send_order_confirmation_email(self, order_id: int) -> str | None:
    from apps.orders.models import Order

    order = Order.objects.select_related("user").get(pk=order_id)
    subject = f"Order {order.number} confirmed"
    body = (
        f"Hi {order.user.username},\n\n"
        f"Your order {order.number} for {order.total} has been received "
        f"and is currently '{order.status}'.\n\n"
        f"Items:\n" + "\n".join(f"- {line}" for line in order.item_summary())
    )
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [order.user.email])
    except Exception as exc:
        logger.warning("Order email for %s failed: %s", order.number, exc)
        raise self.retry(exc=exc)
    logger.info("Order confirmation email sent for %s", order.number)
    return f"sent:{order.number}"


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def send_order_status_email(self, order_id: int, old_status: str) -> str | None:
    from apps.orders.models import Order

    order = Order.objects.select_related("user").get(pk=order_id)
    subject = f"Order {order.number} is now {order.status}"
    body = (
        f"Hi {order.user.username},\n\n"
        f"Your order {order.number} status changed: {old_status} -> {order.status}."
    )
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [order.user.email])
    except Exception as exc:
        raise self.retry(exc=exc)
    return f"sent:{order.number}:{order.status}"
