from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import WORK_MODES
from .coordinator import ToiletCoordinator
from .entity import ToiletEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: ToiletCoordinator = entry.runtime_data
    async_add_entities([
        SeatTempSensor(coordinator),
        WorkStatusSensor(coordinator),
        FilterLifeSensor(coordinator),
        GatewayStateSensor(coordinator),
    ])


class SeatTempSensor(ToiletEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    def __init__(self, coordinator: ToiletCoordinator) -> None:
        super().__init__(coordinator, "seat_temp_value", "座圈当前温度", "mdi:thermometer", None)

    @property
    def native_value(self) -> float | None:
        v = self.dp.get("seat_temp")
        if v is None:
            return None
        s = str(v)
        if s == "close":
            return 0
        try:
            return float(s)
        except ValueError:
            return None


class WorkStatusSensor(ToiletEntity, SensorEntity):
    def __init__(self, coordinator: ToiletCoordinator) -> None:
        super().__init__(coordinator, "work_status", "运行状态", "mdi:state-machine", None)

    @property
    def native_value(self) -> str:
        for code, label in WORK_MODES:
            if self.dp.get(code) is True:
                return label
        return "空闲"


class FilterLifeSensor(ToiletEntity, SensorEntity):
    _attr_native_unit_of_measurement = "月"
    _attr_icon = "mdi:filter-check"

    def __init__(self, coordinator: ToiletCoordinator) -> None:
        super().__init__(coordinator, "filter_life", "滤芯剩余寿命", "mdi:filter-check", "diagnostic")

    @property
    def native_value(self) -> int | None:
        m = {"0months": 0, "3months": 3, "5months": 5}
        v = self.dp.get("filter_remind")
        return m.get(str(v))


class GatewayStateSensor(ToiletEntity, SensorEntity):
    _attr_icon = "mdi:bluetooth-connect"

    def __init__(self, coordinator: ToiletCoordinator) -> None:
        super().__init__(coordinator, "gateway_state", "网关状态", "mdi:bluetooth-connect", "diagnostic")

    @property
    def native_value(self) -> str:
        d = self.coordinator.data or {}
        return "已连接" if d.get("paired") else str(d.get("state") or "未连接")

    @property
    def available(self) -> bool:
        return bool(self.coordinator.last_update_success)