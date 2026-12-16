import logging

from django.conf import settings

from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications.tasks import send_order_confirmation_email
from apps.orders.models import Order, OrderStatus
from apps.orders.services import mark_paid

from .gateways import create_payment_intent, payments_enabled, verify_webhook
from .serializers import PaymentIntentRequestSerializer

logger = logging.getLogger(__name__)


class PaymentIntentView(APIView):
    """Create (or reuse) a Stripe PaymentIntent for one of the user's orders.

    With payments disabled (no STRIPE_SECRET_KEY) the order is marked paid
    immediately so the end-to-end flow still works in dev/smoke tests.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PaymentIntentRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = Order.objects.filter(
            user=request.user, number=serializer.validated_data["order_number"]
        ).first()
        if order is None:
            return Response({"detail": "Order not found."}, status=404)
        if order.status not in (OrderStatus.PENDING,):
            return Response(
                {"detail": f"Order is not payable (status: {order.status})."}, status=400
            )

        if not payments_enabled():
            mark_paid(order)
            send_order_confirmation_email.delay(order.id)
            return Response(
                {
                    "client_secret": "",
                    "publishable_key": "",
                    "order_number": order.number,
                    "status": order.status,
                }
            )

        try:
            intent = create_payment_intent(order)
        except Exception as exc:
            logger.exception("Stripe PaymentIntent creation failed for %s", order.number)
            return Response({"detail": f"Payment gateway error: {exc}"}, status=502)
        order.stripe_payment_intent_id = intent["payment_intent_id"]
        order.save(update_fields=["stripe_payment_intent_id", "updated_at"])
        return Response(
            {
                "client_secret": intent["client_secret"],
                "publishable_key": settings.STRIPE_PUBLISHABLE_KEY,
                "order_number": order.number,
            }
        )


@csrf_exempt
@require_POST
def stripe_webhook(request):
    """Stripe webhook: on payment_intent.succeeded mark the order paid."""
    from django.http import HttpResponse

    signature = request.headers.get("Stripe-Signature", "")
    if not signature:
        return HttpResponse("Missing signature", status=400)
    try:
        event = verify_webhook(request.body, signature)
    except Exception as exc:
        logger.warning("Stripe webhook verification failed: %s", exc)
        return HttpResponse("Invalid signature", status=400)

    if event["type"] == "payment_intent.succeeded":
        intent = event["data"]["object"]
        order_number = (intent.get("metadata") or {}).get("order_number")
        if order_number:
            order = Order.objects.filter(number=order_number).first()
            if order and order.status == OrderStatus.PENDING:
                mark_paid(order)
                send_order_confirmation_email.delay(order.id)
    return HttpResponse(status=200)
