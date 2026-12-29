from __future__ import annotations

from typing import Any

from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import ToiletCoordinator


class ToiletEntity(CoordinatorEntity[ToiletCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: ToiletCoordinator, code: str, label: str, icon: str | None = None, category: str | None = None) -> None:
        super().__init__(coordinator)
        self.code = code
        self._attr_name = label
        self._attr_unique_id = f"{coordinator.unique_id}_{code}"
        if icon:
            self._attr_icon = icon
        if category == "config":
            from homeassistant.helpers.entity import EntityCategory
            self._attr_entity_category = EntityCategory.CONFIG
        elif category == "diagnostic":
            from homeassistant.helpers.entity import EntityCategory
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self.coordinator.unique_id)},
            name="京东京造 黑鲸 Ultra",
            manufacturer="京东京造 (J.ZAO)",
            model="黑鲸 Ultra 智能马桶",
            sw_version=self.coordinator.data.get("fw") if self.coordinator.data else None,
            configuration_url=self.coordinator.api.base_url,
        )

    @property
    def available(self) -> bool:
        if not super().available or not self.coordinator.data:
            return False
        if not self.coordinator.data.get("paired"):
            return False
        if self.code in ("knob_light", "smart_flush") and self.code not in self.dp:
            return False
        return True

    @property
    def dp(self) -> dict[str, Any]:
        return (self.coordinator.data or {}).get("dp") or {}