import uuid
from unittest.mock import MagicMock
from requests.exceptions import ReadTimeout
from config.hosts import PAYMENT_URL

import pytest

from api.payment_api import PaymentAPI
from data.orders import OrderData

pytestmark = [pytest.mark.mock, pytest.mark.payment, pytest.mark.negative]


def test_payment_timeout_is_propagated():
    session = MagicMock()
    session.request.side_effect = ReadTimeout("Payment service timed out")

    id = uuid.uuid4()
    card = OrderData.slow_card()


    with pytest.raises(ReadTimeout):
        PaymentAPI(session).pay_order(id, body=card, timeout=1)

    session.request.assert_called_once_with("POST", f"{PAYMENT_URL}/api/v1/orders/{id}/pay", json=card.model_dump(mode="json", exclude_none=True), timeout=1)
