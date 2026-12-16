"""Shared Elasticsearch client (lazy singleton, safe when ES is unreachable)."""
import logging

from django.conf import settings
from elasticsearch import Elasticsearch

logger = logging.getLogger(__name__)

_client = None


def get_es_client() -> Elasticsearch | None:
    global _client
    if _client is None:
        try:
            _client = Elasticsearch(
                settings.ELASTICSEARCH_URL, request_timeout=5, retry_on_timeout=False
            )
        except Exception as exc:  # pragma: no cover
            logger.warning("Failed to create Elasticsearch client: %s", exc)
            return None
    return _client


def es_available() -> bool:
    client = get_es_client()
    if client is None:
        return False
    try:
        return client.ping()
    except Exception:
        return False
