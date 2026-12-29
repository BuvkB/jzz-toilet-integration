from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import BINARY_SENSORS
from .coordinator import ToiletCoordinator
from .entity import ToiletEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: ToiletCoordinator = entry.runtime_data
    entities = [ToiletBinarySensor(coordinator, *item) for item in BINARY_SENSORS]
    entities.append(GatewayConnectivitySensor(coordinator))
    async_add_entities(entities)


class ToiletBinarySensor(ToiletEntity, BinarySensorEntity):
    def __init__(self, coordinator: ToiletCoordinator, code: str, gw_name: str, dp_id: int, label: str, dc: str | None, icon: str | None) -> None:
        super().__init__(coordinator, code, label, icon, None)
        if dc == "occupancy":
            self._attr_device_class = BinarySensorDeviceClass.OCCUPANCY

    @property
    def is_on(self) -> bool | None:
        v = self.dp.get(self.code)
        if v is None:
            return None
        if isinstance(v, bool):
            return v
        return str(v).lower() in ("1", "true", "on")


class GatewayConnectivitySensor(ToiletEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator: ToiletCoordinator) -> None:
        super().__init__(coordinator, "gateway_connected", "网关在线", "mdi:bluetooth", "diagnostic")

    @property
    def is_on(self) -> bool | None:
        d = self.coordinator.data or {}
        return bool(d.get("paired"))

    @property
    def available(self) -> bool:
        return bool(self.coordinator.last_update_success)
