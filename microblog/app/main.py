#app/main.py
import logging
from fastapi import FastAPI, Depends, HTTPException, Header, UploadFile, File, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from pathlib import Path
from app import models, schemas, crud
from app.database import engine, Base, SessionLocal
import os

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Microblog Service", description="Backend for a corporate microblogging service")

# Настройка статических файлов и шаблонов
BASE_DIR = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

@app.on_event("startup")
async def startup() -> None:
    """Создаёт таблицы в базе данных и тестовых пользователей при запуске приложения."""
    async with engine.begin() as conn:
        logger.info("Создание таблиц в базе данных...")
        await conn.run_sync(Base.metadata.create_all)
        logger.info("Таблицы созданы.")

    async with SessionLocal() as db:
        # Проверка и создание тестовых пользователей
        for api_key, username in [("1", "user1"), ("test", "testuser")]:
            result = await db.execute(select(models.User).where(models.User.api_key == api_key))
            if not result.scalars().first():
                logger.info(f"Создание тестового пользователя с api_key: {api_key}")
                await crud.create_user(db, schemas.UserCreate(username=username, api_key=api_key))
            else:
                logger.info(f"Пользователь с api_key: {api_key} уже существует.")

async def get_db() -> AsyncSession:
    """Предоставляет асинхронную сессию базы данных."""
    async with SessionLocal() as session:
        yield session

async def get_current_user_id(api_key: str = Header(..., alias="api-key"), db: AsyncSession = Depends(get_db)) -> int:
    """Получает ID пользователя из api-key с проверкой в базе данных.
    Требуется заголовок api-key для всех эндпоинтов."""
    result = await db.execute(select(models.User).where(models.User.api_key == api_key))
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return user.id

# Кастомная обработка ошибок
@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Обрабатывает HTTP-ошибки в формате ТЗ."""
    logger.error(f"HTTP Error: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"result": False, "error_type": exc.__class__.__name__, "error_message": exc.detail}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Обрабатывает ошибки валидации в формате ТЗ."""
    logger.error(f"Validation Error: {str(exc)}")
    return JSONResponse(
        status_code=422,
        content={"result": False, "error_type": "ValidationError", "error_message": str(exc)}
    )

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request) -> HTMLResponse:
    """Отображает главную страницу SPA."""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/users", response_model=schemas.UserOut)
async def create_user(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)) -> schemas.UserOut:
    """Создаёт нового пользователя."""
    return await crud.create_user(db, user)

@app.post("/api/tweets", response_model=schemas.TweetResponse)
async def create_tweet(
    payload: schemas.TweetCreate,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
) -> dict:
    """Создаёт новый твит."""
    tweet = await crud.create_tweet(db, user_id, payload)
    return {"result": True, "tweet_id": tweet.id}

@app.delete("/api/tweets/{tweet_id}", response_model=schemas.StatusResponse)
async def delete_tweet(
    tweet_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
) -> dict:
    """Удаляет твит, если он принадлежит пользователю."""
    success = await crud.delete_tweet(db, tweet_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Tweet not found or unauthorized")
    return {"result": True}

@app.post("/api/users/{target_id}/follow", response_model=schemas.StatusResponse)
async def follow_user(
    target_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
) -> dict:
    """Подписывает пользователя на другого пользователя."""
    success = await crud.follow_user(db, user_id, target_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot follow user")
    return {"result": True}

@app.delete("/api/users/{target_id}/follow", response_model=schemas.StatusResponse)
async def unfollow_user(
    target_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
) -> dict:
    """Отписывает пользователя от другого пользователя."""
    success = await crud.unfollow_user(db, user_id, target_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot unfollow user")
    return {"result": True}

@app.post("/api/tweets/{tweet_id}/likes", response_model=schemas.StatusResponse)
async def like_post(
    tweet_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
) -> dict:
    """Добавляет лайк к твиту."""
    success = await crud.like_post(db, user_id, tweet_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot like post")
    return {"result": True}

@app.delete("/api/tweets/{tweet_id}/likes", response_model=schemas.StatusResponse)
async def unlike_post(
    tweet_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
) -> dict:
    """Убирает лайк с твита."""
    success = await crud.unlike_post(db, user_id, tweet_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot unlike post")
    return {"result": True}

@app.get("/api/tweets", response_model=schemas.FeedResponse)
async def get_feed(
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
) -> dict:
    """Возвращает ленту всех твитов."""
    tweets = await crud.get_all_tweets(db)
    return {"result": True, "tweets": tweets}

@app.get("/api/users/{user_id}/tweets", response_model=schemas.FeedResponse)
async def get_user_tweets(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
) -> dict:
    """Возвращает твиты конкретного пользователя, отсортированные по количеству лайков."""
    tweets = await crud.get_user_tweets(db, user_id)
    return {"result": True, "tweets": tweets}

@app.post("/api/medias", response_model=schemas.MediaResponse)
async def upload_media(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
) -> dict:
    """Загружает медиафайл и сохраняет его в базе данных."""
    file_path = f"static/media/{user_id}_{file.filename}"
    os.makedirs("static/media", exist_ok=True)
    with open(file_path, "wb") as f:
        f.write(await file.read())
    media = models.Media(file_path=file_path, user_id=user_id)
    db.add(media)
    await db.commit()
    await db.refresh(media)
    return {"result": True, "media_id": media.id}

@app.get("/api/users/me", response_model=schemas.UserProfileResponse)
async def get_user_profile(
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
) -> dict:
    user = await crud.get_user_profile(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "result": True,
        "user": {
            "id": user.id,
            "name": user.username,
            "followers": [{"id": u.id, "name": u.username} for u in user.followers],
            "following": [{"id": u.id, "name": u.username} for u in user.following]
        }
    }


@app.get("/api/users/{target_id}", response_model=schemas.UserProfileResponse)
async def get_other_user_profile(
        target_id: int,
        db: AsyncSession = Depends(get_db),
        _: int = Depends(get_current_user_id)  # только для проверки api-key
) -> dict:
    """Возвращает профиль другого пользователя по ID."""
    user = await crud.get_user_profile(db, target_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "result": True,
        "user": {
            "id": user.id,
            "name": user.username,
            "followers": [{"id": u.id, "name": u.username} for u in user.followers],
            "following": [{"id": u.id, "name": u.username} for u in user.following]
        }
    }


@app.get("/{full_path:path}")
async def serve_spa(request: Request, full_path: str) -> HTMLResponse:
    """Обслуживает SPA для всех остальных путей."""
    return templates.TemplateResponse("index.html", {"request": request})