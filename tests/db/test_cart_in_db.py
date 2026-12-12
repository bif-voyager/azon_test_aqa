import pytest

from data.products import ProductData
from utils.marks import requires_admin, requires_db

pytestmark = [pytest.mark.db, pytest.mark.products, requires_db, requires_admin]

def test_cart_item_keeps_price_at_add(api_manager, admin_manager, authenticated_user, created_product, db):
    api_manager.cart_api.add_item(
        ProductData.cart_item_data(created_product.id, quantity=2)
    )

    new_price = ProductData.price_data()
    admin_manager.products_api.update_price(created_product.id, new_price)
    items = db.product.get_cart_items(authenticated_user.profile.id)

    assert len(items) == 1
    assert items[0]["price_at_add"] == created_product.price
    assert items[0]["quantity"] == 2

    cart = api_manager.cart_api.get_cart().json()
    assert cart["items"][0]["price_changed"] == True
    assert cart["items"][0]["current_price"] == str(new_price.price)