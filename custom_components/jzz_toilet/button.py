from __future__ import annotations

import asyncio

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import BUTTONS
from .coordinator import ToiletCoordinator
from .entity import ToiletEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: ToiletCoordinator = entry.runtime_data
    async_add_entities([ToiletButton(coordinator, *item) for item in BUTTONS])


class ToiletButton(ToiletEntity, ButtonEntity):
    def __init__(self, coordinator: ToiletCoordinator, code: str, gw_name: str, dp_id: int, label: str, icon: str | None) -> None:
        super().__init__(coordinator, code, label, icon, None)

    async def async_press(self) -> None:
        await self.coordinator.api.send_dp(self.code, 1)
        await asyncio.sleep(1.0)
        await self.coordinator.async_request_refresh()
