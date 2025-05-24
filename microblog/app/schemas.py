#schemas.py
from pydantic import BaseModel
from typing import List, Optional

class TweetSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Tweet

class MediaSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Media

class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
