from pydantic import BaseModel, Field


class create_post_request(BaseModel):
    user: str 
    post: str


class post_response(BaseModel):
    status: str
    timestamp: str
    post_id: int