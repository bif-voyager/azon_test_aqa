import pytest

from data.orders import OrderData
from models.orders import PayResponse, OrderWithPaymentsResponse, OrdersPage
from utils.marks import requires_db, requires_admin
pytestmark = pytest.mark.payment

def test_successful_payment(api_manager, order_awaiting_payment):
    card = OrderData.successful_card()
    response = api_manager.payment_api.pay_order(order_id=order_awaiting_payment.id, body=card)
    payment = PayResponse.model_validate(response.json())

    assert payment.order_status == "PAID"

    order_response = api_manager.payment_api.get_order(order_awaiting_payment.id).json()
    order = OrderWithPaymentsResponse.model_validate(order_response)

    assert order.status == "PAID"

@pytest.mark.negative
def test_declined_payment_keeps_order_awaiting_payment(api_manager, order_awaiting_payment):
    card = OrderData.declined_card()
    response = api_manager.payment_api.pay_order(order_id=order_awaiting_payment.id, body=card, expected_status=402)
    payment = response.json()

    assert payment["error"]["code"] == "PAYMENT_DECLINED"
    assert payment["error"]["details"][0]["decline_code"] == "card_declined"

    order_response = api_manager.payment_api.get_order(order_awaiting_payment.id).json()
    order = OrderWithPaymentsResponse.model_validate(order_response)

    assert order.status == "AWAITING_PAYMENT"

@pytest.mark.negative
def test_paid_order_cannot_be_paid_again(api_manager, order_awaiting_payment):
    card = OrderData.successful_card()
    response = api_manager.payment_api.pay_order(order_id=order_awaiting_payment.id, body=card)
    payment = PayResponse.model_validate(response.json())

    assert payment.order_status == "PAID"

    card = OrderData.successful_card()
    response = api_manager.payment_api.pay_order(order_id=order_awaiting_payment.id, body=card, expected_status=409)
    payment = response.json()

    assert payment["error"]["code"] == "ORDER_NOT_PAYABLE"

    order_response = api_manager.payment_api.get_order(order_awaiting_payment.id).json()
    order = OrderWithPaymentsResponse.model_validate(order_response)

    assert order.status == "PAID"

@pytest.mark.negative
def test_paid_order_cannot_be_cancelled(api_manager, order_awaiting_payment):
    card = OrderData.successful_card()
    response = api_manager.payment_api.pay_order(order_id=order_awaiting_payment.id, body=card)
    payment = PayResponse.model_validate(response.json())

    assert payment.order_status == "PAID"

    response = api_manager.payment_api.cancel_order(order_id=order_awaiting_payment.id, expected_status=409)
    payment = response.json()

    assert payment["error"]["code"] == "INVALID_ORDER_STATUS"

    order_response = api_manager.payment_api.get_order(order_awaiting_payment.id).json()
    order = OrderWithPaymentsResponse.model_validate(order_response)

    assert order.status == "PAID"

@pytest.mark.negative
def test_checkout_with_empty_cart_is_rejected(api_manager, authenticated_user):
    response = api_manager.payment_api.checkout(expected_status=400)

    assert response.json()["error"]["code"] == "CART_EMPTY"

    orders_response = api_manager.payment_api.get_orders()
    orders = OrdersPage.model_validate(orders_response.json())

    assert orders.total == 0

@pytest.mark.negative
@pytest.mark.roles
def test_user_cannot_read_another_users_order(api_manager, order_awaiting_payment, other_user):
    order = api_manager.payment_api.get_order(order_awaiting_payment.id)
    order_id = OrderWithPaymentsResponse.model_validate(order.json())

    assert order_id.id == order_awaiting_payment.id

    response = other_user.payment_api.get_order(order_id.id, expected_status=404)

    assert response.json()["error"]["code"] == "ORDER_NOT_FOUND"

@pytest.mark.negative
@pytest.mark.payment
@pytest.mark.db
@requires_db
@requires_admin
def test_declined_payment_is_saved_in_db(api_manager, order_awaiting_payment, db):
    card = OrderData.declined_card()
    api_manager.payment_api.pay_order(order_awaiting_payment.id, body=card, expected_status=402)
    payments = db.payment.get_payments(order_awaiting_payment.id)
    assert len(payments) == 1
    payment = payments[0]

    assert payment["status"] == "DECLINED"
    assert payment["decline_code"] == "card_declined"
    assert payment["card_last4"] == card.card_number[-4:]

    transactions = db.payment.get_transactions(payment["id"])
    assert transactions

    for transaction in transactions:
        assert transaction["status"] == "FAILED"