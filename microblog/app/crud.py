from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, desc, select, join
from . import models, schemas



#create user
async def create_user(db: AsyncSession, user: schemas.UserCreate):
    db_user = models.User(username=user.username)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def get_user(db: AsyncSession, user_id: int):
    result = await db.execute(select(models.User).filter(models.User.id == user_id))
    return result.scalars().first()


#create post
async def create_post(db: AsyncSession, user_id: int, post: schemas.PostCreate):
    db_post = models.Post(
        title=post.title,
        content=post.content,
        image_url=post.image_url,
        owner_id=user_id
    )
    db.add(db_post)
    await db.commit()
    await db.refresh(db_post)
    return db_post


async def get_posts(db: AsyncSession):
    result = await db.execute(select(models.Post))
    return result.scalars().all()


#delete post
async def delete_post(db: AsyncSession, post_id: int, user_id: int):
    result = await db.execute(
        select(models.Post).where(models.Post.id == post_id, models.Post.owner_id == user_id)
    )
    post = result.scalars().first()
    if post:
        await db.delete(post)
        await db.commit()
        return True
    return False


#follow user
async def follow_user(db: AsyncSession, follower_id: int, followed_id: int):
    result = await db.execute(select(models.User).where(models.User.id == follower_id))
    follower = result.scalars().first()
    result = await db.execute(select(models.User).where(models.User.id == followed_id))
    followed = result.scalars().first()

    if not follower or not followed or followed in follower.following:
        return False

    follower.following.append(followed)
    await db.commit()
    return True


#unfollow user
async def unfollow_user(db: AsyncSession, follower_id: int, followed_id: int):
    result = await db.execute(select(models.User).where(models.User.id == follower_id))
    follower = result.scalars().first()
    result = await db.execute(select(models.User).where(models.User.id == followed_id))
    followed = result.scalars().first()

    if not follower or not followed or followed not in follower.following:
        return False

    follower.following.remove(followed)
    await db.commit()
    return True


#like post
async def like_post(db: AsyncSession, user_id: int, post_id: int):
    user = await db.get(models.User, user_id)
    post = await db.get(models.Post, post_id)

    if not user or not post or post in user.liked_posts:
        return False

    user.liked_posts.append(post)
    await db.commit()
    return True


#unlike post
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
    if not user:
        return []

    following_ids = [u.id for u in user.following]

    if not following_ids:
        return []

    stmt = (
        select(models.Post, func.count(models.likes.c.user_id).label("likes_count"))
        .join(models.likes, models.Post.id == models.likes.c.post_id, isouter=True)
        .where(models.Post.owner_id.in_(following_ids))
        .group_by(models.Post.id)
        .order_by(desc("likes_count"))
    )

    result = await db.execute(stmt)
    posts_with_likes = result.all()
    return [post for post, _ in posts_with_likes]