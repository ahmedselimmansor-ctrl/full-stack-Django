"""Elasticsearch index definition for products."""
from django.conf import settings
from elasticsearch_dsl import (
    Boolean,
    Date,
    Document,
    Keyword,
    Long,
    Text,
    analyzer,
    connections,
)

connections.create_connection(
    "default", hosts=[settings.ELASTICSEARCH_URL], request_timeout=10
)

html_strip = analyzer(
    "html_strip",
    tokenizer="standard",
    filter=["lowercase", "stop", "snowball"],
)

PRODUCT_INDEX = "products"


class ProductDocument(Document):
    id = Long()
    name = Text(fields={"raw": Keyword()})
    description = Text(analyzer=html_strip)
    brand = Keyword()
    category = Keyword()
    category_id = Long()
    price = Long()
    slug = Keyword()
    stock = Long()
    is_active = Boolean()
    created_at = Date()

    class Index:
        name = PRODUCT_INDEX
        settings = {"number_of_shards": 1, "number_of_replicas": 0}
