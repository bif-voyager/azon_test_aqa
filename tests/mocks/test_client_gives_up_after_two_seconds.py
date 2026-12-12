import uuid

import pytest
import requests
from mocks.stubs import ProductStubs

pytestmark = [pytest.mark.mock, pytest.mark.negative]

def test_client_gives_up_after_two_seconds(wiremock, mock_products_api):
    product_id = str(uuid.uuid4())
    wiremock.add_stub(ProductStubs.very_slow_product(product_id))

    with pytest.raises(requests.exceptions.ReadTimeout):
        mock_products_api.get_product(product_id, timeout=2)
