import logging

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.components.sensor import SensorEntity
from homeassistant.components.sensor import SensorStateClass
from homeassistant.const import UnitOfPower
from thermia_genesis_modbus import const as thermiaconst
from thermia_genesis_modbus.const import KEY_DATATYPE
from thermia_genesis_modbus.const import REGISTERS
from thermia_genesis_modbus.const import TYPE_STATUS

from .const import ATTR_CLASS
from .const import ATTR_DEFAULT_ENABLED
from .const import ATTR_ICON
from .const import ATTR_LABEL
from .const import ATTR_OPTIONS
from .const import ATTR_STATE_CLASS
from .const import ATTR_UNIT
from .const import ATTR_WHOLE_NUMBER
from .const import DOMAIN
from .const import HEATPUMP_ALARMS
from .const import HEATPUMP_ATTRIBUTES
from .const import HEATPUMP_SENSOR
from .const import room_temperature_is_present
from .const import ROOM_TEMPERATURE_REGISTER
from .const import SENSOR_TYPES
from .entity import build_device_info

ATTR_COUNTER = "counter"

_LOGGER = logging.getLogger(__name__)

# The text thermia_genesis_modbus decodes demand (TYPE_STATUS) registers to.
# Anything it does not recognise comes back as "OFF".
STATUS_OPTIONS = [
    "OFF",
    "Manual Operation",
    "Defrost",
    "Hot water",
    "Heat",
    "Cool",
    "Pool",
    "Anti legionella",
    "Passive cooling",
    "Standby",
    "No demand",
]


def is_status(kind):
    """Return True if the register holds a demand status, shown as text."""
    return REGISTERS[kind][KEY_DATATYPE] == TYPE_STATUS


def named_values(kind):
    """Return the register's value-to-text map, or None if it is a plain number."""
    return SENSOR_TYPES[kind].get(ATTR_OPTIONS)


def is_enum(kind):
    return is_status(kind) or named_values(kind) is not None


def sensor_device_class(kind):
    if is_enum(kind):
        return SensorDeviceClass.ENUM
    return SENSOR_TYPES[kind].get(ATTR_CLASS, None)


def sensor_state_class(kind):
    # A text state is not a measurement; with a state class the history
    # view draws an empty statistics graph instead of the state timeline.
    if is_enum(kind):
        return None
    return SENSOR_TYPES[kind].get(ATTR_STATE_CLASS, SensorStateClass.MEASUREMENT)


def sensor_options(kind):
    if is_status(kind):
        return STATUS_OPTIONS
    if named_values(kind) is not None:
        return list(named_values(kind).values())
    return None


def sensor_state(kind, value):
    """Return the state for a raw register value.

    A register with named values shows the name; a value without a name is
    unknown, since an enum sensor may only report one of its options. A whole
    number that the register scales (a gear, sent times 100) loses its ".0".
    """
    names = named_values(kind)
    if value is None:
        return None
    if names is None:
        if SENSOR_TYPES[kind].get(ATTR_WHOLE_NUMBER) and isinstance(value, float):
            return round(value)
        return value
    try:
        return names.get(int(value))
    except (TypeError, ValueError):
        return None


async def async_setup_entry(hass, config_entry, async_add_entities):
    """Add Thermia entities from a config_entry."""
    coordinator = hass.data[DOMAIN][config_entry.entry_id]

    sensors = []

    device_info = build_device_info(coordinator, config_entry)

    sensors.append(ThermiaHeatpumpSensor(coordinator, HEATPUMP_SENSOR, device_info))
    for sensor in SENSOR_TYPES:
        if REGISTERS[sensor][coordinator.kind]:
            sensors.append(ThermiaGenericSensor(coordinator, sensor, device_info))
    if REGISTERS[PHASE_POWER[0]][coordinator.kind]:
        sensors.append(ThermiaMeterTotalPowerSensor(coordinator, device_info))
    async_add_entities(sensors, False)


class ThermiaHeatpumpSensor(SensorEntity):
    """Define a Thermia heatpump sensor."""

    def __init__(self, coordinator, kind, device_info):
        """Initialize."""
        self._name = "Heatpump"
        # self._name = f"{coordinator.data[ATTR_MODEL]} {SENSOR_TYPES[kind][ATTR_LABEL]}"
        self._unique_id = "thermiagenesis_heatpump"
        self._device_info = device_info
        self.coordinator = coordinator
        self.kind = kind
        self._attrs = {}

    @property
    def name(self):
        """Return the name."""
        return self._name

    @property
    def state(self):
        """Return the state."""
        val = self.coordinator.data.get(self.kind)
        return val

    @property
    def extra_state_attributes(self):
        """Return the state attributes."""
        for attr in HEATPUMP_ATTRIBUTES:
            label = (attr[0].split("_", 1)[-1]).title()
            val = self.coordinator.data.get(attr[0])
            if attr[1]:
                val = f"{val} {attr[1]}"
            self._attrs[label] = val
        if self.has_alarm():
            self._attrs["Active alarms"] = ""
        return self._attrs

    @property
    def icon(self):
        """Return the icon."""
        if self.has_alarm():
            return "mdi-alert"
        return "mdi-pulse"

    @property
    def unique_id(self):
        """Return a unique_id for this entity."""
        return self._unique_id

    @property
    def unit_of_measurement(self):
        """Return the unit the value is expressed in."""
        return SENSOR_TYPES[self.kind].get(ATTR_UNIT, None)

    @property
    def device_class(self):
        """Return de device class of the sensor."""
        return sensor_device_class(self.kind)

    @property
    def state_class(self):
        """Return de device class of the sensor."""
        return sensor_state_class(self.kind)

    @property
    def options(self):
        """Return the possible states of an enum sensor."""
        return sensor_options(self.kind)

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
        return True

    def has_alarm(self):
        for alarm in HEATPUMP_ALARMS:
            if self.coordinator.data.get(alarm):
                return True
        return False

    def async_write_ha_state(self):
        super().async_write_ha_state()

    async def async_added_to_hass(self):
        register_attr = [self.kind]
        for attr in HEATPUMP_ATTRIBUTES:
            register_attr.append(attr[0])
        self.coordinator.registerAttribute(register_attr)
        """Connect to dispatcher listening for entity data notifications."""
        self.async_on_remove(
            self.coordinator.async_add_listener(self.async_write_ha_state)
        )

    async def async_update(self):
        """Update Thermia entity."""
        await self.coordinator.async_request_refresh()


