import pytest
import json
import uuid

from data.users import UserData
from mocks.stubs import JSON_HEADERS, ME_ENDPOINT, ProductStubs, AuthStubs, user_body, LOGIN_ENDPOINT

pytestmark = [pytest.mark.mock, pytest.mark.products]

def test_lifecycle(mock_products_api, wiremock):
    product_id = str(uuid.uuid4())
    for stub in ProductStubs.product_lifecycle(product_id):
        wiremock.add_stub(stub)

    response_get = mock_products_api.get_product(product_id)

    assert response_get.status_code == 200

    response_delete = mock_products_api.delete_product(product_id)

    assert response_delete.status_code == 204

    response_not_found = mock_products_api.get_product(product_id, expected_status=404)

    assert response_not_found.json()["error"]["code"] == "PRODUCT_NOT_FOUND"
