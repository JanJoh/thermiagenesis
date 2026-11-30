import logging

from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.components.binary_sensor import BinarySensorEntity
from thermia_genesis_modbus.const import ATTR_INPUT_FIRST_PRIORITISED_DEMAND
from thermia_genesis_modbus.const import ATTR_INPUT_SECOND_PRIORITISED_DEMAND
from thermia_genesis_modbus.const import REGISTERS

from .const import ATTR_CLASS
from .const import ATTR_DEFAULT_ENABLED
from .const import ATTR_LABEL
from .const import BINARY_SENSOR_TYPES
from .const import DOMAIN
from .entity import build_device_info

ATTR_COUNTER = "counter"

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, config_entry, async_add_entities):
    """Add Thermia entities from a config_entry."""
    coordinator = hass.data[DOMAIN][config_entry.entry_id]

    sensors = []

    device_info = build_device_info(coordinator, config_entry)

    for sensor in BINARY_SENSOR_TYPES:
        if REGISTERS[sensor][coordinator.kind]:
            sensors.append(ThermiaBinarySensor(coordinator, sensor, device_info))
    sensors.append(ThermiaAntiLegionellaSensor(coordinator, device_info))
    async_add_entities(sensors, False)


class ThermiaBinarySensor(BinarySensorEntity):
    """Define a Thermia generic sensor."""

    def __init__(self, coordinator, kind, device_info):
        """Initialize."""
        self._name = f"{BINARY_SENSOR_TYPES[kind][ATTR_LABEL]}"
        # self._name = f"{coordinator.data[ATTR_MODEL]} {SENSOR_TYPES[kind][ATTR_LABEL]}"
        self._unique_id = f"thermiagenesis_{kind}"
        self._device_info = device_info
        self.coordinator = coordinator
        self.kind = kind
        self._attrs = {}

    @property
    def name(self):
        """Return the name."""
        return self._name

    @property
    def is_on(self):
        """Return the state."""
        val = self.coordinator.data.get(self.kind)
        return val

    @property
    def device_class(self):
        """Return the device class."""
        if ATTR_CLASS not in BINARY_SENSOR_TYPES[self.kind]:
            return None
        return BINARY_SENSOR_TYPES[self.kind][ATTR_CLASS]

    @property
    def extra_state_attributes(self):
        """Return the state attributes."""
        return self._attrs

    @property
    def unique_id(self):
        """Return a unique_id for this entity."""
        return self._unique_id

    @property
    def available(self):
        """Return True if entity is available."""
        return self.coordinator.last_update_success

    @property
    def should_poll(self):
        """Return the polling requirement of the entity."""
        return False

    @property
    def device_info(self):
        """Return the device info."""
        return self._device_info

    @property
    def entity_registry_enabled_default(self):
        """Return if the entity should be enabled when first added to the entity registry."""
        return BINARY_SENSOR_TYPES[self.kind][ATTR_DEFAULT_ENABLED]

    def async_write_ha_state(self):
        super().async_write_ha_state()

    async def async_added_to_hass(self):
        self.coordinator.registerAttribute(self.kind)
        """Connect to dispatcher listening for entity data notifications."""
        self.async_on_remove(
            self.coordinator.async_add_listener(self.async_write_ha_state)
        )

    async def async_update(self):
        """Update Thermia entity."""
        await self.coordinator.async_request_refresh()


# A scheduled anti-legionella run takes the first demand; one started by hand
# from the pump's Water menu comes second, behind hot water (#28).
ANTI_LEGIONELLA = "Anti legionella"
DEMANDS = (ATTR_INPUT_FIRST_PRIORITISED_DEMAND, ATTR_INPUT_SECOND_PRIORITISED_DEMAND)


class ThermiaAntiLegionellaSensor(BinarySensorEntity):
    """On while the pump runs an anti-legionella cycle, scheduled or manual."""

    _attr_name = "Anti-legionella Running"
    _attr_unique_id = "thermiagenesis_anti_legionella_running"
    _attr_device_class = BinarySensorDeviceClass.RUNNING
    _attr_icon = "mdi:bacteria-outline"
    _attr_should_poll = False

    def __init__(self, coordinator, device_info):
        """Initialize."""
        self.coordinator = coordinator
        self._attr_device_info = device_info

    @property
    def is_on(self):
        """Return True if either demand reports an anti-legionella run."""
        data = self.coordinator.data or {}
        return any(data.get(demand) == ANTI_LEGIONELLA for demand in DEMANDS)

    @property
    def available(self):
        """Return True if entity is available."""
        return self.coordinator.last_update_success

    async def async_added_to_hass(self):
        """Ask for both demand registers and follow the coordinator."""
        self.coordinator.registerAttribute(list(DEMANDS))
        self.async_on_remove(
            self.coordinator.async_add_listener(self.async_write_ha_state)
        )
