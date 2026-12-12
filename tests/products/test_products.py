# tests/products/test_products.py
import uuid

import pytest

from data.products import ProductData
from models.products import ProductResponse, ProductsPage
from utils.data_generator import DataGenerator
from utils.marks import requires_admin

pytestmark = [
                pytest.mark.products,
                pytest.mark.regression
]

class TestProducts:

    def test_get_products_returns_paginated_catalog(self, api_manager):
        response = api_manager.products_api.get_products()

        page = ProductsPage.model_validate(response.json())
        assert page.total > 0
        assert len(page.items) <= page.size

    def test_products_price_filter(self, api_manager):
        response = api_manager.products_api.get_products(
            params={"price_min": 5000, "size": 100}
        )

        page = ProductsPage.model_validate(response.json())
        assert page.items, "Ожидали хотя бы один товар дороже 5000"
        # price уже Decimal - руками ничего не приводим
        assert all(product.price >= 5000 for product in page.items)

    def test_get_product_id(self, api_manager):
        catalog_response = api_manager.products_api.get_products()
        page = ProductsPage.model_validate(catalog_response.json())
        product_id = page.items[0].id

        response = api_manager.products_api.get_product(product_id)

        assert ProductResponse.model_validate(response.json()).id == product_id

    @pytest.mark.negative
    def test_get_wrong_product_id(self, api_manager):
        product_id = uuid.uuid4()

        response = api_manager.products_api.get_product(product_id, expected_status=404)

        assert response.json()["error"]["code"] == "PRODUCT_NOT_FOUND"

    @requires_admin
    def test_create_product(self, admin_manager, category_id):
        product_request = ProductData.creation_product_data(category_id)

        response = admin_manager.products_api.create_product(product_request)

        product = ProductResponse.model_validate(response.json())
        try:
            assert product.name == product_request.name
            assert product.sku == product_request.sku
            assert product.price == product_request.price
            assert product.stock == product_request.stock
            assert product.is_available is True
        finally:
            # товар создали прямо в тесте - сами его и убираем
            admin_manager.products_api.delete_product(product.id)

    @requires_admin
    def test_update_product(self, admin_manager, created_product):
        product_id = created_product.id
        payload = {
            "name": DataGenerator.generate_full_name()
        }

        response = admin_manager.products_api.update_product(product_id, payload, expected_status=200)

        product = ProductResponse.model_validate(response.json())
        assert product.price == created_product.price
        assert product.sku == created_product.sku
        assert product.description == created_product.description
        assert product.name == payload["name"]
        saved_response = admin_manager.products_api.get_product(product_id)
        assert ProductResponse.model_validate(saved_response.json()).name == payload["name"]

    @requires_admin
    def test_update_price(self, admin_manager, created_product):
        product_id = created_product.id
        payload = {
            "price": 3000
        }

        response = admin_manager.products_api.update_price(product_id, payload, expected_status=200)
        product = ProductResponse.model_validate(response.json())
        saved_response = admin_manager.products_api.get_product(product_id)
        saved_product = ProductResponse.model_validate(saved_response.json())

        assert product.price == payload["price"]
        assert product.sku == created_product.sku
        assert product.description == created_product.description
        assert saved_product.price == payload["price"]

    @requires_admin
    def test_delete_product(self, admin_manager, created_product, public_api_manager):
        product_id = created_product.id
        admin_manager.products_api.delete_product(product_id)

        admin_product_response = admin_manager.products_api.get_product(
            product_id,
            expected_status=200
        )

        assert ProductResponse.model_validate(admin_product_response.json()).is_available is False

        deleted_product_response = public_api_manager.products_api.get_product(
            product_id,
            expected_status=404
        )

        assert deleted_product_response.json()["error"]["code"] == "PRODUCT_NOT_FOUND"

        page = 1
        while True:
            products_response = public_api_manager.products_api.get_products(params={"page": page, "size": 100}, expected_status=200)
            products_page = ProductsPage.model_validate(products_response.json())

            assert products_page.page == page
            assert all(product.id != product_id for product in products_page.items)

            if page >= products_page.pages:
                break
            page += 1

    @pytest.mark.roles
    @pytest.mark.negative
    def test_user_cannot_create_product(self, api_manager, authenticated_user, category_id):
        payload = ProductData.creation_product_data(category_id)

        response = api_manager.products_api.create_product(payload=payload, expected_status=403)

        assert response.json()["error"]["code"] == "FORBIDDEN"

    @pytest.mark.negative
    def test_token_missing_create_product(self, api_manager, category_id):
        payload = ProductData.creation_product_data(category_id)

        response = api_manager.products_api.create_product(payload=payload, expected_status=401)

        assert response.json()["error"]["code"] == "TOKEN_MISSING"

    @requires_admin
    @pytest.mark.negative
    def test_exist_sku_create_product(self, admin_manager, created_product):
        payload = ProductData.creation_product_data(created_product.category_id).model_copy(
            update={"sku": created_product.sku}
        )

        response = admin_manager.products_api.create_product(payload=payload, expected_status=409)

        assert response.json()["error"]["code"] == "SKU_EXISTS"

    @requires_admin
    @pytest.mark.negative
    def test_not_found_category(self, admin_manager, created_product):
        product_id = created_product.id
        payload = {
            "category_id": DataGenerator.generate_uuid()
        }

        response = admin_manager.products_api.update_product(product_id, payload, expected_status=404)

        assert response.json()["error"]["code"] == "CATEGORY_NOT_FOUND"

    @requires_admin
    @pytest.mark.negative
    def test_update_price_with_zero(self, admin_manager, created_product):
        product_id = created_product.id
        payload = {
            "price": 0
        }

        response = admin_manager.products_api.update_price(
            product_id, payload, expected_status=422
        )
        details = response.json()["detail"]

        assert any(error["loc"][-1] == "price" for error in details)

    @requires_admin
    @pytest.mark.negative
    def test_create_with_zero_price(self, admin_manager, category_id):
        payload = ProductData.product_with_invalid_price(category_id)

        response = admin_manager.products_api.create_product(payload, expected_status=422)

        assert any(error["loc"][-1] == "price" for error in response.json()["detail"])

    @requires_admin
    def test_get_products_item_id(self, api_manager, created_product):
        params = {
            "category_id": created_product.category_id
        }
        response = api_manager.products_api.get_products(
            params=params, expected_status=200
        )

        page = ProductsPage.model_validate(response.json())

        assert page.items
        assert all(product.category_id == created_product.category_id for product in page.items)

    def test_get_products_returns_different_pages(self, api_manager):
        page_size = 2

        first_response = api_manager.products_api.get_products(
            params={"page": 1, "size": page_size},
        )

        second_response = api_manager.products_api.get_products(
            params={"page": 2, "size": page_size},
        )

        first_data = first_response.json()
        second_data = second_response.json()
        first_items = first_data["items"]
        second_items = second_data["items"]

        assert first_data["total"] >= page_size * 2
        assert first_data["page"] == 1
        assert second_data["page"] == 2
        assert len(first_items) == page_size
        assert len(second_items) == page_size

        first_ids = {product["id"] for product in first_items}
        second_ids = {product["id"] for product in second_items}

        assert first_ids.isdisjoint(second_ids)

    @requires_admin
    @pytest.mark.roles
    @pytest.mark.negative
    def test_admin_cannot_delete_seed(self, admin_manager):
        products = admin_manager.products_api.get_products(params=None, expected_status=200).json()["items"]
        for product in products:
            if product["is_seed"] is True:
                assert admin_manager.products_api.delete_product(product["id"], expected_status=403).json()["error"]["code"] == "SEED_PROTECTED"
                break

    @pytest.mark.xfail(reason="AZON-142: фильтр in_stock=false не отбирает товары без остатка")
    def test_filter_out_of_stock(self, api_manager):
        response = api_manager.products_api.get_products(
            params={"in_stock": False, "size": 100}
        )

        items = response.json()["items"]
        assert all(item["stock"] == 0 for item in items)

    @requires_admin
    def test_get_created_product(self, api_manager, created_product):
        response = api_manager.products_api.get_product(created_product.id)

        assert ProductResponse.model_validate(response.json()) == created_product
