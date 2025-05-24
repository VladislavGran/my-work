#main.py
from fastapi import FastAPI, Depends, HTTPException, Header, UploadFile, File, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import JSONResponse
from pathlib import Path
from app import models, schemas, crud
from app.database import engine, Base, SessionLocal
import os

app = FastAPI()

# Настройка статических файлов и шаблонов
BASE_DIR = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    async with SessionLocal() as session:
        yield session

def get_current_user_id(api_key: str = Header(...)):
    return int(api_key)

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})




@app.post("/api/users", response_model=schemas.UserOut)
async def create_user(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_user(db, user)

@app.post("/api/tweets")
async def create_tweet(
    payload: schemas.TweetCreate,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    tweet = await crud.create_tweet(db, user_id, payload)
    return {"result": True, "tweet_id": tweet.id}

@app.delete("/api/tweets/{tweet_id}")
async def delete_tweet(
    tweet_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    success = await crud.delete_tweet(db, tweet_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Tweet not found or unauthorized")
    return {"result": True}

@app.post("/api/follow/{target_id}")
async def follow_user(
    target_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    success = await crud.follow_user(db, user_id, target_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot follow user")
    return {"result": True}

@app.post("/api/unfollow/{target_id}")
async def unfollow_user(
    target_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    success = await crud.unfollow_user(db, user_id, target_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot unfollow user")
    return {"result": True}

@app.post("/api/like/{tweet_id}")
async def like_post(
    tweet_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    success = await crud.like_post(db, user_id, tweet_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot like post")
    return {"result": True}

@app.post("/api/unlike/{tweet_id}")
async def unlike_post(
    tweet_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    success = await crud.unlike_post(db, user_id, tweet_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot unlike post")
    return {"result": True}

@app.get("/api/feed", response_model=schemas.FeedResponse)
async def get_feed(
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    feed = await crud.get_following_feed(db, user_id)
    return {"result": True, "feed": feed}

@app.post("/api/media")
async def upload_media(file: UploadFile = File(...)):
    return {"result": True, "media_id": 1}


@app.get("/{full_path:path}")
async def serve_spa(request: Request, full_path: str):
    return templates.TemplateResponse("index.html", {"request": request})