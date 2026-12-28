from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

class ReviewCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rating: int = Field(ge=5, le=100)
    name: str = Field(min_length=1, max_length=200)

class ReviewUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rating: int = Field(default=None, ge=5, le=100)
    name: str = Field(default=None, min_length=1, max_length=200)