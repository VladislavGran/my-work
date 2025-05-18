from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from . import models, schemas

async def create_user(db: AsyncSession, user: schemas.UserCreate):
    db_user = models.User(username=user.username)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def get_user(db: AsyncSession, user_id: int):
    result = await db.execute(select(models.User).filter(models.User.id == user_id))
    return result.scalars().first()

async def create_post(db: AsyncSession, user_id: int, post: schemas.PostCreate):
    db_post = models.Post(title=post.title, content=post.content, owner_id=user_id)
    db.add(db_post)
    await db.commit()
    await db.refresh(db_post)
    return db_post

async def get_posts(db: AsyncSession):
    result = await db.execute(select(models.Post))
    return result.scalars().all()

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
