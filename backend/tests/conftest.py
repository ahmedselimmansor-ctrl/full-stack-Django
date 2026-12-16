import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.catalog.models import Brand, Category, Product
from apps.carts.models import Cart, CartItem


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="jane", email="jane@example.com", password="s3cretpass!"
    )


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def category(db):
    return Category.objects.create(name="Laptops", slug="laptops")


@pytest.fixture
def brand(db):
    return Brand.objects.create(name="Aurora")


@pytest.fixture
def product(db, category, brand):
    return Product.objects.create(
        name="AeroBook Pro 14",
        slug="aerobook-pro-14",
        description="Ultralight laptop.",
        category=category,
        brand=brand,
        price="1299.00",
        stock=10,
    )


@pytest.fixture
def cart_with_item(auth_client, user, product):
    cart, _ = Cart.objects.get_or_create(user=user)
    CartItem.objects.create(cart=cart, product=product, quantity=2)
    return cart
