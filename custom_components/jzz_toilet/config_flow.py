from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import ToiletApiError, ToiletGatewayApi
from .const import CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, DOMAIN


async def _validate_gateway(hass, host: str, port: int) -> str | None:
    """Returns None on success, otherwise an error key."""
    api = ToiletGatewayApi(async_get_clientsession(hass), host, port)
    try:
        st = await api.status()
    except ToiletApiError:
        return "cannot_connect"
    if not st.get("ok"):
        return "invalid_response"
    return None


class JzzToiletConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input["host"].strip()
            port = int(user_input.get("port", 8765))
            interval = int(user_input.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL))
            err = await _validate_gateway(self.hass, host, port)
            if err is not None:
                errors["base"] = err
            else:
                await self.async_set_unique_id(f"jzz_toilet_{host}_{port}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title="京东京造 黑鲸 Ultra",
                    data={"host": host, "port": port, CONF_SCAN_INTERVAL: interval},
                )

        schema = vol.Schema({
            vol.Required("host", default=(user_input or {}).get("host", "")): vol.All(str, vol.Length(min=1)),
            vol.Required("port", default=(user_input or {}).get("port", 8765)): vol.All(int, vol.Range(min=1, max=65535)),
            vol.Required(CONF_SCAN_INTERVAL, default=(user_input or {}).get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)): vol.All(int, vol.Range(min=2, max=60)),
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry) -> config_entries.OptionsFlow:
        return JzzToiletOptionsFlow()


class JzzToiletOptionsFlow(config_entries.OptionsFlow):
    """允许在图形界面中直接修改网关 IP、端口与刷新间隔，无需删除重装。"""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input["host"].strip()
            port = int(user_input.get("port", 8765))
            err = await _validate_gateway(self.hass, host, port)
            if err is not None:
                errors["base"] = err
            else:
                return self.async_create_entry(
                    title="",
                    data={
                        "host": host,
                        "port": port,
                        CONF_SCAN_INTERVAL: int(user_input.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)),
                    },
                )

        data = self.config_entry.data
        opts = self.config_entry.options
        schema = vol.Schema({
            vol.Required("host", default=opts.get("host", data.get("host", ""))): vol.All(str, vol.Length(min=1)),
            vol.Required("port", default=opts.get("port", data.get("port", 8765))): vol.All(int, vol.Range(min=1, max=65535)),
            vol.Required(
                CONF_SCAN_INTERVAL,
                default=opts.get(CONF_SCAN_INTERVAL, data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)),
            ): vol.All(int, vol.Range(min=2, max=60)),
        })
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
