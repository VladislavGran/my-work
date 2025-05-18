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
