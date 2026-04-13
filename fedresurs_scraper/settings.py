from dotenv import load_dotenv
import os
import json
import logging

load_dotenv()

logger = logging.getLogger(__name__)

# Proxies
PROXY_LIST = json.loads(str(os.getenv('PROXY_LIST')))
# ROTATING_PROXY_PAGE_RETRY_TIMES = 5    # сколько попыток на страницу с одним прокси
# ROTATING_PROXY_BACKOFF_BASE = 30      # backoff для повторов (сек)
# ROTATING_PROXY_BACKOFF_CAP = 300
# ROTATING_PROXY_CLOSE_SPIDER = False   # закрывать паука при исчерпании прокси
# ROTATING_PROXY_BAN_STATUS_CODES = [403, 429]

# User agents
USER_AGENT_LIST = json.loads(str(os.getenv('USER_AGENT_LIST')))

# DB settings
DB_USER = os.getenv('DB_USER')
DB_PASSWORD = os.getenv('DB_PASSWORD')
DB_HOST = os.getenv('DB_HOST')
DB_PORT = os.getenv('DB_PORT')
DB_NAME = os.getenv('DB_NAME')
DATABASE_URL = f"postgresql+asyncpg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Log settings
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s [%(levelname)s] %(message)s'
LOG_DATEFORMAT = '%Y-%m-%d %H:%M:%S'
LOG_FILE = 'logs/scrapy.log'

# Retry settings
RETRY_ENABLED = True
RETRY_TIMES = 3  # Number of retry attempts
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]  # HTTP codes to retry
RETRY_PRIORITY_ADJUST = -1  # Priority adjustment for retried requests

ITEM_PIPELINES = {
    'fedresurs_scraper.pipelines.SQLAlchemyAsyncPipeline': 300,
}
DOWNLOADER_MIDDLEWARES = {
    # 'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
    # 'scrapy_user_agents.middlewares.RandomUserAgentMiddleware': 400,
    # 'rotating_proxies.middlewares.RotatingProxyMiddleware': 610,
    # 'rotating_proxies.middlewares.BanDetectionMiddleware': 620,
    # 'scrapy.downloadermiddlewares.retry.RetryMiddleware': 550,
    'fedresurs_scraper.middlewares.RandomHeaderMiddleware': 400,
    'fedresurs_scraper.middlewares.RotateProxyMiddleware': 740,
}

ROBOTSTXT_OBEY = True
USER_AGENT = 'Mozilla/5.0 (compatible; fedresurs-scraper/1.0)'
SPIDER_MODULES = ['fedresurs_scraper.spiders']
# JOBDIR = 'jobs'
