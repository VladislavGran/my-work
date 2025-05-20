from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Обратная связь с моделью Tweet
    tweets = db.relationship('Tweet', back_populates='user', lazy=True)

    def __repr__(self):
        return f'<User {self.username}>'


class Tweet(db.Model):
    __tablename__ = 'tweets'

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(280), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Внешний ключ для связи с пользователем
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Обратная связь с моделью User
    user = db.relationship('User', back_populates='tweets')

    # Связь с медиафайлами, если они присутствуют
    media = db.relationship('Media', back_populates='tweet', lazy=True)

    def __repr__(self):
        return f'<Tweet {self.content}>'


class Media(db.Model):
    __tablename__ = 'media'

    id = db.Column(db.Integer, primary_key=True)
    file_url = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(50), nullable=False)
    tweet_id = db.Column(db.Integer, db.ForeignKey('tweets.id'), nullable=False)

    # Обратная связь с моделью Tweet
    tweet = db.relationship('Tweet', back_populates='media')

    def __repr__(self):
        return f'<Media {self.file_url}>'


class Like(db.Model):
    __tablename__ = 'likes'

    id = db.Column(db.Integer, primary_key=True)
    tweet_id = db.Column(db.Integer, db.ForeignKey('tweets.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    tweet = db.relationship('Tweet', backref='likes', lazy=True)
    user = db.relationship('User', backref='likes', lazy=True)

    def __repr__(self):
        return f'<Like user_id={self.user_id} tweet_id={self.tweet_id}>'


class Follow(db.Model):
    __tablename__ = 'follows'

    id = db.Column(db.Integer, primary_key=True)
    follower_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    followed_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    follower = db.relationship('User', foreign_keys=[follower_id], backref='following', lazy=True)
    followed = db.relationship('User', foreign_keys=[followed_id], backref='followers', lazy=True)

    def __repr__(self):
        return f'<Follow follower_id={self.follower_id} followed_id={self.followed_id}>'
