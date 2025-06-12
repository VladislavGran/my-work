#app/crud.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql import insert, delete
from sqlalchemy.orm import joinedload
from app import models, schemas
from typing import List, Optional

async def create_user(db: AsyncSession, user: schemas.UserCreate) -> models.User:
    db_user = models.User(username=user.username, api_key=user.api_key)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def create_tweet(db: AsyncSession, user_id: int, payload: schemas.TweetCreate) -> models.Post:
    db_post = models.Post(content=payload.tweet_data, owner_id=user_id)
    db.add(db_post)
    await db.commit()  # Сначала сохраняем пост, чтобы получить id
    await db.refresh(db_post)
    if payload.tweet_media_ids:
        result = await db.execute(select(models.Media).where(models.Media.id.in_(payload.tweet_media_ids)))
        media = result.scalars().all()
        for m in media:
            m.post_id = db_post.id
        await db.commit()  # Фиксируем изменения post_id
    await db.refresh(db_post)  # Обновляем пост с учётом связанных медиа
    return db_post

async def delete_tweet(db: AsyncSession, tweet_id: int, user_id: int) -> bool:
    result = await db.execute(select(models.Post).where(models.Post.id == tweet_id, models.Post.owner_id == user_id))
    tweet = result.scalars().first()
    if not tweet:
        return False
    await db.delete(tweet)
    await db.commit()
    return True

async def follow_user(db: AsyncSession, user_id: int, target_id: int) -> bool:
    if user_id == target_id:
        return False
    result = await db.execute(select(models.User).where(models.User.id == target_id))
    target = result.scalars().first()
    if not target:
        return False
    follow = models.Follow(follower_id=user_id, followed_id=target_id)
    db.add(follow)
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        return False
    return True

async def unfollow_user(db: AsyncSession, user_id: int, target_id: int) -> bool:
    result = await db.execute(
        select(models.Follow).where(models.Follow.follower_id == user_id, models.Follow.followed_id == target_id)
    )
    follow = result.scalars().first()
    if not follow:
        return False
    await db.delete(follow)
    await db.commit()
    return True

async def like_post(db: AsyncSession, user_id: int, post_id: int) -> bool:
    result = await db.execute(select(models.Post).where(models.Post.id == post_id))
    post = result.scalars().first()
    if not post:
        return False

    stmt = insert(models.likes).values(user_id=user_id, post_id=post_id)
    try:
        await db.execute(stmt)
        await db.commit()
    except Exception:
        await db.rollback()
        return False
    return True

async def unlike_post(db: AsyncSession, user_id: int, post_id: int) -> bool:
    stmt = delete(models.likes).where(
        models.likes.c.user_id == user_id,
        models.likes.c.post_id == post_id
    )
    try:
        await db.execute(stmt)
        await db.commit()
    except Exception:
        await db.rollback()
        return False
    return True

async def get_all_tweets(db: AsyncSession) -> List[dict]:
    # Получаем все твиты
    result = await db.execute(
        select(models.Post)
        .options(
            joinedload(models.Post.owner),
            joinedload(models.Post.liked_by),
            joinedload(models.Post.media)
        )
    )
    tweets = result.unique().scalars().all()

    # Формируем ответ
    return [
        {
            "id": tweet.id,
            "content": tweet.content,
            "attachments": [m.file_path for m in tweet.media] if tweet.media else [],
            "author": {"id": tweet.owner.id, "name": tweet.owner.username},
            "likes": [{"user_id": user.id, "name": user.username} for user in tweet.liked_by]
        }
        for tweet in tweets
    ]

from sqlalchemy import func

async def get_user_tweets(db: AsyncSession, user_id: int) -> List[dict]:
    result = await db.execute(
        select(models.Post)
        .where(models.Post.owner_id == user_id)
        .options(
            joinedload(models.Post.owner),
            joinedload(models.Post.liked_by),
            joinedload(models.Post.media)
        )
        .order_by(func.count(models.likes.c.user_id).desc())
        .join(models.likes, models.Post.id == models.likes.c.post_id, isouter=True)
        .group_by(models.Post.id)
    )
    tweets = result.unique().scalars().all()

    return [
        {
            "id": tweet.id,
            "content": tweet.content,
            "attachments": [m.file_path for m in tweet.media] if tweet.media else [],
            "author": {"id": tweet.owner.id, "name": tweet.owner.username},
            "likes": [{"user_id": user.id, "name": user.username} for user in tweet.liked_by]
        }
        for tweet in tweets
    ]


async def get_user_profile(db: AsyncSession, user_id: int) -> Optional[models.User]:
    result = await db.execute(
        select(models.User)
        .where(models.User.id == user_id)
        .options(
            joinedload(models.User.followers).joinedload(models.User.following),
            joinedload(models.User.following).joinedload(models.User.followers)
        )
    )
    return result.scalars().first()