# What it does differently

These are the differences from the original integration and library. The
reasoning behind each item is in [changes.md](changes.md).

## Stays up

- One register outside its declared range no longer fails the whole refresh and
  takes every entity down
  ([detail](changes.md#mega-discrete-input-ranges)).
- No `unknown` entities for 30 seconds after every reload
  ([detail](changes.md#unknown-entities-after-a-reload)).
- The reported firmware version is right
  ([detail](changes.md#firmware-version)).
- A sensor your pump does not have no longer disturbs the others.

## Shows the right thing

- Device and state classes on registers, checked against Thermia's Modbus
  specification
  ([detail](changes.md#device-classes-and-state-classes)).
- Pool supply and return temperatures are no longer a hundred times too high
  ([detail](changes.md#pool-temperature-scaling)).
- Demand sensors show their text as a state timeline
  ([detail](changes.md#demand-sensors)).
- The hot water thermostat shows heating during an anti-legionella cycle, and
  the demand sensors know passive cooling
  ([#28](https://github.com/JanJoh/thermiagenesis/issues/28)).
- Gear sensors show `10`, not `10.0`
  ([detail](changes.md#gears-as-whole-numbers)).
- Room temperature is unavailable, not 200 °C, when no room sensor is wired
  ([#3](https://github.com/JanJoh/thermiagenesis/issues/3),
  [detail](changes.md#room-temperature-without-a-sensor)).

## Safer controls

- A setting the pump refuses, or that never reaches it, shows an error instead
  of looking as if it was saved.
- Gear limits follow the compressor's own number of gears
  ([detail](changes.md#gear-limits)).
- Heating season stop is limited to 5–25 °C
  ([detail](changes.md#heating-season-stop)).
- Gear shift delays take seconds, 0–1800
  ([#14](https://github.com/JanJoh/thermiagenesis/issues/14),
  [detail](changes.md#gear-shift-delays)).
- The Heat target and the comfort wheel move in half degrees, like the pump's
  own panel ([#38](https://github.com/JanJoh/thermiagenesis/issues/38),
  [detail](changes.md#half-degree-heat-target)).

## New

- An optional **Model** field, at setup and under **Configure**
  ([#14](https://github.com/JanJoh/thermiagenesis/issues/14),
  [detail](changes.md#model-field)).
- Heat demand, power, energy and smart grid sensors
  ([#13](https://github.com/JanJoh/thermiagenesis/issues/13)), all disabled by
  default. They need no electric meter module, because the values are the
  controller's own estimate. Against a real meter the power estimate runs a few
  percent low. The energy figures cover a rolling 24 hours of heating only, not
  a calendar day ([power-and-energy.md](power-and-energy.md)).
- The same energy figures for hot water (inputs 336–339, seen on firmware
  17.3.145 and 18.0.20), so heating and hot water together give the pump's
  whole picture. Disabled by default.
- The electric meter's currents, voltages, power and kWh total on the `mega`
  map, for a Calibra with Thermia's optional meter. A total power sensor adds
  the three phases
  ([#28](https://github.com/JanJoh/thermiagenesis/issues/28)). Disabled by
  default; enable the ones you want.
- An **Anti-legionella Running** sensor. It is on during a scheduled run and
  during one started by hand from the pump's Water menu
  ([#28](https://github.com/JanJoh/thermiagenesis/issues/28)).
- The internal immersion heater's step and state on the `mega` map
  ([detail](changes.md#internal-immersion-heater-on-mega)).
