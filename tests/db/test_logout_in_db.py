import pytest

from utils.marks import requires_db

pytestmark = [pytest.mark.db, pytest.mark.auth, requires_db]


def test_logout_revokes_refresh_tokens(api_manager, authenticated_user, db, ):
    user_id = authenticated_user.profile.id
    before = db.auth.get_refresh_tokens(user_id)

    assert before, "после входа у пользователя есть refresh-токен"
    assert all(token["revoked_at"] is None for token in before)

    api_manager.auth_api.logout()
    after = db.auth.get_refresh_tokens(user_id)

    assert all(token["revoked_at"] is not None for token in after)