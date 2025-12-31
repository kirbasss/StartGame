from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Form
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import csv
import io
import os

from database import get_db
from models import (
    User, Author, Game, Genre, Platform, GameGenre, GamePlatform,
    ContentItem, Article, Video, Review, Comment, Subscription
)
from schemas import (
    UserCreate, AuthorCreate, GameCreate, GenreCreate, PlatformCreate,
    GameGenreCreate, GamePlatformCreate, ArticleCreate, VideoCreate,
    ReviewCreate, CommentCreate, SubscriptionCreate, ContentItemCreate
)

router = APIRouter(prefix="/batch", tags=["batch-import"])

# Универсальная функция батчевой загрузки
def process_batch(
    db: Session,
    items: List[Dict[str, Any]],
    model_class,
    create_schema_class
) -> Dict[str, Any]:
    successful = 0
    errors = []

    for idx, item_data in enumerate(items, start=1):
        try:
            # Валидация через Pydantic
            item = create_schema_class(**item_data)
            db_item = model_class(**item.model_dump())
            db.add(db_item)
            db.commit()
            db.refresh(db_item)  # обновляем id
            successful += 1
        except Exception as e:
            db.rollback()
            errors.append({
                "row": idx,
                "data": item_data,
                "error": str(e)
            })

    return {
        "successful": successful,
        "failed": len(errors),
        "errors": errors
    }

# -------------------------- GAMES --------------------------
@router.post("/games")
async def batch_games(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[GameCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = Game
        schema_class = GameCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = Game
        schema_class = GameCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)

# -------------------------- REVIEWS --------------------------
@router.post("/reviews")
async def batch_reviews(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[ReviewCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = Review
        schema_class = ReviewCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = Review
        schema_class = ReviewCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)

# -------------------------- ARTICLES --------------------------
@router.post("/articles")
async def batch_articles(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[ArticleCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = Article
        schema_class = ArticleCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = Article
        schema_class = ArticleCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)

# -------------------------- USERS --------------------------
@router.post("/users")
async def batch_users(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[UserCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = User
        schema_class = UserCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = User
        schema_class = UserCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)

# -------------------------- COMMENTS --------------------------
@router.post("/comments")
async def batch_comments(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[CommentCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = Comment
        schema_class = CommentCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = Comment
        schema_class = CommentCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)

# -------------------------- AUTHORS --------------------------
@router.post("/authors")
async def batch_authors(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[AuthorCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = Author
        schema_class = AuthorCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = Author
        schema_class = AuthorCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)


# -------------------------- GENRES --------------------------
@router.post("/genres")
async def batch_genres(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[GenreCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = Genre
        schema_class = GenreCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = Genre
        schema_class = GenreCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)


# -------------------------- PLATFORMS --------------------------
@router.post("/platforms")
async def batch_platforms(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[PlatformCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = Platform
        schema_class = PlatformCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = Platform
        schema_class = PlatformCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)


# -------------------------- VIDEOS --------------------------
@router.post("/videos")
async def batch_videos(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[VideoCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = Video
        schema_class = VideoCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = Video
        schema_class = VideoCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)


# -------------------------- SUBSCRIPTIONS --------------------------
@router.post("/subscriptions")
async def batch_subscriptions(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[SubscriptionCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = Subscription
        schema_class = SubscriptionCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = Subscription
        schema_class = SubscriptionCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)


# -------------------------- CONTENT_ITEMS --------------------------
@router.post("/content-items")
async def batch_content_items(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[ContentItemCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = ContentItem
        schema_class = ContentItemCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = ContentItem
        schema_class = ContentItemCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)


# -------------------------- GAME_GENRES --------------------------
@router.post("/game-genres")
async def batch_game_genres(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[GameGenreCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = GameGenre
        schema_class = GameGenreCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = GameGenre
        schema_class = GameGenreCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)


# -------------------------- GAME_PLATFORMS --------------------------
@router.post("/game-platforms")
async def batch_game_platforms(
    file: Optional[UploadFile] = File(None),
    json_data: Optional[List[GamePlatformCreate]] = None,
    db: Session = Depends(get_db)
):
    if file and json_data:
        raise HTTPException(400, "Отправьте либо файл CSV, либо JSON-массив")
    if file:
        if not file.filename.endswith('.csv'):
            raise HTTPException(400, "Файл должен быть CSV")
        content = await file.read()
        reader = csv.DictReader(io.StringIO(content.decode('utf-8')))
        items = [row for row in reader]
        model_class = GamePlatform
        schema_class = GamePlatformCreate
    elif json_data:
        items = [item.model_dump() for item in json_data]
        model_class = GamePlatform
        schema_class = GamePlatformCreate
    else:
        raise HTTPException(400, "Нет данных: отправьте файл или JSON")

    return process_batch(db, items, model_class, schema_class)

# -------------------------- БАТЧ ДЛЯ ВСЕХ ТАБЛИЦ ИЗ ПАПКИ --------------------------
@router.post("/all-from-folder")
async def batch_all_from_folder(
    folder_path: str = Form(...),  # путь к папке на сервере
    db: Session = Depends(get_db)
):
    """
    Загружает все CSV из указанной папки на сервере (для админа/разработки).
    Путь должен быть доступен на сервере (локально или в контейнере).
    """
    if not os.path.isdir(folder_path):
        raise HTTPException(400, "Папка не найдена или недоступна")

    # Порядок загрузки
    tables = [
        ('users', User, UserCreate),
        ('authors', Author, AuthorCreate),
        ('genres', Genre, GenreCreate),
        ('platforms', Platform, PlatformCreate),
        ('games', Game, GameCreate),
        ('game_genres', GameGenre, GameGenreCreate),
        ('game_platforms', GamePlatform, GamePlatformCreate),
        ('content_items', ContentItem, ContentItemCreate),
        ('articles', Article, ArticleCreate),
        ('videos', Video, VideoCreate),
        ('reviews', Review, ReviewCreate),
        ('comments', Comment, CommentCreate),
        ('subscriptions', Subscription, SubscriptionCreate)
    ]

    results = {}
    for table_name, model_class, schema_class in tables:
        csv_path = os.path.join(folder_path, f"{table_name}.csv")
        if not os.path.isfile(csv_path):
            results[table_name] = {"error": "CSV-файл не найден"}
            continue

        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                items = [row for row in reader]
            result = process_batch(db, items, model_class, schema_class)
            results[table_name] = result
        except Exception as e:
            results[table_name] = {"error": str(e)}

    return {"results": results}