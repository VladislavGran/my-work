from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, desc
from typing import List, Optional
from . import models, schemas

async def create_user(db: AsyncSession, user: schemas.UserCreate) -> models.User:
    """Создаёт нового пользователя."""
    db_user = models.User(username=user.username, api_key=user.api_key)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def create_tweet(db: AsyncSession, user_id: int, tweet: schemas.TweetCreate) -> models.Post:
    """Создаёт новый твит для пользователя."""
    db_post = models.Post(
        title=tweet.tweet_data[:100],
        content=tweet.tweet_data,
        owner_id=user_id
    )
    db.add(db_post)
    await db.commit()
    await db.refresh(db_post)
    # Связываем медиа с твитом
    if tweet.tweet_media_ids:
        for media_id in tweet.tweet_media_ids:
            media = await db.get(models.Media, media_id)
            if media and media.user_id == user_id:
                media.post_id = db_post.id
        await db.commit()
    return db_post

async def delete_tweet(db: AsyncSession, post_id: int, user_id: int) -> bool:
    """Удаляет твит, если он принадлежит пользователю."""
    result = await db.execute(
        select(models.Post).where(models.Post.id == post_id, models.Post.owner_id == user_id)
    )
    post = result.scalars().first()
    if post:
        await db.delete(post)
        await db.commit()
        return True
    return False

async def follow_user(db: AsyncSession, follower_id: int, followed_id: int) -> bool:
    """Подписывает пользователя на другого пользователя."""
    if follower_id == followed_id:
        return False
    follower = await db.get(models.User, follower_id)
    followed = await db.get(models.User, followed_id)
    if not follower or not followed or followed in follower.following:
        return False
    follower.following.append(followed)
    await db.commit()
    return True

async def unfollow_user(db: AsyncSession, follower_id: int, followed_id: int) -> bool:
    """Отписывает пользователя от другого пользователя."""
    follower = await db.get(models.User, follower_id)
    followed = await db.get(models.User, followed_id)
    if not follower or not followed or followed not in follower.following:
        return False
    follower.following.remove(followed)
    await db.commit()
    return True

async def like_post(db: AsyncSession, user_id: int, post_id: int) -> bool:
    """Добавляет лайк к твиту."""
    user = await db.get(models.User, user_id)
    post = await db.get(models.Post, post_id)
    if not user or not post or post in user.liked_posts:
        return False
    user.liked_posts.append(post)
    await db.commit()
    return True

async def unlike_post(db: AsyncSession, user_id: int, post_id: int) -> bool:
    """Убирает лайк с твита."""
    user = await db.get(models.User, user_id)
    post = await db.get(models.Post, post_id)
    if not user or not post or post not in user.liked_posts:
        return False
    user.liked_posts.remove(post)
    await db.commit()
    return True

async def get_following_feed(db: AsyncSession, user_id: int) -> List[dict]:
    """Получает ленту твитов от пользователей, на которых подписан пользователь."""
    user = await db.get(models.User, user_id)
    if not user or not user.following:
        return []
    following_ids = [u.id for u in user.following]
    result = await db.execute(
        select(models.Post, func.count(models.likes.c.user_id).label("likes_count"))
        .join(models.likes, models.Post.id == models.likes.c.post_id, isouter=True)
        .join(models.User, models.Post.owner_id == models.User.id)
        .where(models.Post.owner_id.in_(following_ids))
        .group_by(models.Post.id)
        .order_by(desc("likes_count"))
    )
    tweets = []
    for post, _ in result.all():
        like_result = await db.execute(
            select(models.User).join(models.likes).where(models.likes.c.post_id == post.id)
        )
        likes = [{"user_id": u.id, "name": u.username} for u in like_result.scalars().all()]
        media_result = await db.execute(
            select(models.Media).where(models.Media.post_id == post.id)
        )
        attachments = [m.file_path for m in media_result.scalars().all()]
        tweets.append({
            "id": post.id,
            "content": post.content,
            "attachments": attachments,
            "author": {"id": post.owner.id, "name": post.owner.username},
            "likes": likes
        })
    return tweets

async def get_user_profile(db: AsyncSession, user_id: int) -> Optional[models.User]:
    """Получает профиль пользователя по ID."""
    return await db.get(models.User, user_id)