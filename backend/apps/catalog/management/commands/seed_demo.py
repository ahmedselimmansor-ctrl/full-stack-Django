import random

from django.core.management.base import BaseCommand

from apps.catalog.models import Brand, Category, Product

CATEGORIES = [
    ("Laptops", "laptops"),
    ("Smartphones", "smartphones"),
    ("Headphones", "headphones"),
    ("Cameras", "cameras"),
    ("Accessories", "accessories"),
]

BRANDS = ["Aurora", "Northline", "Voltix", "Kestrel", "Lumen"]

PRODUCTS = [
    ("AeroBook Pro 14", "laptops", "Aurora", "Ultralight 14-inch laptop with 18h battery life."),
    ("AeroBook Air 13", "laptops", "Aurora", "Fanless laptop with a retina-class display."),
    ("Titan G15 Gaming", "laptops", "Voltix", "RTX-powered gaming laptop with 240Hz panel."),
    ("Nova X5", "smartphones", "Northline", "Flagship phone with a 200MP camera system."),
    ("Nova Lite 5G", "smartphones", "Northline", "Mid-range 5G phone with two-day battery."),
    ("Pulse Buds Pro", "headphones", "Lumen", "ANC wireless earbuds with spatial audio."),
    ("Studio Over-Ear", "headphones", "Lumen", "Reference-grade over-ear studio headphones."),
    ("RetroBass Wired", "headphones", "Kestrel", "Wired headphones with a detachable cable."),
    ("Mirrorless M50", "cameras", "Kestrel", "APS-C mirrorless camera with 4K60 video."),
    ("ActionCam 4K", "cameras", "Voltix", "Rugged 4K action camera, waterproof to 20m."),
    ("KeyLab 75", "accessories", "Kestrel", "Hot-swappable 75% mechanical keyboard."),
    ("GlideMouse XL", "accessories", "Aurora", "Ergonomic wireless mouse with silent clicks."),
    ("PowerHub 100W", "accessories", "Voltix", "6-port 100W GaN USB-C charging hub."),
    ("TrackPad Studio", "accessories", "Northline", "Glass multi-gesture precision trackpad."),
    ("Hub Mini 8-in-1", "accessories", "Lumen", "USB-C hub with HDMI, SD and Ethernet."),
    ("DeskMat Pro", "accessories", "Lumen", "Full-desk stitched mousepad, XXL size."),
]


class Command(BaseCommand):
    help = "Seed demo categories, brands and products."

    def handle(self, *args, **options):
        cats = {}
        for name, slug in CATEGORIES:
            cat, _ = Category.objects.get_or_create(name=name, defaults={"slug": slug})
            cats[slug] = cat
        brands = {name: Brand.objects.get_or_create(name=name)[0] for name in BRANDS}

        created = 0
        for name, cat_slug, brand_name, description in PRODUCTS:
            slug = name.lower().replace(" ", "-")
            product, was_created = Product.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "description": description,
                    "category": cats[cat_slug],
                    "brand": brands[brand_name],
                    "price": round(random.uniform(19.0, 1999.0), 2),
                    "stock": random.randint(5, 120),
                },
            )
            created += int(was_created)
        self.stdout.write(self.style.SUCCESS(f"Seeded {created} products (total: {Product.objects.count()})."))
