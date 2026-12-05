# Known rough edges

The three that surprise people most:

- **The device is named _Diplomat Inverter Duo_ whatever your pump is.** The
  name is also the device identifier, so changing it would orphan every entity.
  Set the **Model** field instead (details below).
- **`inverter` / `mega` selects a register map, not your hardware.** A Calibra
  is neither; `mega` is the closer fit.
- **A register that answers is not proof the feature exists.** The controller
  answers its whole address map whether or not the optional hardware is fitted
  (see [reference](reference.md)).

## In detail

- The device is still _named_ `Diplomat Inverter Duo` by the integration, and on
  many installs the entity IDs carry that name
  (`sensor.diplomat_inverter_duo_…`) whatever your pump actually is — so entity
  names are not evidence of the configured platform; the configured `kind` is
  `entry.data[CONF_TYPE]`. The name is deliberately left alone: the same string
  is the device identifier (`identifiers: {(DOMAIN, "Diplomat Inverter Duo")}`),
  so changing it would register a new device and orphan every existing entity.
  Set the **Model** field for the real model, and rename the device in Home
  Assistant if you want another display name (answer _No_ when asked whether to
  rename the entity IDs too).
- `climate.py` is the one platform that does not gate entity creation on the
  configured model. Currently harmless, since `CLIMATE_TYPES` contains no
  model-specific registers.
- `kind` (`inverter` / `mega`) selects a **register map**, not a description of
  the hardware: the library models only the Diplomat Inverter and the Mega. A
  Calibra is neither, and `mega` is the closer fit — coil 59, condenser pump
  continuous operation, is inside the mega ranges and outside the inverter
  ones. But a Calibra also answers registers outside _both_ maps, so the tables
  are incomplete for it either way.
- The library's per-model flags conflate **model capability** with **fitted
  hardware**. The electric meter block, `input 69`–`84`, was flagged
  inverter-only, so a Calibra with Thermia's meter got no meter entities at
  all. Since library 1.2.0 it is offered on `mega` too
  ([#28](https://github.com/JanJoh/thermiagenesis/issues/28)). Every meter
  sensor is disabled by default, so a pump without the meter does not get a
  row of zeros, but if you enable them on such a pump they read `0`. Coil 26,
  current limitation, is still inverter-only. Input 81, labelled _Electric Meter Kwh
  Total (whole kWh)_ since 1.3.0, appears to be the kWh total without decimals
  and rolls over at 65 535 kWh; on a pump without the meter it reads a small
  number (4 on one Calibra) rather than 0, for reasons unknown. The real fix is gating per
  subsystem rather than per model, which is a larger design change and
  deliberately not attempted here.
