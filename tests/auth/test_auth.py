# tests/auth/test_auth.py
import pytest

from data.users import UserData
from models.users import Role, UserResponse, TokenPairResponse

pytestmark = [
                pytest.mark.auth,
                pytest.mark.regression
]

class TestAuth:

    def test_register_and_login(self, api_manager):
        registration = UserData.registration_data()

        register_response = api_manager.auth_api.register_user(registration)
        assert UserResponse.model_validate(register_response.json()).role is Role.USER

        api_manager.auth_api.authenticate((registration.email, registration.password))

        me_response = api_manager.user_api.get_user_info()
        assert UserResponse.model_validate(me_response.json()).email == registration.email

    def test_register_with_existing_email(self, api_manager, registered_user):
        registration = UserData.registration_data().model_copy(
            update={"email": registered_user.registration.email}
        )

        response = api_manager.auth_api.register_user(registration, expected_status=409)
        assert response.json()["error"]["code"] == "EMAIL_EXISTS"

    def test_login_with_wrong_password(self, api_manager, registered_user):
        credentials = UserData.login_data(registered_user.registration).model_copy(
            update={"password": "definitely-wrong-password"}
        )

        response = api_manager.auth_api.login_user(credentials, expected_status=401)
        assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"

    def test_token_pairs(self, api_manager, registered_user):
        credentials = UserData.login_data(registered_user.registration)

        response = api_manager.auth_api.login_user(credentials, expected_status=200)
        tokens_response = TokenPairResponse.model_validate(response.json())
        assert tokens_response.access_token.count(".") == 2
        assert tokens_response.expires_in == 43200
        assert tokens_response.token_type == "bearer"