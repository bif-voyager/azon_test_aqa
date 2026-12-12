import pytest

from data.users import UserData
from models.users import TokenPairResponse

pytestmark = [pytest.mark.auth, pytest.mark.contract]


def test_token_pairs(self, api_manager, registered_user):
    credentials = UserData.login_data(registered_user.registration)

    response = api_manager.auth_api.login_user(credentials, expected_status=200)
    tokens_response = TokenPairResponse.model_validate(response.json())
    assert tokens_response.access_token.count(".") == 2
    assert tokens_response.expires_in == 43200
    assert tokens_response.token_type == "bearer"