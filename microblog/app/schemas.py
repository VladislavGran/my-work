from app import ma
from app.models import Tweet, Media, User

class TweetSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Tweet

class MediaSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Media

class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
