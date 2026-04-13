from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv
from models import Base

load_dotenv()

# Переменные окружения для подключения
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "pko_db")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)

def init_db():
    """Инициализирует БД (создаёт таблицы)"""
    print(f"Подключение к базе данных по адресу: {DATABASE_URL}")

    print("📦 Импортирую модели...")
    from models import BankruptcyRecord
    print(f"✓ Найдены модели: {list(Base.metadata.tables.keys())}")

    print("🔧 Создаю таблицы...")
    Base.metadata.create_all(bind=engine)

    # Проверка
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"✓ Таблицы созданы: {tables}\n")

    print("✓ База данных инициализирована")

if __name__ == "__main__":
    init_db()
