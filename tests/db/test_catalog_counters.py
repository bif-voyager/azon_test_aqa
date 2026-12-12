import pytest

from data.products import ProductData
from tests.conftest import api_manager, admin_manager
from utils.marks import requires_admin, requires_db

pytestmark = [pytest.mark.db, pytest.mark.products, requires_db, requires_admin]


def test_new_product_increases_category_counter(admin_manager, category_id, db):
    before = db.product.count_active_products(category_id)
    product_data = ProductData.creation_product_data(category_id)
    created_product_id = admin_manager.products_api.create_product(product_data).json()["id"]

    after = db.product.count_active_products(category_id)

    try:
        assert after == (before + 1), "категории увеличились"
    finally:
        admin_manager.products_api.delete_product(created_product_id)

def test_api_total_matches_db_active_products(api_manager, admin_manager, category_id, db):
    total_api = api_manager.products_api.get_products().json()
    before = db.product.count_all_active_products()

    assert total_api["total"] == before
    create = ProductData.creation_product_data(category_id)
    create_product = admin_manager.products_api.create_product(create).json()
    api_after_create = api_manager.products_api.get_products().json()
    db_after_create = db.product.count_all_active_products()

    assert before + 1 == db_after_create
    assert api_after_create["total"] == total_api["total"] + 1

    admin_manager.products_api.delete_product(create_product["id"])

    total_after = api_manager.products_api.get_products().json()
    db_after = db.product.count_all_active_products()

    assert total_after["total"] == total_api["total"]
    assert db_after == before