"""
Embedding 客户端管理器

直接调用 TEI 服务的 HTTP API（/embed 端点），不走 HuggingFace 客户端库。
"""

import asyncio
import asyncio
import time
from typing import Optional

import httpx

from app.conf.app_config import app_config


class TEIEmbeddingClient:
    """直接对接 TEI 容器的 Embedding 客户端"""

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    async def aembed_query(self, text: str) -> list[float]:
        async with httpx.AsyncClient(base_url=self.base_url, timeout=30) as client:
            resp = await client.post("/embed", json={"inputs": text})
            resp.raise_for_status()
            data = resp.json()
            return data[0] if isinstance(data[0], list) else data

    async def aembed_documents(self, texts: list[str]) -> list[list[float]]:
        async with httpx.AsyncClient(base_url=self.base_url, timeout=60) as client:
            for attempt in range(3):
                resp = await client.post("/embed", json={"inputs": texts})
                if resp.status_code == 429 and attempt < 2:
                    await asyncio.sleep(2)
                    continue
                resp.raise_for_status()
                return resp.json()

    def embed_query(self, text: str) -> list[float]:
        with httpx.Client(base_url=self.base_url, timeout=30) as client:
            resp = client.post("/embed", json={"inputs": text})
            resp.raise_for_status()
            data = resp.json()
            return data[0] if isinstance(data[0], list) else data

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        with httpx.Client(base_url=self.base_url, timeout=60) as client:
            for attempt in range(3):
                resp = client.post("/embed", json={"inputs": texts})
                if resp.status_code == 429 and attempt < 2:
                    time.sleep(2)
                    continue
                resp.raise_for_status()
                return resp.json()


class EmbeddingClientManager:
    """管理 Embedding 客户端的初始化与复用"""

    def __init__(self, config):
        self.client: Optional[TEIEmbeddingClient] = None
        self.config = config

    def _get_url(self) -> str:
        return f"http://{self.config.host}:{self.config.port}"

    def init(self):
        self.client = TEIEmbeddingClient(self._get_url())


# 模块级单例
embedding_client_manager = EmbeddingClientManager(app_config.embedding)