class ThermiaGenericSensor(SensorEntity):
    """Define a Thermia generic sensor."""

    def __init__(self, coordinator, kind, device_info):
        """Initialize."""
        self._name = f"{SENSOR_TYPES[kind][ATTR_LABEL]}"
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
    def state(self):
        """Return the state."""
        return sensor_state(self.kind, self.coordinator.data.get(self.kind))

    @property
    def extra_state_attributes(self):
        """Return the state attributes."""
        return self._attrs

    @property
    def icon(self):
        """Return the icon."""
        return SENSOR_TYPES[self.kind][ATTR_ICON]

    @property
    def unique_id(self):
        """Return a unique_id for this entity."""
        return self._unique_id

    @property
    def unit_of_measurement(self):
        """Return the unit the value is expressed in."""
        return SENSOR_TYPES[self.kind].get(ATTR_UNIT, None)

    @property
    def device_class(self):
        """Return de device class of the sensor."""
        return sensor_device_class(self.kind)

    @property
    def state_class(self):
        """Return de device class of the sensor."""
        return sensor_state_class(self.kind)

    @property
    def options(self):
        """Return the possible states of an enum sensor."""
        return sensor_options(self.kind)

    @property
    def available(self):
        """Return True if entity is available."""
        if not self.coordinator.last_update_success:
            return False
        if self.kind == ROOM_TEMPERATURE_REGISTER:
            # No room sensor wired: input 121 reads a ~200 C placeholder.
            return room_temperature_is_present(self.coordinator.data.get(self.kind))
        return True

    @property
    def should_poll(self):
        """Return the polling requirement of the entity."""
        return False

    @property
    def device_info(self):
        """Return the device info."""
        return self._device_info

    def async_write_ha_state(self):
        super().async_write_ha_state()

    @property
    def entity_registry_enabled_default(self):
        """Return if the entity should be enabled when first added to the entity registry."""
        return SENSOR_TYPES[self.kind][ATTR_DEFAULT_ENABLED]

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        """Connect to dispatcher listening for entity data notifications."""
        self.coordinator.registerAttribute(self.kind)
        self.async_on_remove(
            self.coordinator.async_add_listener(self.async_write_ha_state)
        )

    async def async_update(self):
        """Update Thermia entity."""
        await self.coordinator.async_request_refresh()


PHASE_POWER = (
    thermiaconst.ATTR_INPUT_ELECTRIC_METER_L1_POWER,
    thermiaconst.ATTR_INPUT_ELECTRIC_METER_L2_POWER,
    thermiaconst.ATTR_INPUT_ELECTRIC_METER_L3_POWER,
)


class ThermiaMeterTotalPowerSensor(SensorEntity):
    """The three phase powers of Thermia's optional electric meter, summed.

    The meter reports power per phase only. Unavailable rather than a partial
    sum when any phase is missing, so a dropped register never looks like a
    real drop in power.
    """

    _attr_name = "Electric Meter Total Power"
    _attr_unique_id = "thermiagenesis_electric_meter_total_power"
    _attr_device_class = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    # Shown in kW by default, so it shares a statistics graph with the pump's
    # own Heat Output / Consumed Electrical Power, which are kW (#28). Only a
    # suggestion: HA applies it when the entity is first registered, so an
    # existing install keeps its unit and its history. The phase sensors stay
    # in W, which is what the meter actually reports.
    _attr_suggested_unit_of_measurement = UnitOfPower.KILO_WATT
    _attr_suggested_display_precision = 2
    _attr_icon = "mdi:flash"
    _attr_should_poll = False
    _attr_entity_registry_enabled_default = False

    def __init__(self, coordinator, device_info):
        """Initialize."""
        self.coordinator = coordinator
        self._attr_device_info = device_info

    @property
    def native_value(self):
        """Return L1 + L2 + L3 in watts, or None if a phase is missing."""
        data = self.coordinator.data or {}
        phases = [data.get(phase) for phase in PHASE_POWER]
        if any(not isinstance(p, (int, float)) for p in phases):
            return None
        return sum(phases)

    @property
    def available(self):
        """Return True if entity is available."""
        return self.coordinator.last_update_success and self.native_value is not None

    async def async_added_to_hass(self):
        """Ask for the three phase registers and follow the coordinator."""
        self.coordinator.registerAttribute(list(PHASE_POWER))
        self.async_on_remove(
            self.coordinator.async_add_listener(self.async_write_ha_state)
        )
