from data.users import UserData
from utils.data_generator import DataGenerator
import pytest
from models.users import UserResponse

pytestmark = [
                pytest.mark.users,
                pytest.mark.regression
]


def test_get_user_info(api_manager, authenticated_user):
    response = api_manager.user_api.get_user_info()

    user = UserResponse.model_validate(response.json())
    assert user.email == authenticated_user.registration.email
    assert user.id == authenticated_user.profile.id


def test_change_password(api_manager, authenticated_user):
    new_password = DataGenerator.generate_password()

    api_manager.user_api.change_password(
        UserData.change_password_data(authenticated_user.registration, new_password)
    )

    old_credentials = UserData.login_data(authenticated_user.registration)
    response = api_manager.auth_api.login_user(old_credentials, expected_status=401)
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"

    api_manager.auth_api.authenticate((authenticated_user.registration.email, new_password))

def test_change_password_with_wrong_old_password(api_manager, authenticated_user):
    passwords = UserData.change_password_data(
        authenticated_user.registration, DataGenerator.generate_password()
    ).model_copy(update={"old_password": "definitely-wrong-password"})

    response = api_manager.user_api.change_password(passwords, expected_status=400)
    assert response.json()["error"]["code"] == "WRONG_OLD_PASSWORD"

def test_update_full_name(api_manager, authenticated_user):
    new_profile = UserData.update_profile_data()
    response = api_manager.user_api.update_user_info(new_profile)

    assert response.json()["full_name"] == new_profile["full_name"]
    assert api_manager.user_api.get_user_info().json()["full_name"] == new_profile["full_name"]