import uuid

import pytest
import requests
from mocks.stubs import ProductStubs

pytestmark = [pytest.mark.mock, pytest.mark.negative]

def test_gateway_failures(wiremock, mock_products_api):
    product_id = str(uuid.uuid4())
    wiremock.add_stub(ProductStubs.gateway_error(product_id))

    with pytest.raises(AssertionError) as error:
        mock_products_api.get_product(product_id)

    assert "503" in str(error.value)
    assert "GATEWAY_ERROR" in str(error.value)