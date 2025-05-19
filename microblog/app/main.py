from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app import models, schemas, crud
from app.database import engine, Base, SessionLocal

app = FastAPI()

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    async with SessionLocal() as session:
        yield session

@app.post("/users/", response_model=schemas.UserOut)
async def create_user(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_user(db, user)

@app.post("/users/{user_id}/posts/", response_model=schemas.PostOut)
async def create_post(user_id: int, post: schemas.PostCreate, db: AsyncSession = Depends(get_db)):
    db_user = await crud.get_user(db, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    return await crud.create_post(db, user_id, post)

@app.get("/posts/", response_model=list[schemas.PostOut])
async def read_posts(db: AsyncSession = Depends(get_db)):
    return await crud.get_posts(db)

@app.delete("/users/{user_id}/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(user_id: int, post_id: int, db: AsyncSession = Depends(get_db)):
    deleted = await crud.delete_post(db, post_id, user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Post not found or not authorized")
    return


@app.post("/users/{user_id}/follow/{target_id}")
async def follow(user_id: int, target_id: int, db: AsyncSession = Depends(get_db)):
    success = await crud.follow_user(db, user_id, target_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot follow this user")
    return {"detail": "Followed successfully"}

@app.delete("/users/{user_id}/unfollow/{target_id}")
async def unfollow(user_id: int, target_id: int, db: AsyncSession = Depends(get_db)):
    success = await crud.unfollow_user(db, user_id, target_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot unfollow this user")
    return {"detail": "Unfollowed successfully"}


@app.post("/posts/{post_id}/like/{user_id}")
async def like_post(post_id: int, user_id: int, db: AsyncSession = Depends(get_db)):
    success = await crud.like_post(db, user_id, post_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot like this post")
    return {"detail": "Post liked"}

@app.delete("/posts/{post_id}/unlike/{user_id}")
async def unlike_post(post_id: int, user_id: int, db: AsyncSession = Depends(get_db)):
    success = await crud.unlike_post(db, user_id, post_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot unlike this post")
    return {"detail": "Post unliked"}





@app.get("/feed/{user_id}", response_model=list[schemas.PostOut])
async def get_feed(user_id: int, db: AsyncSession = Depends(get_db)):
    return await crud.get_following_feed(db, user_id)
