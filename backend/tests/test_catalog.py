import pytest

pytestmark = pytest.mark.django_db


def test_product_list(api_client, product, monkeypatch):
    from apps.catalog import search, views

    monkeypatch.setattr(views, "search_products", search._search_orm)
    resp = api_client.get("/api/catalog/products/")
    assert resp.status_code == 200
    results = resp.data["results"]
    assert any(p["slug"] == product.slug for p in results)


def test_search_hits_seeded_es(api_client):
    from apps.catalog.search import search_products

    ids = search_products("aerobook")
    assert ids  # dev index is seeded; integration check against live ES


def test_product_detail(api_client, product):
    resp = api_client.get(f"/api/catalog/products/{product.slug}/")
    assert resp.status_code == 200
    assert resp.data["name"] == product.name
    assert resp.data["category"]["slug"] == "laptops"


def test_search_orm_fallback(api_client, product):
    from apps.catalog.search import _search_orm

    ids = _search_orm("aerobook")
    assert product.id in ids


def test_staff_can_create_product(api_client, django_user_model, category, brand):
    admin = django_user_model.objects.create_user(
        username="admin", email="admin@example.com", password="x", is_staff=True
    )
    api_client.force_authenticate(admin)
    resp = api_client.post(
        "/api/catalog/products/",
        {
            "name": "New Item",
            "slug": "new-item",
            "category": category.id,
            "brand": brand.id,
            "price": "10.00",
            "stock": 5,
            "is_active": True,
        },
    )
    assert resp.status_code == 201


def test_anonymous_cannot_create_product(api_client):
    resp = api_client.post("/api/catalog/products/", {"name": "x"})
    assert resp.status_code in (401, 403)
