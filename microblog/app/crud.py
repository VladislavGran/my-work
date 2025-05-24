#crud.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, desc
from . import models, schemas

async def create_user(db: AsyncSession, user: schemas.UserCreate):
    db_user = models.User(username=user.username)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def create_tweet(db: AsyncSession, user_id: int, tweet: schemas.TweetCreate):
    db_post = models.Post(
        title=tweet.tweet_data[:100],
        content=tweet.tweet_data,
        image_url="https://fake.image/" + str(tweet.tweet_media_ids[0]) if tweet.tweet_media_ids else None,
        owner_id=user_id
    )
    db.add(db_post)
    await db.commit()
    await db.refresh(db_post)
    return db_post

async def delete_tweet(db: AsyncSession, post_id: int, user_id: int):
    result = await db.execute(
        select(models.Post).where(models.Post.id == post_id, models.Post.owner_id == user_id)
    )
    post = result.scalars().first()
    if post:
        await db.delete(post)
        await db.commit()
        return True
    return False

async def follow_user(db: AsyncSession, follower_id: int, followed_id: int):
    if follower_id == followed_id:
        return False
    follower = await db.get(models.User, follower_id)
    followed = await db.get(models.User, followed_id)
    if not follower or not followed or followed in follower.following:
        return False
    follower.following.append(followed)
    await db.commit()
    return True

async def unfollow_user(db: AsyncSession, follower_id: int, followed_id: int):
    follower = await db.get(models.User, follower_id)
    followed = await db.get(models.User, followed_id)
    if not follower or not followed or followed not in follower.following:
        return False
    follower.following.remove(followed)
    await db.commit()
    return True

async def like_post(db: AsyncSession, user_id: int, post_id: int):
    user = await db.get(models.User, user_id)
    post = await db.get(models.Post, post_id)
    if not user or not post or post in user.liked_posts:
        return False
    user.liked_posts.append(post)
    await db.commit()
    return True

async def unlike_post(db: AsyncSession, user_id: int, post_id: int):
    user = await db.get(models.User, user_id)
    post = await db.get(models.Post, post_id)
    if not user or not post or post not in user.liked_posts:
        return False
    user.liked_posts.remove(post)
    await db.commit()
    return True

async def get_following_feed(db: AsyncSession, user_id: int):
    user = await db.get(models.User, user_id)
    if not user or not user.following:
        return []
    following_ids = [u.id for u in user.following]
    result = await db.execute(
        select(models.Post, func.count(models.likes.c.user_id).label("likes_count"))
        .join(models.likes, models.Post.id == models.likes.c.post_id, isouter=True)
        .where(models.Post.owner_id.in_(following_ids))
        .group_by(models.Post.id)
        .order_by(desc("likes_count"))
    )
    return [post for post, _ in result.all()]
