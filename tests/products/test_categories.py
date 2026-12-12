import uuid

import pytest
from pydantic import model_validator

from data.products import ProductData
from models.categories import CategoryResponse

pytestmark = [pytest.mark.products, pytest.mark.contract]

class TestCategories:
    def test_categories_get(self, api_manager):
        response = api_manager.categories_api.get_categories()
        categories = [CategoryResponse.model_validate(raw_category) for raw_category in response.json()]

        assert categories, "Категорий нет"
        assert all(category.slug for category in categories), (
            "У одной или нескольких категорий пустой slug"
)