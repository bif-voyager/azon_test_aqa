from decimal import Decimal

import pytest

from conftest import mock_products_api
from mocks.stubs import JSON_HEADERS, PRODUCTS_ENDPOINT, product_body, ProductStubs
from models.products import ProductResponse
from models.products import ProductsPage

pytestmark = [pytest.mark.mock, pytest.mark.products]


def test_catalog_page_turns_into_model(wiremock, mock_products_api):
    total = [
        product_body("11111111-1111-1111-1111-111111111111", sku="MOCK-1"),
        product_body("22222222-2222-2222-2222-222222222222", sku="MOCK-2", price="1000")
    ]
    wiremock.add_stub(ProductStubs.catalog_page(total))

    response = mock_products_api.get_products(params={"page": 1, "size": 2})
    page = ProductsPage.model_validate(response.json())

    assert page.total == 2
    assert [product.sku for product in page.items] == ["MOCK-1", "MOCK-2"]
    assert page.items[1].price == Decimal("1000")