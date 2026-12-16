import logging

from celery import shared_task

from .models import Order, OrderStatus

logger = logging.getLogger(__name__)


@shared_task
def expire_stale_orders() -> str:
    """Cancel pending orders older than STALE_AFTER_MINUTES."""
    from django.db.models import F
    from django.utils import timezone

    cutoff = timezone.now() - timezone.timedelta(minutes=Order.STALE_AFTER_MINUTES)
    stale = Order.objects.filter(status=OrderStatus.PENDING, created_at__lt=cutoff)
    count = 0
    for order in stale:
        order.status = OrderStatus.EXPIRED
        order.save(update_fields=["status", "updated_at"])
        count += 1
    logger.info("Expired %s stale orders", count)
    return f"expired:{count}"
