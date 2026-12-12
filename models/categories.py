from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

class CategoryResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    description: str | None
    is_seed: bool