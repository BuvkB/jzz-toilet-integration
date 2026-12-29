from __future__ import annotations

import logging
import os
import shutil
from pathlib import Path

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import ToiletGatewayApi
from .const import DOMAIN, PLATFORMS
from .coordinator import ToiletCoordinator

_LOGGER = logging.getLogger(__name__)


async def _async_setup_frontend_assets(hass: HomeAssistant) -> None:
    """Self-host the custom card and its 3D renders under /local/jzz_toilet/."""
    src_dir = Path(__file__).resolve().parent / "static"
    if not src_dir.is_dir():
        return
    dst_dir = Path(hass.config.config_dir) / "www" / "jzz_toilet"
    def _copy() -> None:
        try:
            if not src_dir.exists():
                return
            for root, _dirs, files in os.walk(src_dir):
                rel = os.path.relpath(root, src_dir)
                target_root = dst_dir if rel == "." else dst_dir / rel
                os.makedirs(target_root, exist_ok=True)
                for fn in files:
                    s = os.path.join(root, fn)
                    d = os.path.join(target_root, fn)
                    try:
                        if (not os.path.exists(d)) or os.path.getsize(s) != os.path.getsize(d):
                            shutil.copy2(s, d)
                    except Exception as err:
                        _LOGGER.debug("copy asset failed %s: %s", d, err)
        except Exception as err:
            _LOGGER.warning("sync toilet card assets failed: %s", err)
    await hass.async_add_executor_job(_copy)

    # Register extra JS URL so card works in any dashboard automatically
    try:
        from homeassistant.components.frontend import add_extra_js_url
        url = "/local/jzz_toilet/toilet-card.js?v=3.0.3"
        try:
            add_extra_js_url(hass, url)
        except TypeError:
            add_extra_js_url(hass, url, False)  # older signature without async arg
    except Exception as err:
        _LOGGER.debug("add_extra_js_url skipped (lovelace resource already registered): %s", err)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    session = async_get_clientsession(hass)
    host = entry.options.get("host", entry.data["host"])
    port = entry.options.get("port", entry.data["port"])
    api = ToiletGatewayApi(session, host, port)
    coordinator = ToiletCoordinator(hass, api, entry)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await _async_setup_frontend_assets(hass)

    if not hass.services.has_service(DOMAIN, "set_dp"):
        async def _handle_set_dp(call: ServiceCall) -> None:
            coord: ToiletCoordinator | None = None
            for e in hass.config_entries.async_entries(DOMAIN):
                if getattr(e, "runtime_data", None) is not None:
                    coord = e.runtime_data
                    break
            if coord is not None:
                await coord.api.send_dp(call.data["name"], call.data["value"])
                await coord.async_request_refresh()

        hass.services.async_register(
            DOMAIN,
            "set_dp",
            _handle_set_dp,
            schema=vol.Schema({"name": str, "value": vol.Any(str, int, float, bool)}),
        )
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok and not any(e.entry_id != entry.entry_id for e in hass.config_entries.async_entries(DOMAIN)):
        hass.services.async_remove(DOMAIN, "set_dp")
    return ok