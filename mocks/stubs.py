# mocks/stubs.py

PRODUCTS_ENDPOINT = "/api/v1/products"
REGISTER_ENDPOINT = "/api/v1/auth/register"
LOGIN_ENDPOINT = "/api/v1/auth/login"
ME_ENDPOINT = "/api/v1/users/me"

MOCK_TOKEN = "mock-access-token"
JSON_HEADERS = {"Content-Type": "application/json"}


def product_body(product_id, **overrides):
    """Тело товара ровно в том виде, в каком его отдаёт AZON."""
    body = {
        "id": product_id,
        "sku": "MOCK-0001",
        "name": "Умные часы AZON Watch 5",
        "description": "GPS, пульсоксиметр, 7 дней без подзарядки.",
        "price": "19990.00",
        "stock": 10,
        "category_id": "4ca772c1-bdb7-5e5f-9987-16fe30e499c8",
        "image_url": None,
        "rating_avg": 4.67,
        "reviews_count": 3,
        "is_seed": False,
        "is_available": True,
        "created_at": "2026-08-06T12:00:00Z",
        "updated_at": "2026-08-06T12:00:00Z",
    }
    return {**body, **overrides}

def review_body(rating=5, **overrides):
    body = {
        "id": "11111111-1111-1111-1111-111111111111",
        "product_id": "11111111-1111-1111-1111-111111111111",
        "user_id": "11111111-1111-1111-1111-111111111111",
        "user_name": "Mok User",
        "rating": rating,
        "text": "Some text",
        "is_seed": False,
        "created_at": "2026-08-06T12:00:00Z",
        "updated_at": "2026-08-06T12:00:00Z",
    }
    return {**body, **overrides}

def user_body(**overrides):
    """Профиль пользователя в том виде, в каком его отдаёт Auth API."""
    body = {
        "id": "11111111-1111-1111-1111-111111111111",
        "email": "mock@example.com",
        "full_name": "Мок Пользователь",
        "phone": None,
        "role": "USER",
        "is_active": True,
        "created_at": "2026-08-06T12:00:00Z",
    }
    return {**body, **overrides}


def token_body(access_token=MOCK_TOKEN):
    """Ответ POST /api/v1/auth/login: пара токенов, как у стенда."""
    return {
        "access_token": access_token,
        "refresh_token": "mock-refresh-token",
        "token_type": "bearer",
        "expires_in": 43200,
    }


def error_body(code, message):
    """Тело ошибки AZON - тот самый формат, по коду которого мы ассертим с Темы 8."""
    return {
        "error": {
            "code": code,
            "message": message,
            "details": [],
            "request_id": "00000000-0000-0000-0000-000000000000",
        }
    }


