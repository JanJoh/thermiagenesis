"""Gear-limit numbers follow the compressor's own number of gears."""

from types import SimpleNamespace

import thermia_genesis_modbus.const as thermiaconst
from custom_components.thermiagenesis.number import ThermiaGenericNumber

MAX_HEAT = thermiaconst.ATTR_HOLDING_MAXIMUM_ALLOWED_GEAR_IN_HEATING
GEARS = thermiaconst.ATTR_INPUT_COMPRESSOR_AVAILABLE_GEARS


def number(kind, data):
    return ThermiaGenericNumber(SimpleNamespace(data=data), kind, {})


async def test_gear_limit_follows_available_gears():
    assert number(MAX_HEAT, {GEARS: 10, MAX_HEAT: 10}).native_max_value == 10
    assert number(MAX_HEAT, {GEARS: 7}).native_max_value == 7


async def test_gear_limit_fallback_is_ten():
    assert number(MAX_HEAT, {}).native_max_value == 10
    assert number(MAX_HEAT, {GEARS: None}).native_max_value == 10
    assert number(MAX_HEAT, {GEARS: "x"}).native_max_value == 10
    assert number(MAX_HEAT, None).native_max_value == 10
    assert number(MAX_HEAT, {}).native_min_value == 1


async def test_heating_season_stop_has_outdoor_range():
    n = number(thermiaconst.ATTR_HOLDING_HEATING_SEASON_STOP_TEMPERATURE, {})
    assert (n.native_min_value, n.native_max_value) == (5, 25)


async def test_other_numbers_keep_their_range():
    kind = thermiaconst.ATTR_HOLDING_COMFORT_WHEEL_SETTING
    n = number(kind, {GEARS: 10})
    assert n.native_max_value == n.max


async def test_gear_shift_delays_are_in_seconds_not_percent():
    """The generic 0..100 fallback sat below the pump's own 300 s default."""
    for kind in (
        thermiaconst.ATTR_HOLDING_GEAR_SHIFT_DELAY_HEATING,
        thermiaconst.ATTR_HOLDING_GEAR_SHIFT_DELAY_POOL,
        thermiaconst.ATTR_HOLDING_GEAR_SHIFT_DELAY_COOLING,
    ):
        n = number(kind, {})
        assert (n.native_min_value, n.native_max_value) == (0, 1800)


async def test_comfort_wheel_steps_in_half_degrees():
    """Same register as the Heat climate target, so the same step (#38)."""
    kind = thermiaconst.ATTR_HOLDING_COMFORT_WHEEL_SETTING
    assert number(kind, {}).native_step == 0.5


async def test_other_numbers_step_by_one():
    assert number(MAX_HEAT, {}).native_step == 1
    n = number(thermiaconst.ATTR_HOLDING_HEATING_SEASON_STOP_TEMPERATURE, {})
    assert n.native_step == 1
