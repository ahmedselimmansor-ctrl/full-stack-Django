from rest_framework import status
from rest_framework.generics import ListCreateAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications.tasks import send_order_confirmation_email

from .models import Order, OrderStatus
from .serializers import CheckoutSerializer, OrderSerializer
from .services import create_order_from_cart


class OrderListCreateView(ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return (
            Order.objects.filter(user=self.request.user)
            .prefetch_related("items")
            .order_by("-created_at")
        )

    def create(self, request, *args, **kwargs):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            order = create_order_from_cart(
                request.user, serializer.validated_data["shipping_address"]
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            OrderSerializer(order).data, status=status.HTTP_201_CREATED
        )


class OrderDetailView(RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer
    lookup_field = "number"

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("items")


class OrderCancelView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, number: str):
        order = Order.objects.filter(user=request.user, number=number).first()
        if order is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        from .services import cancel_order

        if order.status not in (OrderStatus.PENDING, OrderStatus.PAID):
            return Response(
                {"detail": f"Cannot cancel an order in status '{order.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        cancel_order(order)
        return Response(OrderSerializer(order).data)
