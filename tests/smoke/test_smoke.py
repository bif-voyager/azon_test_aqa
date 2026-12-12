import pytest

from data.users import UserData
from models.users import Role, UserResponse

pytestmark = pytest.mark.smoke


@pytest.mark.parametrize("client_name", ["auth_api", "products_api", "payment_api"])
def test_health(api_manager, client_name):
    client = getattr(api_manager, client_name)
    response = client.get_health()

    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_register_and_login(api_manager):
    registration = UserData.registration_data()

    register_response = api_manager.auth_api.register_user(registration)
    assert UserResponse.model_validate(register_response.json()).role is Role.USER

    api_manager.auth_api.authenticate(
        (registration.email, registration.password)
    )

    me_response = api_manager.user_api.get_user_info()
    assert UserResponse.model_validate(me_response.json()).email == registration.email
