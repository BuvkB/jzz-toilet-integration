from __future__ import annotations

import asyncio

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import SELECTS
from .coordinator import ToiletCoordinator
from .entity import ToiletEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: ToiletCoordinator = entry.runtime_data
    async_add_entities([ToiletSelect(coordinator, code, *meta) for code, meta in SELECTS.items()])


class ToiletSelect(ToiletEntity, SelectEntity):
    def __init__(self, coordinator: ToiletCoordinator, code: str, gw_name: str, dp_id: int, label: str, ranges: list[str], labels: list[str], icon: str | None, category: str | None) -> None:
        super().__init__(coordinator, code, label, icon, category)
        self.ranges = ranges
        self.labels = labels
        self._attr_options = labels

    @property
    def current_option(self) -> str | None:
        v = self.dp.get(self.code)
        if v is None:
            return None
        s = str(v)
        if s in self.ranges:
            return self.labels[self.ranges.index(s)]
        try:
            idx = int(s)
            if 0 <= idx < len(self.labels):
                return self.labels[idx]
        except ValueError:
            pass
        return None

    async def async_select_option(self, option: str) -> None:
        if option not in self.labels:
            return
        idx = self.labels.index(option)
        val = self.ranges[idx]
        await self.coordinator.api.send_dp(self.code, val)
        await asyncio.sleep(1.0)
        await self.coordinator.async_request_refresh()