class ProductStubs:
    """Стабы Product API: метод возвращает готовый мэппинг для WireMock."""

    @staticmethod
    def product_found(product_id, body=None):
        return {
            "request": {"method": "GET", "urlPath": f"{PRODUCTS_ENDPOINT}/{product_id}"},
            "response": {
                "status": 200,
                "headers": JSON_HEADERS,
                "jsonBody": body or product_body(product_id),
            },
        }

    @staticmethod
    def product_not_found(product_id):
        return {
            "request": {"method": "GET", "urlPath": f"{PRODUCTS_ENDPOINT}/{product_id}"},
            "response": {
                "status": 404,
                "headers": JSON_HEADERS,
                "jsonBody": error_body("PRODUCT_NOT_FOUND", "Product not found"),
            },
        }

    @staticmethod
    def server_error(product_id):
        """Сервис упал: 500 и JSON ошибки в формате AZON."""
        return {
            "request": {"method": "GET", "urlPath": f"{PRODUCTS_ENDPOINT}/{product_id}"},
            "response": {
                "status": 500,
                "headers": JSON_HEADERS,
                "jsonBody": error_body("INTERNAL_ERROR", "Internal server error"),
            },
        }

    @staticmethod
    def slow_product(product_id, delay_ms=3000, body=None):
        """Ответ приходит, но через delay_ms - проверка клиентского таймаута."""
        return {
            "request": {"method": "GET", "urlPath": f"{PRODUCTS_ENDPOINT}/{product_id}"},
            "response": {
                "status": 200,
                "headers": JSON_HEADERS,
                "jsonBody": body or product_body(product_id),
                "fixedDelayMilliseconds": delay_ms,
            },
        }

    @staticmethod
    def connection_reset(product_id):
        """Сервис рвёт соединение: статуса нет, у клиента - ConnectionError."""
        return {
            "request": {"method": "GET", "urlPath": f"{PRODUCTS_ENDPOINT}/{product_id}"},
            "response": {"fault": "CONNECTION_RESET_BY_PEER"},
        }

    @staticmethod
    def catalog_page(items):
        return {
            "request": {
                "method": "GET",
                "urlPath": PRODUCTS_ENDPOINT,
                "queryParameters": {
                    "page": {"equalTo": "1"},
                    "size": {"equalTo": "2"},
                },
                },
            "response": {
                "status": 200,
                "headers": JSON_HEADERS,
                "jsonBody": {
                    "items": items,
                    "total": 2,
                    "page": 1,
                    "size": 2,
                    "pages": 1,
                },
            },
        }

    @staticmethod
    def gateway_error(product_id):
        return {
            "request": {"method": "GET", "urlPath": f"{PRODUCTS_ENDPOINT}/{product_id}"},
            "response": {
                "status": 503,
                "headers": JSON_HEADERS,
                "jsonBody": error_body("GATEWAY_ERROR", "Upstream is unavailable"),
            },
        }

    @staticmethod
    def very_slow_product(product_id, delay_ms=5000):
        return {
            "request": {"method": "GET", "urlPath": f"{PRODUCTS_ENDPOINT}/{product_id}"},
            "response": {
                "status": 200,
                "headers": JSON_HEADERS,
                "jsonBody": product_body(product_id),
                "fixedDelayMilliseconds": delay_ms
            }
        }

    @staticmethod
    def product_lifecycle(product_id):
        return [
            {   "scenarioName": "Жизнь товара",
                "requiredScenarioState": "Started",
                "request": {"method": "GET", "urlPath": f"{PRODUCTS_ENDPOINT}/{product_id}"},
                "response": {
                    "status": 200,
                    "headers": JSON_HEADERS,
                    "jsonBody": product_body(product_id),

                },
            },
            {   "scenarioName": "Жизнь товара",
                "requiredScenarioState": "Started",
                "newScenarioState": "Товар удалён",
                "request": {"method": "DELETE", "urlPath": f"{PRODUCTS_ENDPOINT}/{product_id}"},
                "response": {
                    "status": 204,

                },
            },
            {   "scenarioName": "Жизнь товара",
                "requiredScenarioState": "Товар удалён",
                "request": {"method": "GET", "urlPath": f"{PRODUCTS_ENDPOINT}/{product_id}"},
                "response": {
                    "status": 404,
                    "headers": JSON_HEADERS,
                    "jsonBody": error_body("PRODUCT_NOT_FOUND", "Product not found"),
                },
            }

]

class AuthStubs:
    """Стабы Auth и User API: регистрация, вход, профиль."""

    @staticmethod
    def register_ok():
        """201 и профиль, в котором email и full_name взяты из тела запроса (шаблоны из Главы 5)."""
        return {
            "request": {"method": "POST", "urlPath": REGISTER_ENDPOINT},
            "response": {
                "status": 201,
                "headers": JSON_HEADERS,
                "jsonBody": user_body(
                    email="{{jsonPath request.body '$.email'}}",
                    full_name="{{jsonPath request.body '$.full_name'}}",
                ),
                "transformers": ["response-template"],
            },
        }

    @staticmethod
    def login_ok(access_token=MOCK_TOKEN):
        return {
            "request": {"method": "POST", "urlPath": LOGIN_ENDPOINT},
            "response": {
                "status": 200,
                "headers": JSON_HEADERS,
                "jsonBody": token_body(access_token),
            },
        }

    @staticmethod
    def me_requires_bearer(access_token=MOCK_TOKEN):
        """Профиль отдаём только с нашим токеном: без него запрос не сматчится и получит 404."""
        return {
            "request": {
                "method": "GET",
                "urlPath": ME_ENDPOINT,
                "headers": {"Authorization": {"equalTo": f"Bearer {access_token}"}},
            },
            "response": {
                "status": 200,
                "headers": JSON_HEADERS,
                "jsonBody": user_body(),
            },
        }

    @staticmethod
    def patch_me_ok(access_token=MOCK_TOKEN):
        return {
            "request": {
                "method": "PATCH",
                "urlPatch": ME_ENDPOINT,
                "headers": {"Authorization": {"equalTo": f"Bearer {access_token}"}},
            },
            "response": {
                "status": 200,
                "headers": JSON_HEADERS,
                "jsonBody": user_body(),
            },
        }