from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import ToiletApiError, ToiletGatewayApi
from .const import CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, DOMAIN, NAME_TO_CODE

_LOGGER = logging.getLogger(__name__)


class ToiletCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Polls the Toilet Bridge gateway."""

    def __init__(self, hass: HomeAssistant, api: ToiletGatewayApi, entry: ConfigEntry) -> None:
        interval = entry.options.get(CONF_SCAN_INTERVAL, entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL))
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=__import__("datetime").timedelta(seconds=interval),
            config_entry=entry,
        )
        self.api = api
        self.unique_id = entry.unique_id or f"{api.host}_{api.port}"

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            raw = await self.api.status()
        except ToiletApiError as err:
            raise UpdateFailed(str(err)) from err

        dp_raw = raw.get("dp") or {}
        dp: dict[str, Any] = {}
        for k, v in dp_raw.items():
            code = NAME_TO_CODE.get(k)
            if code:
                dp[code] = v
            else:
                dp[k] = v

        fw = None
        fw_hex = dp_raw.get("dp136")
        if isinstance(fw_hex, str):
            try:
                fw = bytes.fromhex(fw_hex).decode("ascii", errors="ignore") or None
            except Exception:
                fw = None

        return {
            "paired": bool(raw.get("paired")),
            "state": raw.get("state", ""),
            "log": raw.get("log", ""),
            "dp": dp,
            "fw": fw,
        }
