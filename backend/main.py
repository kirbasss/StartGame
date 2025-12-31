from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import games, reports, users, batch

# Описание приложения (появится в Swagger)
app = FastAPI(
    title="StartGame API",
    description="Backend для игрового портала с отзывами, статьями, видео и аналитикой",
    version="1.0.0",
    openapi_url="/openapi.json",
    docs_url="/docs",      # Swagger UI
    redoc_url="/redoc"     # Альтернативная документация
)

# =========================================
# CORS
# =========================================
# Разрешаем запросы с локального frontend (React/Vue и т.д.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================================
# Подключаем роутеры
# =========================================
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(games.router, prefix="/games", tags=["games"])
app.include_router(reports.router, prefix="/reports", tags=["reports"])
app.include_router(batch.router)


# =========================================
# Приветственный эндпоинт
# =========================================
@app.get("/")
def read_root():
    return {
        "message": "Добро пожаловать в StartGame API!",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "OK"
    }

# запуск:
# uvicorn main:app --reload