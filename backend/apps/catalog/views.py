from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from apps.core.elasticsearch import es_available

from .models import Brand, Category, Product
from .search import search_products
from .serializers import BrandSerializer, CategorySerializer, ProductSerializer, ProductWriteSerializer


class ProductViewSet(viewsets.ModelViewSet):
    """Read via search (ES -> ORM fallback); writes restricted to staff."""

    serializer_class = ProductSerializer
    lookup_field = "slug"
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAdminUser()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return ProductWriteSerializer
        return ProductSerializer

    def get_queryset(self):
        return Product.objects.filter(is_active=True).select_related("brand", "category")

    def list(self, request, *args, **kwargs):
        query = request.query_params.get("q", "")
        category = request.query_params.get("category", "")
        filters = {}
        for key in ("min_price", "max_price"):
            if request.query_params.get(key):
                filters[key] = request.query_params[key]
        if request.query_params.get("in_stock") in ("1", "true"):
            filters["in_stock"] = True

        ids = search_products(query, category, **filters)
        products = (
            self.get_queryset()
            .filter(id__in=ids)
            .order_by(*["-created_at"])
        )
        by_id = {p.id: p for p in products}
        ordered = [by_id[int(i)] for i in ids if int(i) in by_id]

        page = self.paginate_queryset(ordered)
        if page is not None:
            return self.get_paginated_response(self.get_serializer(page, many=True).data)
        return Response(self.get_serializer(ordered, many=True).data)

    def retrieve(self, request, *args, **kwargs):
        product = get_object_or_404(self.get_queryset(), slug=kwargs["slug"])
        return Response(self.get_serializer(product).data)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = "slug"


class BrandViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer


def search_health():
    return es_available()
