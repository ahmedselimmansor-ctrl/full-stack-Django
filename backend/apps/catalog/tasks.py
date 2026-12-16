import logging

from celery import shared_task
from django.core.cache import cache

from .documents import ProductDocument, PRODUCT_INDEX
from .models import Product

logger = logging.getLogger(__name__)


def _bulk_index(product_ids=None):
    qs = Product.objects.select_related("brand", "category").filter(is_active=True)
    if product_ids:
        qs = qs.filter(pk__in=product_ids)
    count = 0
    for product in qs.iterator():
        doc = ProductDocument(
            meta={"id": product.pk},
            id=product.pk,
            name=product.name,
            description=product.description,
            brand=product.brand.name if product.brand else "",
            category=product.category.slug,
            category_id=product.category_id,
            price=int(product.price * 100),
            slug=product.slug,
            stock=product.stock,
            is_active=product.is_active,
            created_at=product.created_at,
        )
        doc.save()
        count += 1
    return count


@shared_task
def index_product(product_id: int) -> str:
    count = _bulk_index([product_id])
    return f"indexed:{count}"


@shared_task
def reindex_all_products() -> str:
    count = _bulk_index()
    cache.set("search:index_size", count, 600)
    logger.info("Reindexed %s products into Elasticsearch", count)
    return f"reindexed:{count}"


@shared_task
def sync_search_index() -> str:
    """Periodic safety-net: make sure every active product exists in the index."""
    ProductDocument.init()
    return reindex_all_products()
