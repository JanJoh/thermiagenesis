# Heat demand, power, energy and smart grid sensors

Added in 1.1.0 for
[#13](https://github.com/JanJoh/thermiagenesis/issues/13), with hot water and the
electric meter's total in 1.3.0. All of these are disabled by default; enable
the ones your pump answers on the device page.

| Register    | Sensor                                     |
| ----------- | ------------------------------------------ |
| input 30    | Calculated Heat Demand                     |
| input 157   | Heat Output Power (kW)                     |
| input 158   | Consumed Electrical Power (kW)             |
| input 331   | Consumed Electrical Energy (kWh)           |
| input 332   | Delivered Heat Energy (kWh)                |
| input 333   | Reported COP                               |
| input 334   | Energy From Natural Source (kWh)           |
| input 336   | Hot Water Consumed Electrical Energy (kWh) |
| input 337   | Hot Water Delivered Heat Energy (kWh)      |
| input 338   | Hot Water Reported COP                     |
| input 339   | Hot Water Energy From Natural Source (kWh) |
| holding 124 | Power Consumption Control Mode (read-only) |
| holding 125 | Input Power Limit (kW, read-only)          |

A sensor your pump does not have does not disturb the others: the register block
it sits in is skipped and the rest are read as usual. The hot water registers
have a block of their own, so a pump without them keeps the heating figures.

## What the energy figures are

Inputs 331–339 are in no Thermia document. They come in two sets of four:

| What                       | Heating   | Hot water |
| -------------------------- | --------- | --------- |
| Electricity used (kWh)     | input 331 | input 336 |
| Heat delivered (kWh)       | input 332 | input 337 |
| COP, delivered ÷ used, ×10 | input 333 | input 338 |
| From the borehole (kWh)    | input 334 | input 339 |

Each figure is a **rolling 24 hours**, a whole number of kWh that changes on the
hour. They are plain measurements, not running totals, and do not belong in the
Energy dashboard.

**The heating set counts heating only.** Energy used while the pump makes hot
water is left out of 331–334, so _Reported COP_ is a heating COP. Add the hot
water set to get the pump's whole picture.

**The hot water set answers on firmware 17.3.145 and 18.0.20.** It was noticed
after the update to 18.0.20, but a dump of the same pump taken on 17.3.145
(4 November 2026) already has it, with the COP at 3.3 and the three energy
figures at 0, most likely because no hot water run fell in the preceding 24
hours. On a Calibra Eco 8 on 30 November 2026 it read 1 kWh used, 3 kWh
delivered, COP 2.6 and 2 kWh from the borehole, consistent with each other.
Firmware older than 17.3 is untested and may not answer it.

## No electric meter module needed

The power and energy values above are the controller's own estimate, not a
measurement. A pump without the electric meter module reports them all the same.

## How close the estimates are

### Power (input 158)

Checked on a Calibra Eco 8 without the module, against a separate meter on the
pump's electrical supply, over 24 hours in late November 2026: hour by hour the
estimate ran **1.7 % under** the meter on average, between 2.5 % under and 0.7 %
over, at loads from 1.0 to 2.4 kW, about 20 W while running.

On a Calibra Cool 7 with Thermia's own meter
([#28](https://github.com/JanJoh/thermiagenesis/issues/28)) the gap was bigger:

| Load                           | Estimate | Meter   | Gap         |
| ------------------------------ | -------- | ------- | ----------- |
| Standby, compressor off        | 0 W      | 58 W    | 58 W        |
| About 0.5 kW                   | 490 W    | 548 W   | 58 W (11 %) |
| About 1.5 kW                   | 1 420 W  | 1 503 W | 83 W (6 %)  |
| About 4 kW, internal heater on | 4 000 W  | 4 174 W | 174 W (4 %) |

The estimate appears to leave out the condenser circulation pump: at standby the
meter read 58 W with that pump at 50 % while the estimate read 0. The gap grows
with load. The round 4 000 W with the internal heater running may mean the heater
is counted at its nominal power, but that is a guess.

Treat the estimate as a few percent low, and more than that at low load.

### Energy (input 331)

Tested against the meter over **95 hourly readings**, 26–30 November 2026,
across the firmware update from 17.3.145 to 18.0.20, with nine hot water runs in
the period. For each hour, take what the meter counted over the preceding 24
hours, and either keep or subtract what it counted while the diverting valve
pointed at hot water:

| Assumption   | Within 1 kWh of the pump | Average miss |
| ------------ | ------------------------ | ------------ |
| All energy   | 15 of 95                 | 3.3 kWh      |
| Heating only | 95 of 95                 | 0.2 kWh      |

In the 81 hours where hot water made a clear difference (1.5 kWh or more in the
window), heating only was within 1 kWh every time and all energy only twice. The
pump's figure runs about 2.5 % under the meter's heating-only energy, in line
with the power estimate. Delivered heat and COP behave the same way: the COP the
pump reports agrees with delivered ÷ used to within 0.04 on average.

The figures also survive a restart. After the firmware update they read 0 for an
hour and then came back with the full 24 hours, so the controller keeps its
hourly history through a reboot.

## The electric meter (optional module)

With Thermia's optional electric meter (a Carlo Gavazzi meter on a Calibra), the
meter's own readings are available on both register maps since 1.2.0: current,
voltage and power per phase, line-to-line voltages, and the kWh total. Checked
against a real meter in [#28](https://github.com/JanJoh/thermiagenesis/issues/28).

- **Electric Meter Total Power** (1.3.0) adds the three phase powers. The meter
  reports power per phase only. The sensor is unavailable rather than a partial
  sum when a phase is missing. New installs show it in kW, so it can share a
  statistics graph with the pump's own kW sensors; an existing install keeps
  W, and can switch in the entity's settings (Unit of measurement).
  The phase sensors stay in W, which is what the meter reports.
- **Electric Meter Kwh Total** (input 83–84) counts up and can go in the Energy
  dashboard.
- **Electric Meter Kwh Total (whole kWh)** (input 81, called _Meter Value_
  before 1.3.0) appears to be the same total without decimals, in a single 16-bit
  register that rolls over at 65 535 kWh. Use the one above instead.

## Smart grid registers

_Power Consumption Control Mode_ is left a number, because its meaning depends
on how the pump is set up: in SG-Ready mode 0 normal, 1 load-up, 2 EVU, 3 boost;
in PL/LU mode 0 normal, 1 power limit, 2 load-up, 3 power limit. Nothing is
written to either smart grid register.

_Comfort Mode_ (input 82), which used to show a bare number, shows its name:
EVU, Normal, Comfort or Boost.
