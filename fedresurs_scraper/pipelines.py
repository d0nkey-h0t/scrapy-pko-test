import logging
import threading
import asyncio
from concurrent.futures import CancelledError
from datetime import datetime

from sqlalchemy import text
from tenacity import retry, stop_after_attempt, wait_fixed, retry_if_exception_type
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.exc import OperationalError, DBAPIError

from .models import BankruptcyRecord

logger = logging.getLogger(__name__)
logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)

def _start_background_loop(loop):
    asyncio.set_event_loop(loop)
    loop.run_forever()

class SQLAlchemyAsyncPipeline:
    def __init__(self, db_url, crawler=None):
        self.db_url = db_url
        self.crawler = crawler
        self.engine = None
        self.async_session = None
        self.loop = asyncio.new_event_loop()
        self.loop_thread = threading.Thread(target=_start_background_loop, args=(self.loop,), daemon=True)

    @classmethod
    def from_crawler(cls, crawler):
        db_url = crawler.settings.get('DATABASE_URL')
        inst = cls(db_url, crawler=crawler)
        inst.crawler = crawler
        return inst

    def open_spider(self):
        self.loop_thread.start()
        """Используем retry для инициализации движка""" 
        coro = self._init_engine_with_retry()
        fut = asyncio.run_coroutine_threadsafe(coro, self.loop)
        fut.result()  # Ждём завершения с повторными попытками

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_fixed(10),
        retry=retry_if_exception_type((OperationalError,)),
        reraise=True
    )
    async def _init_engine_with_retry(self):
        """Повторяем попытки подключения к БД при старте"""
        logger.info('Попытка подключения к PostgreSQL (с повторами)...')
        self.engine = create_async_engine(self.db_url, echo=False, future=True)
        self.async_session = async_sessionmaker(self.engine, expire_on_commit=False)
        
        # Проверим подключение — выполним простой запрос
        async with self.engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        logger.info("Успешно подключено к PostgreSQL")

    def close_spider(self):
        logger.info("Закрытие паука: завершение работы с БД...")
        coro = self._shutdown()
        fut = asyncio.run_coroutine_threadsafe(coro, self.loop)
        try:
            fut.result(timeout=30)
        except (CancelledError, Exception) as error:
            logger.exception(f"Ошибка при завершении работы с БД: {error}")

        if self.loop_thread.is_alive():
            self.loop.call_soon_threadsafe(self.loop.stop)
            self.loop_thread.join(timeout=2)

    async def _shutdown(self):
        if self.engine:
            await self.engine.dispose()
            logger.info("Асинхронный движок SQLAlchemy закрыт.")

    async def process_item(self, item):
        coro = self._insert_item_with_retry(dict(item))
        fut = asyncio.run_coroutine_threadsafe(coro, self.loop)
        try:
            new_id = fut.result()
            item["id"] = new_id
        except Exception as error:
            logger.error(f"Обработка элемента не удалась: {error}")
        return item

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_fixed(2),
        retry=retry_if_exception_type((OperationalError, DBAPIError)),
        reraise=True
    )
    async def _insert_item_with_retry(self, item_dict):
        """Вставка с повторением при ошибках подключения или конфликтах"""
        async with self.async_session() as session:
            logger.info(f'Обработка элемента {item_dict.get("inn")}')
            async with session.begin():
                stmt = pg_insert(BankruptcyRecord.__table__).values(
                    inn=item_dict.get("inn"),
                    case_number=item_dict.get("case_number"),
                    publish_date=item_dict.get("publish_date"),
                )

                do_update_stmt = stmt.on_conflict_do_update(
                    index_elements=['inn'],
                    set_={
                        'publish_date': stmt.excluded.publish_date,
                        'updated_at': datetime.now(),
                    }
                ).returning(BankruptcyRecord.__table__.c.id)

                res = await session.execute(do_update_stmt)
                new_id = res.scalar_one()
                logger.info(f"Элемент с INN {item_dict.get('inn')} обработан, ID={new_id}")
                return new_id