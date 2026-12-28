# tests/mocks/test_request_journal.py
"""Журнал WireMock: что на самом деле отправил наш клиент."""

import json

import pytest

from data.users import UserData
from mocks.stubs import ME_ENDPOINT, REGISTER_ENDPOINT, AuthStubs

pytestmark = [pytest.mark.mock, pytest.mark.auth]


def test_token_goes_into_every_next_request(wiremock, mock_auth):
    """authenticate() кладёт токен в сессию - значит, профиль уйдёт уже с ним."""
    auth_api, user_api = mock_auth
    wiremock.add_stub(AuthStubs.login_ok())
    wiremock.add_stub(AuthStubs.me_requires_bearer())

    auth_api.authenticate(("mock@example.com", "SuperSecret123"))
    user_api.get_user_info()

    with_token = {
        "method": "GET",
        "urlPath": ME_ENDPOINT,
        "headers": {"Authorization": {"equalTo": "Bearer mock-access-token"}},
    }
    assert wiremock.count_requests(with_token) == 1


def test_registration_body_has_no_nulls(wiremock, mock_auth):
    """Поля модели со значением None не должны попасть в тело запроса."""
    auth_api, _ = mock_auth
    wiremock.add_stub(AuthStubs.register_ok())

    registration = UserData.registration_data()
    auth_api.register_user(registration)

    sent = wiremock.find_requests({
        "method": "POST",
        "urlPath": REGISTER_ENDPOINT,
    })

    assert len(sent) == 1
    assert json.loads(sent[0]["body"]) == {
        "email": registration.email,
        "password": registration.password,
        "full_name": registration.full_name,
    }
