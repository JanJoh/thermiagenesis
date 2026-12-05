# Thermia Genesis

Home Assistant integration for **Thermia Genesis-platform** heat pumps (Calibra,
Diplomat Inverter, Mega and relatives). It reads the pump over **local Modbus
TCP**, with no cloud account and no extra hardware.

You get temperatures, compressor and gear state, demand, hot water and climate
controls. Power, energy and smart grid sensors are included too, and so is
Thermia's optional electric meter. Every register is checked against Thermia's
own Modbus specification, and the integration keeps working when your pump
lacks a feature. A missing register is skipped instead of taking the rest down.

## Quick start

1. Install **Thermia Genesis** from the default [HACS](https://hacs.xyz/)
   catalog, or
   [open it in HACS directly](https://my.home-assistant.io/redirect/hacs_repository/?owner=JanJoh&repository=thermiagenesis&category=integration).
2. Restart Home Assistant.
3. **Settings → Devices & Services → Add Integration → Thermia Genesis**. Enter
   the pump's host, port `502`, and the register map: `mega` for a Calibra,
   `inverter` for a Diplomat Inverter.

Modbus TCP must be enabled on the pump. Requires Home Assistant 2024.1.0 or
newer.

**Coming from CJNE's integration, or from a pre-1.0.0 custom-repository
install?** Read the
[installation guide](https://github.com/JanJoh/thermiagenesis/blob/master/docs/installation.md)
first. It shows how to switch without losing your entities.

## Documentation

- [Installation and upgrading](https://github.com/JanJoh/thermiagenesis/blob/master/docs/installation.md)
- [What it does differently](https://github.com/JanJoh/thermiagenesis/blob/master/docs/whats-different.md),
  with [the reasoning behind each change](https://github.com/JanJoh/thermiagenesis/blob/master/docs/changes.md)
- [Power, energy and smart grid sensors](https://github.com/JanJoh/thermiagenesis/blob/master/docs/power-and-energy.md)
- [Register reference](https://github.com/JanJoh/thermiagenesis/blob/master/docs/reference.md)
- [Known rough edges](https://github.com/JanJoh/thermiagenesis/blob/master/docs/known-rough-edges.md),
  including why the device is named _Diplomat Inverter Duo_

## Credits

Maintained independently. This project began as a fork of
[CJNE/thermiagenesis](https://github.com/CJNE/thermiagenesis) and
`pythermiagenesis` by [@CJNE](https://github.com/CJNE) and contributors, used
under the MIT license. The register layer lives in
[`thermia-genesis-modbus`](https://pypi.org/project/thermia-genesis-modbus/).
