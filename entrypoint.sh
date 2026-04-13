#!/bin/bash
set -e

echo "⏳ Ожидание доступности PostgreSQL..."

# Проверяем доступность БД
while ! pg_isready -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER"; do
    echo "  PostgreSQL недоступна, ждём..."
    sleep 2
done

echo "✓ PostgreSQL доступна"

# Инициализируем БД (создаём таблицы, если их нет)
echo "📦 Инициализация базы данных..."
python fedresurs_scraper/init_database.py

# Проверяем, задан ли спайдер
if [ -z "$SPIDER_NAME" ]; then
    echo "⚠️  SPIDER_NAME не определён"
    echo "Использование: docker-compose run scrapy (автоматически из env)"
    SPIDER_NAME="example"  # Спайдер по умолчанию
fi

echo "🕷️  Запуск паука: $SPIDER_NAME"

# Запускаем спайдер
exec scrapy crawl "$SPIDER_NAME"
