from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

class ReviewCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rating: int | None = Field(ge=1, le=5)
    text: str | None = Field(min_length=1, max_length=200)

class ReviewUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rating: int | None = Field(default=None, ge=1, le=5)
    text: str | None = Field(default=None, min_length=1, max_length=200)

class ReviewResponse(BaseModel):
    """Отзыв в ответе стенда."""

    id: UUID
    product_id: UUID
    user_id: UUID
    user_name: str
    rating: int
    text: str
    is_seed: bool
    created_at: datetime
    updated_at: datetime


class ReviewsPage(BaseModel):
    """Страница отзывов: GET /api/v1/products/{product_id}/reviews."""

    items: list[ReviewResponse]
    total: int
    page: int
    size: int
    pages: int

class StrictReviewResponse(ReviewResponse):
    model_config = ConfigDict(extra="forbid")