from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from .const import CODE_TO_NAME, NAME_TO_CODE


class ToiletApiError(Exception):
    """Error communicating with the toilet gateway."""


class ToiletGatewayApi:
    """Async HTTP client for the Toilet Bridge Android gateway."""

    def __init__(self, session: aiohttp.ClientSession, host: str, port: int) -> None:
        self._session = session
        self.host = host
        self.port = int(port)

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}"

    async def _get(self, path: str, params: dict[str, Any] | None = None, timeout: float = 8.0) -> dict[str, Any]:
        try:
            async with asyncio.timeout(timeout):
                async with self._session.get(f"{self.base_url}{path}", params=params) as resp:
                    resp.raise_for_status()
                    return await resp.json(content_type=None)
        except Exception as err:
            raise ToiletApiError(str(err)) from err

    async def status(self) -> dict[str, Any]:
        return await self._get("/status")

    async def send_dp(self, name_or_code: str, value: Any) -> dict[str, Any]:
        # Gateway /dp accepts Chinese name or DpTable code via DpTable.byName
        name = CODE_TO_NAME.get(name_or_code, name_or_code)
        res = await self._get("/dp", params={"name": name, "v": str(value)}, timeout=10.0)
        if not res.get("ok"):
            raise ToiletApiError(f"send_dp failed: {res}")
        return res
