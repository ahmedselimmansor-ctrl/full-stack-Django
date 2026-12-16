from django.core.management.base import BaseCommand

from apps.catalog.documents import ProductDocument
from apps.catalog.tasks import _bulk_index


class Command(BaseCommand):
    help = "Create the products index and (re)index all active products."

    def handle(self, *args, **options):
        try:
            ProductDocument.init()
        except Exception as exc:
            self.stderr.write(f"Could not create index (ES unreachable?): {exc}")
            raise SystemExit(1)
        count = _bulk_index()
        self.stdout.write(self.style.SUCCESS(f"Indexed {count} products"))
