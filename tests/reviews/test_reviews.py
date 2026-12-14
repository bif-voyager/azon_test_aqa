import pytest
from utils.marks import requires_admin

pytestmark = [pytest.mark.reviews, pytest.mark.regression, requires_admin]

