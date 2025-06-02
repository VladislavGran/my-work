#app/schemas.py
from pydantic import BaseModel
from typing import List, Optional

class UserCreate(BaseModel):
    username: str
    api_key: str

class UserOut(BaseModel):
    id: int
    username: str
    api_key: str

    class Config:
        from_attributes = True

class TweetCreate(BaseModel):
    tweet_data: str
    tweet_media_ids: Optional[List[int]] = []

class TweetOut(BaseModel):
    id: int
    content: str
    attachments: List[str]
    author: dict  # {"id": int, "name": str}
    likes: List[dict]  # [{"user_id": int, "name": str}]

    class Config:
        from_attributes = True

class FeedResponse(BaseModel):
    result: bool
    tweets: List[TweetOut]

class MediaResponse(BaseModel):
    result: bool
    media_id: int

class StatusResponse(BaseModel):
    result: bool

class UserProfile(BaseModel):
    id: int
    name: str
    followers: List[dict]  # [{"id": int, "name": str}]
    following: List[dict]  # [{"id": int, "name": str}]

class UserProfileResponse(BaseModel):
    result: bool
    user: UserProfile

class TweetResponse(BaseModel):
    result: bool
    tweet_id: int