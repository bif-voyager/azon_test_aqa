from requester.custom_requester import CustomRequester
from config.hosts import PAYMENT_URL

class OrdersAPI(CustomRequester):

    ORDERS_ENDPOINT = "/api/v1/orders"

    def __init__(self, session, base_url=PAYMENT_URL):
        super().__init__(session, base_url)

    def get_orders(self, expected_status=200):
        return self.send_request(
            "GET",
            self.ORDERS_ENDPOINT,
            expected_status=expected_status
        )
