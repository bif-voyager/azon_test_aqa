from data.products import ProductData
import pytest

from utils.marks import requires_admin
from models.products import ProductsPage


@requires_admin
class TestProductsCrud:

    @pytest.mark.slow
    def test_catalog_keeps_all_created_products(self, admin_manager, category_id):
        created = []
        for i in range(10):
            product_data = ProductData.creation_product_data(category_id)
            created.append(admin_manager.products_api.create_product(product_data).json())

        response = admin_manager.products_api.get_products(
            params={"category_id": category_id, "size": 100, "sort_by": "created_at"}
        )
        catalog_ids = {item["id"] for item in response.json()["items"]}

        try:
            assert {product["id"] for product in created} <= catalog_ids
        finally:
            for product in created:
                admin_manager.products_api.delete_product(product["id"])

    @pytest.mark.xfail(
        strict=True,
        raises=AssertionError,
        reason="AZON-142: фильтр in_stock=false не отбирает товары без остатка",
    )
    def test_filter_out_of_stock(self, api_manager):
        response = api_manager.products_api.get_products(params={"in_stock": False, "size": 100})

        items = ProductsPage.model_validate(response.json()).items
        assert all(product.sotck == 0 for product in items)
        