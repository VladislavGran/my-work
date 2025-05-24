#schemas.py
from pydantic import BaseModel
from typing import List, Optional

class TweetCreate(BaseModel):
    tweet_data: str
    tweet_media_ids: Optional[List[int]] = []

class TweetOut(BaseModel):
    id: int
    title: str
    content: str
    image_url: Optional[str] = None

    class Config:
        orm_mode = True

class UserCreate(BaseModel):
    username: str

class UserOut(BaseModel):
    id: int
    username: str

    class Config:
        orm_mode = True

class FeedResponse(BaseModel):
    result: bool
    feed: List[TweetOut]
