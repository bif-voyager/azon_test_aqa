import pytest
from utils.marks import requires_admin
from data.reviews import ReviewData

pytestmark = [pytest.mark.reviews, pytest.mark.regression, requires_admin]

class TestReviews:

    @pytest.mark.negative
    def test_extra_field_rejected(self, api_manager, authenticated_user, created_product):
        review = api_manager.reviews_api.create_review(created_product.id, ReviewData.review_with_extra_field(), expected_status=422)

        assert review.response.json()["detail"][0]["type"] == "extra_forbidden"
