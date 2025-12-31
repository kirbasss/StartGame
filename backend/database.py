from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

# =========================================
# Настройка подключения к базе данных
# =========================================

from dotenv import load_dotenv
import os
load_dotenv()
SQLALCHEMY_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:your_password@localhost/startgame_db"
)

# Создаём двигатель SQLAlchemy
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,           # проверяет соединение перед использованием
    pool_recycle=300,             # перезапускает соединения каждые 5 минут
    echo=False                    
)

# Создаём фабрику сессий
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# =========================================
# Зависимость для FastAPI (get_db)
# =========================================

def get_db() -> Generator[Session, None, None]:
    """
    Зависимость, которая предоставляет сессию БД для каждого запроса.
    Используется в эндпоинтах через Depends(get_db).
    Автоматически закрывает сессию после завершения запроса.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
