from db.db_client import DBClient


class ProductDB(DBClient):
    """База azon_product: каталог, корзины, отзывы."""

    def get_product(self, product_id):
        return self.fetch_one("SELECT * FROM products WHERE id = %s", (product_id,))

    def get_product_by_sku(self, sku):
        return self.fetch_one("SELECT * FROM products WHERE sku = %s", (sku,))

    def get_cart_items(self, user_id):
        # корзина и позиции лежат в разных таблицах - собираем их JOIN'ом
        return self.fetch_all(
            """
            SELECT ci.product_id, ci.quantity, ci.price_at_add, p.name
            FROM cart_items ci
            JOIN carts c ON c.id = ci.cart_id
            JOIN products p ON p.id = ci.product_id
            WHERE c.user_id = %s
            ORDER BY ci.added_at
            """,
            (user_id,),
        )

    def count_active_products(self, category_id):
        row = self.fetch_one(
            """
            SELECT COUNT(*)
            FROM products
            WHERE category_id = %s
            AND deleted_at IS NULL
            """,
                (category_id,)
        )
        return row["total"]

    def count_all_active_products(self):
        row = self.fetch_one(
            """
            SELECT COUNT(*) as total
            FROM products
            WHERE deleted_at IS NULL
            """,
        )
        return row["total"]