"""A refused write fails visibly; anti-legionella counts as hot-water heating."""

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from homeassistant.components.climate import HVACAction
from homeassistant.exceptions import HomeAssistantError
from thermia_genesis_modbus import ThermiaConnectionError
from thermia_genesis_modbus import ThermiaException

from custom_components.thermiagenesis import ThermiaGenesisDataUpdateCoordinator
from custom_components.thermiagenesis.climate import ThermiaClimateSensor
from custom_components.thermiagenesis.const import ATTR_STATUS
from custom_components.thermiagenesis.const import CLIMATE_TYPES
from custom_components.thermiagenesis.const import ATTR_ENABLED


class Refused(ThermiaException):
    """Stands in for the library's ThermiaWriteError (library 1.3.0)."""

    def __init__(self, message):
        super().__init__(message, message)


async def test_a_refused_write_raises_home_assistant_error(hass):
    coordinator = ThermiaGenesisDataUpdateCoordinator(
        hass, host="192.0.2.10", port=502, kind="mega"
    )
    coordinator.thermia.async_set = AsyncMock(
        side_effect=Refused("The pump did not accept 99 for coil_enable_heat")
    )
    with pytest.raises(HomeAssistantError, match="did not accept 99"):
        await coordinator._async_set_data("coil_enable_heat", 99)


async def test_an_unreachable_pump_on_write_raises_with_a_reason(hass):
    coordinator = ThermiaGenesisDataUpdateCoordinator(
        hass, host="192.0.2.10", port=502, kind="mega"
    )
    coordinator.thermia.async_set = AsyncMock(
        side_effect=ThermiaConnectionError("Failed to connect to 192.0.2.10:502")
    )
    with pytest.raises(HomeAssistantError, match="Failed to connect"):
        await coordinator._async_set_data("coil_enable_heat", True)


def climate(kind, status, enabled=True):
    meta = CLIMATE_TYPES[kind]
    data = {meta[ATTR_ENABLED]: enabled, ATTR_STATUS: status}
    return ThermiaClimateSensor(SimpleNamespace(data=data), kind, {})


@pytest.mark.parametrize(
    "kind, status, action",
    [
        ("tap_water", "Hot water", HVACAction.HEATING),
        ("tap_water", "Anti legionella", HVACAction.HEATING),
        ("tap_water", "Heat", HVACAction.IDLE),
        ("heat", "Heat", HVACAction.HEATING),
        ("heat", "Anti legionella", HVACAction.IDLE),
        ("heat", "Hot water", HVACAction.IDLE),
        ("pool", "Pool", HVACAction.HEATING),
        ("pool", "Anti legionella", HVACAction.IDLE),
    ],
)
def test_hvac_action_follows_the_demand(kind, status, action):
    assert climate(kind, status).hvac_action == action


def test_a_disabled_circuit_is_off_even_during_anti_legionella():
    assert climate("tap_water", "Anti legionella", enabled=False).hvac_action == (
        HVACAction.OFF
    )


FIRST = "input_first_prioritised_demand"
SECOND = "input_second_prioritised_demand"


def legionella(first, second):
    from custom_components.thermiagenesis.binary_sensor import (
        ThermiaAntiLegionellaSensor,
    )

    data = {FIRST: first, SECOND: second}
    coordinator = SimpleNamespace(data=data, last_update_success=True)
    return ThermiaAntiLegionellaSensor(coordinator, {})


@pytest.mark.parametrize(
    "first, second, on",
    [
        ("Anti legionella", "No demand", True),  # scheduled run
        ("Hot water", "Anti legionella", True),  # started by hand (#28)
        ("Hot water", "Heat", False),
        ("Heat", "No demand", False),
        (None, None, False),
    ],
)
def test_anti_legionella_running_reads_both_demands(first, second, on):
    assert legionella(first, second).is_on is on


@pytest.mark.parametrize(
    "kind, step",
    [("heat", 0.5), ("tap_water", 1), ("pool", 1)],
)
def test_target_temperature_step(kind, step):
    """Heat follows the pump's own half-degree comfort wheel (issue #38)."""
    assert climate(kind, "Heat").target_temperature_step == step
