#app/models.pyfrom sqlalchemy import Column, Integer, String, Text, ForeignKey, Table
from sqlalchemy import Column, Integer, String, Text, ForeignKey, Table
from sqlalchemy.orm import relationship
from .database import Base

# Таблица для связи многие-ко-многим для лайков
likes = Table(
    "likes",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("post_id", Integer, ForeignKey("posts.id"), primary_key=True)
)

# Модель Follow для связи подписчиков
class Follow(Base):
    __tablename__ = "follows"
    follower_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    followed_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    follower = relationship("User", foreign_keys=[follower_id], backref="following_rel")
    followed = relationship("User", foreign_keys=[followed_id], backref="followers_rel")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    api_key = Column(String(255), unique=True, index=True, nullable=True)
    posts = relationship("Post", back_populates="owner")
    media = relationship("Media", back_populates="user")
    following = relationship(
        "User",
        secondary="follows",
        primaryjoin=id == Follow.follower_id,
        secondaryjoin=id == Follow.followed_id,
        backref="followers",
        overlaps="follower,followed,following_rel,followers_rel"
    )
    liked_posts = relationship("Post", secondary=likes, back_populates="liked_by")

class Post(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100))
    content = Column(Text)
    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="posts")
    liked_by = relationship("User", secondary=likes, back_populates="liked_posts")
    media = relationship("Media", back_populates="post")

class Media(Base):
    __tablename__ = "media"
    id = Column(Integer, primary_key=True, index=True)
    file_path = Column(String(255))
    user_id = Column(Integer, ForeignKey("users.id"))
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=True)
    user = relationship("User", back_populates="media")
    post = relationship("Post", back_populates="media")