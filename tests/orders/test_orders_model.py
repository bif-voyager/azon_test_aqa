
import pytest

from models.orders import OrdersPage

pytestmark = pytest.mark.contract

def test_new_user_has_no_orders(api_manager, authenticated_user):
    response = api_manager.orders_api.get_orders()
    order_page = OrdersPage.model_validate(response.json())

    assert order_page.items == []
    assert order_page.total == 0