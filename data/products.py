from uuid import UUID, uuid1
from decimal import Decimal

from models.products import ProductRequest, CartItemAddRequest, ProductPriceUpdateRequest
from utils.data_generator import DataGenerator


class ProductData:

    @staticmethod
    def creation_product_data(category_id: UUID | str) -> ProductRequest:
        return ProductRequest(
            name=DataGenerator.generate_full_name(),
            sku=DataGenerator.generate_sku(),
            description=DataGenerator.generate_description(),
            price=DataGenerator.generate_price(),
            stock=DataGenerator.generate_stock(),
            category_id=category_id,
        )

    @staticmethod
    def cart_item_data(product_id: UUID, quantity: int = 1) -> CartItemAddRequest:
        return CartItemAddRequest(product_id=product_id, quantity=quantity)

    @staticmethod
    def price_data(
        current_price: Decimal | str | None = None,
    ) -> ProductPriceUpdateRequest:
        """Новая цена, отличающаяся от переданной текущей цены."""
        price = Decimal("19990.00")
        if current_price is not None and Decimal(str(current_price)) == price:
            price = Decimal("19991.00")

        return ProductPriceUpdateRequest(price=price)

    @staticmethod
    def product_with_invalid_price(category_id) -> dict:
        # намеренно словарь, а не модель: с price=0 модель просто не соберётся,
        # а проверить нужно ответ сервиса
        product = ProductData.creation_product_data(category_id)
        return {**product.model_dump(mode="json"), "price": 0}

    