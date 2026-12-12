import pytest
import json

from data.users import UserData
from mocks.stubs import JSON_HEADERS, ME_ENDPOINT, AuthStubs, user_body, LOGIN_ENDPOINT

pytestmark = [pytest.mark.mock, pytest.mark.auth]

ACCESS_TOKEN="***"

def test_access_token_goes_with_get_and_patch(wiremock, mock_auth):
    auth_api, user_api = mock_auth
    wiremock.add_stub(AuthStubs.login_ok(access_token=ACCESS_TOKEN))
    wiremock.add_stub(AuthStubs.patch_me_ok(access_token=ACCESS_TOKEN))
    wiremock.add_stub(AuthStubs.me_requires_bearer(access_token=ACCESS_TOKEN))

    auth_api.authenticate(("mock@example.com", "SuperSecret123"))
    user_api.get_user_info()
    user_api.update_user_info(UserData.update_profile_data())

    with_token = {
        "urlPath": ME_ENDPOINT,
        "headers": {
            "Authorization": {
                "equalTo": f"Bearer {ACCESS_TOKEN}"
            }
        },
    }

    assert wiremock.count_requests(with_token) == 2

def test_password_goes_only_into_the_body(wiremock, mock_auth):
    auth_api,  = mock_auth
    wiremock.add_stub(AuthStubs.login_ok(access_token=ACCESS_TOKEN))
    auth_api.authenticate(("mock@example.com", "SuperSecret123"))
    with_password = {
        "method": "POST",
        "urlPath": LOGIN_ENDPOINT
    }

    sent = wiremock.find_requests(with_password)

    assert sent[0]["url"] == LOGIN_ENDPOINT
    assert "SuperSecret123" == json.loads(sent[0]["body"])["password"]
    assert "SuperSecret123" not in json.dumps(sent[0]["headers"])