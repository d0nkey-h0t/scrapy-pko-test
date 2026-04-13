import random
from dotenv import load_dotenv
import os
import json
import logging

load_dotenv()

logger = logging.getLogger(__name__)


class RandomHeaderMiddleware:
    def __init__(self, user_agents):
        self.user_agents = user_agents

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings.getlist("USER_AGENT_LIST"))

    def process_request(self, request):
        if len(self.user_agents) > 0:
            request.headers["User-Agent"] = random.choice(self.user_agents)


class RotateProxyMiddleware:
    def __init__(self, proxies):
        self.proxies = proxies

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings.getlist("PROXY_LIST"))

    def process_request(self, request):
        if len(self.proxies) > 0:
            request.meta["proxy"] = random.choice(self.proxies)
