from typing import Optional
from pydantic import BaseModel


class Post(BaseModel):
    id: int
    user: str
    post: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

