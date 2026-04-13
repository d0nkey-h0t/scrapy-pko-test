import scrapy
import pandas as pd
from urllib.parse import urlencode
from dateutil import parser
import os
from dotenv import load_dotenv

from ..items import BankruptcyItem

load_dotenv()

class FedresursSpider(scrapy.Spider):
    name = "fedresurs"
    custom_settings = {
        'DOWNLOAD_DELAY': 0.5,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 4,
        'LOG_FILE': f'logs/{name}.log',
        'CONCURRENT_REQUESTS': 32,
        'AUTOTHROTTLE_ENABLED': True,
        'AUTOTHROTTLE_TARGET_CONCURRENCY': 4.0,
        'HTTPCACHE_ENABLED': True,
        'HTTPCACHE_EXPIRATION_SECS': 3600,
        'HTTPCACHE_DIR': 'httpcache',
        'DNS_RESOLVER': 'scrapy.resolver.CachingHostnameResolver'
    }
    default_limit = 15
    default_offset = 0
    allowed_domains = ['fedresurs.ru']
    BASE_API_URL = 'https://fedresurs.ru/backend/persons'
    BASE_REFERER_URL = 'https://fedresurs.ru/entities'
    DATA_FILE = os.getenv('DATA_FILE')

    def read_input_file(self):
        self.logger.info(f'Reading {self.DATA_FILE}')
        df = pd.read_excel(self.DATA_FILE, dtype=str)
        if 'inn' in df.columns:
            inn_list = df['inn'].dropna().astype(str).tolist()
        else:
            inn_list = df.iloc[:,0].dropna().astype(str).tolist()
        self.logger.info(f'Found {len(inn_list)} inn numbers')
        return inn_list

    def check_env(self):
        if not self.settings.get('PROXY_LIST'):
            self.logger.warning('PROXY_LIST env variable not set')

        if not self.settings.get('USER_AGENT_LIST'):
            self.logger.warning('USER_AGENT_LIST environment variable not defined')

    async def start(self):
        self.logger.info(f'Starting {self.name} spider')

        # проверяем настройки окружения для прокси и юзерагентов
        self.check_env()

        # читаем INN из файла xlsx, первая колонка без заголовка или с заголовком 'inn'
        inn_list = self.read_input_file()

        # для каждой записи делаем запрос поиска
        self.logger.info(f'Starting search')
        for inn in inn_list:
            params = {'searchString': inn,
                      'limit': self.default_limit,
                      'offset': self.default_offset,
                      'isActive': 'true'}
            url = f'{self.BASE_API_URL}?{urlencode(params)}'
            referer_params = urlencode({'searchString': inn})
            headers = {'Referer': f'{self.BASE_REFERER_URL}?{referer_params}'}
            yield scrapy.Request(url, callback=self.parse_api, meta={'inn': inn}, headers=headers)

    async def parse_api(self, response):
        inn = response.meta['inn']
        limit = int(response.meta.get('limit', self.default_limit))
        offset = int(response.meta.get('offset', self.default_offset))

        # пробуем получить данные ответа в json
        try:
            data = response.json()
        except Exception as error:
            # если не JSON — вернуть строку для дебага
            self.logger.error(f'Error parsing inn {inn}: {error}', exc_info=True)
            yield None
            return

        # пример структуры: {"pageData":[{...}], "found": N}
        page = data.get('pageData', [])
        found = data.get('found', 0)

        # если есть записи, то для каждой делаем детальный запрос используя полученный guid
        if page:
            for entry in page:
                guid = entry.get('guid')
                url = f'{self.BASE_API_URL}/{guid}/bankruptcy'
                headers = {'Referer': f'{self.BASE_API_URL}/{guid}'}
                yield scrapy.Request(url, callback=self.parse_detail, headers=headers, meta={'inn': inn})

        # пагинация: если есть ещё результаты — запрашиваем следующий offset
        next_offset = offset + limit
        if next_offset < found:
            params = {'searchString': inn, 'limit': limit, 'offset': next_offset, 'isActive': 'true'}
            next_url = f'{self.BASE_API_URL}?{urlencode(params)}'
            referrer_params = urlencode({'searchString': inn})
            headers = {'Referer': f'{self.BASE_REFERER_URL}?{referrer_params}'}
            self.logger.info(next_url)
            yield scrapy.Request(next_url, callback=self.parse_api, headers=headers,
                                 meta={'inn': inn, 'limit': limit, 'offset': next_offset})
        elif found == 0:
            self.logger.info(f'No records found for inn {inn}')
            yield None

    async def parse_detail(self, response):
        inn = response.meta['inn']
        # пробуем получить данные ответа в json
        try:
            data = response.json()
        except Exception as error:
            # если не JSON — вернуть строку для дебага
            self.logger.error(f'Error parsing detail for inn {inn}: {error}', exc_info=True)
            yield None
            return

        # если есть записи, то для каждой возвращаем запись BankruptcyItem
        page = data.get('legalCases', [])
        for entry in page:
            item = BankruptcyItem()
            item['inn'] = inn
            item['case_number'] = entry.get('number')
            item['publish_date'] = parser.isoparse(entry.get('lastPublications')[0].get('datePublish'))
            self.logger.info(f'Found record: {item}')
            yield item
