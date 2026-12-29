from __future__ import annotations

import asyncio
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import SWITCHES
from .coordinator import ToiletCoordinator
from .entity import ToiletEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: ToiletCoordinator = entry.runtime_data
    async_add_entities([ToiletSwitch(coordinator, *item) for item in SWITCHES])


class ToiletSwitch(ToiletEntity, SwitchEntity):
    def __init__(self, coordinator: ToiletCoordinator, code: str, gw_name: str, dp_id: int, label: str, category: str | None, icon: str | None) -> None:
        super().__init__(coordinator, code, label, icon, category)

    @property
    def is_on(self) -> bool | None:
        v = self.dp.get(self.code)
        if v is None:
            return None
        if isinstance(v, bool):
            return v
        return str(v).lower() in ("1", "true", "on")

    async def _set(self, on: bool) -> None:
        await self.coordinator.api.send_dp(self.code, 1 if on else 0)
        self._attr_is_on = on
        self.async_write_ha_state()
        await asyncio.sleep(0.8)
        await self.coordinator.async_request_refresh()

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)
