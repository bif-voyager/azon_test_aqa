import pytest
import requests

from api.api_manager import ApiManager
from data.users import UserData
from data.products import ProductData
from config.credentials import ADMIN_INVITE_CODE, MANAGER_INVITE_CODE
from models.products import ProductResponse
from models.users import RegisteredUser, UserResponse
from api.auth_api import AuthAPI
from api.products_api import ProductsAPI
from api.user_api import UserAPI
from config.hosts import MOCK_URL
from mocks.wiremock_admin import WireMockAdmin
from data.reviews import ReviewData
from models.reviews import ReviewResponse
from models.orders import OrderResponse

@pytest.fixture
def api_manager():
    session = requests.Session()
    yield ApiManager(session)
    session.close()

@pytest.fixture(scope="session")
def db():
    """Соединения с базами стенда - по одному на весь прогон.

    Подключение стоит десятки миллисекунд, а тестов с базой много:
    scope="session" открывает его один раз и закрывает в самом конце.
    """
    from db.db_manager import DBManager

    manager = DBManager()
    yield manager
    manager.close()

@pytest.fixture
def registered_user(api_manager) -> RegisteredUser:
    registration = UserData.registration_data()

    response = api_manager.auth_api.register_user(registration)

    return RegisteredUser(
        registration=registration, profile=UserResponse.model_validate(response.json())
    )

@pytest.fixture(scope="function")
def authenticated_user(api_manager, registered_user) -> RegisteredUser:
    api_manager.auth_api.authenticate(registered_user.credentials)
    return registered_user

@pytest.fixture(autouse=True)
def api_manager_clear(api_manager):
    yield
    api_manager.session.headers.pop("Authorization", None)

@pytest.fixture
def registered_admin(api_manager):
    user_data = UserData.registration_data_admin()
    response = api_manager.auth_api.register_user(user_data)

    return {**user_data, "id": response.json()["id"]}

@pytest.fixture
def registered_manager(api_manager):
    user_data = UserData.registration_data_manager()
    response = api_manager.auth_api.register_user(user_data)

    return {**user_data, "id": response.json()["id"]}

@pytest.fixture
def authenticated_admin(api_manager):
    admin_data = UserData.registration_data_admin()
    response = api_manager.auth_api.register_user(admin_data)

    api_manager.auth_api.authenticate((admin_data["email"], admin_data["password"]))

    return {**admin_data, "id": response.json()["id"]}

@pytest.fixture
def authenticated_manager(api_manager):
    manager_data = UserData.registration_data_manager()
    response = api_manager.auth_api.register_user(manager_data)

    api_manager.auth_api.authenticate((manager_data["email"], manager_data["password"]))

    return {**manager_data, "id": response.json()["id"]}

def _manager_with_role(invite_code):
    session = requests.Session()
    manager = ApiManager(session)
    registration = UserData.registration_data(invite_code=invite_code)
    manager.auth_api.register_user(registration)
    manager.auth_api.authenticate((registration.email, registration.password))
    return manager, session

@pytest.fixture(scope="session")
def admin_manager():
    manager, session = _manager_with_role(ADMIN_INVITE_CODE)
    yield manager
    session.close()

@pytest.fixture
def store_manager():
    manager, session = _manager_with_role(MANAGER_INVITE_CODE)
    yield manager
    session.close()

@pytest.fixture(scope="session")
def category_id():
    session = requests.Session()
    categories = ApiManager(session).categories_api.get_categories().json()
    session.close()
    return categories[0]["id"]

@pytest.fixture
def created_product(admin_manager, category_id) -> ProductResponse:
    product_request = ProductData.creation_product_data(category_id)

    response = admin_manager.products_api.create_product(product_request)
    product = ProductResponse.model_validate(response.json())

    yield product

    try:
        admin_manager.products_api.delete_product(product.id)
    except AssertionError:
        pass

@pytest.fixture
def public_api_manager():
    session = requests.Session()

    yield ApiManager(session)

    session.close()

# tests/conftest.py
@pytest.fixture
def created_order(api_manager, authenticated_user, created_product):
    """Заказ из одного товара: кладём товар в корзину и оформляем заказ."""
    api_manager.cart_api.add_item(ProductData.cart_item_data(created_product.id))

    response = api_manager.payment_api.checkout()
    order = response.json()

    yield order

    # неоплаченный заказ отменяем: сток вернётся на склад;
    # если тест заказ уже оплатил или отменил, стенд ответит 409 - такой заказ не трогаем
    try:
        api_manager.payment_api.cancel_order(order["id"])
    except AssertionError:
        pass

@pytest.fixture
def wiremock():
    """Чистый WireMock перед каждым тестом: свои стабы, свой журнал запросов."""
    admin = WireMockAdmin()

    if not admin.is_running():
        pytest.skip(f"WireMock не отвечает на {MOCK_URL} - тесты с моками пропускаем")

    admin.reset()
    yield admin
    admin.session.close()


@pytest.fixture
def mock_products_api(wiremock):
    """Наш обычный ProductsAPI, только смотрит он не на стенд, а в мок."""
    session = requests.Session()
    yield ProductsAPI(session, base_url=MOCK_URL)
    session.close()


@pytest.fixture
def mock_auth(wiremock):
    """AuthAPI и UserAPI на одной сессии - как в ApiManager, только оба смотрят в мок."""
    session = requests.Session()
    yield AuthAPI(session, base_url=MOCK_URL), UserAPI(session, base_url=MOCK_URL)
    session.close()

@pytest.fixture
def created_review(api_manager, authenticated_user, created_product) -> ReviewResponse:
    response = api_manager.reviews_api.create_review(created_product.id, ReviewData.creation_review_data())
    return ReviewResponse.model_validate(response.json())

@pytest.fixture
def other_user():
    manager, session = _manager_with_role(None)
    yield manager
    session.close()

@pytest.fixture
def order_awaiting_payment(created_order):
    order = OrderResponse.model_validate(created_order)

    assert order.status == "AWAITING_PAYMENT"

    return order