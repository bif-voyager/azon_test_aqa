
from models.orders import PayRequest
from utils.data_generator import DataGenerator

class OrderData:

    @staticmethod
    def successful_card():
        return PayRequest(
            card_number="4242424242424242",
            card_holder=DataGenerator.generate_full_name(),
            exp_month=12,
            exp_year=2030,
            cvc="123"
        )

    @staticmethod
    def declined_card():
        return PayRequest(
            card_number="4000000000000002",
            card_holder=DataGenerator.generate_full_name(),
            exp_month=12,
            exp_year=2030,
            cvc="123"
        )

    @staticmethod
    def slow_card():
        return PayRequest(
            card_number="4000000000069999",
            card_holder=DataGenerator.generate_full_name(),
            exp_month=12,
            exp_year=2030,
            cvc="123"
        )