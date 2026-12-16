"""Product search service: Elasticsearch with automatic ORM fallback."""
import logging

from django.db.models import Q
from elasticsearch_dsl import Q as ESQ
from elasticsearch_dsl.query import MultiMatch

from .documents import ProductDocument
from .models import Product

logger = logging.getLogger(__name__)


def search_products(query: str = "", category: str = "", **filters):
    """Return a list of Product ids matching the query.

    Tries Elasticsearch first; falls back to icontains ORM search when ES
    is unavailable. Never raises for ES connectivity problems.
    """
    try:
        return _search_es(query, category, **filters)
    except Exception as exc:
        logger.warning("Elasticsearch search failed, falling back to ORM: %s", exc)
        return _search_orm(query, category, **filters)


def _search_es(query: str, category: str, **filters):
    qs = ProductDocument.search()
    if query:
        qs = qs.query(
            MultiMatch(
                query=query,
                fields=["name^3", "brand^2", "category", "description"],
                fuzziness="AUTO",
            )
        )
    if category:
        qs = qs.filter("term", category=category)
    if filters.get("min_price") is not None:
        qs = qs.filter("range", price={"gte": filters["min_price"]})
    if filters.get("max_price") is not None:
        qs = qs.filter("range", price={"lte": filters["max_price"]})
    if filters.get("in_stock"):
        qs = qs.filter("range", stock={"gt": 0})
    response = qs[:100].execute()
    return [hit.id for hit in response]


def _search_orm(query: str = "", category: str = "", **filters):
    qs = Product.objects.filter(is_active=True)
    if query:
        qs = qs.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(brand__name__icontains=query)
            | Q(category__name__icontains=query)
        )
    if category:
        qs = qs.filter(category__slug=category)
    if filters.get("min_price") is not None:
        qs = qs.filter(price__gte=filters["min_price"])
    if filters.get("max_price") is not None:
        qs = qs.filter(price__lte=filters["max_price"])
    if filters.get("in_stock"):
        qs = qs.filter(stock__gt=0)
    return list(qs.values_list("id", flat=True))
