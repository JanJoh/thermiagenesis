# Installation and upgrading

## Install

Thermia Genesis is in the default [HACS](https://hacs.xyz/) catalog.

1. In HACS, search for **Thermia Genesis** and download it. You can also
   [open it in HACS directly](https://my.home-assistant.io/redirect/hacs_repository/?owner=JanJoh&repository=thermiagenesis&category=integration).
2. Restart Home Assistant.
3. Go to **Settings → Devices & Services → + Add Integration → Thermia Genesis**
   and enter:
   - **Host** and **port** (`502`) of the pump's Modbus TCP interface.
   - **Register map**, `inverter` or `mega`. A Calibra uses `mega`; see
     [known rough edges](known-rough-edges.md) for why neither is an exact fit.
   - **Model** (optional). Whatever you type, say _Calibra Eco 8_ or
     _Sigrin 13 Duo_, is shown as the device's model. You can change it later
     under **Configure**.

Requires Home Assistant **2024.1.0** or newer. Modbus TCP must be enabled on the
pump, and changing that setting usually needs the installer's service code.

### Not showing up in the search?

Add it as a custom repository instead: HACS → ⋮ → **Custom repositories** →
`JanJoh/thermiagenesis`, category **Integration**, then download it from there.
The result is the same.

## Coming from CJNE's original integration

**Uninstall it first.** Recent Home Assistant/HACS won't overwrite a
`custom_components/thermiagenesis` folder that's owned by a _different_ source.
Installing this on top of [CJNE's](https://github.com/CJNE/thermiagenesis) can
therefore fail to copy the files.

1. Remove CJNE's version in HACS, or delete its
   `custom_components/thermiagenesis` folder.
2. Restart Home Assistant.
3. Install this one as above.

Your config entry, entities, history and automations are keyed by domain and
entity ID, so they carry over unchanged. Only the source of the code changes.

## Updating from a pre-1.0.0 install (HACS)

**If you added this integration as a HACS custom repository before 2026-11-20,
HACS may not offer the 1.0.0 update.** It errors with something like _"unknown
repository ID"_. The project was re-created as a standalone, non-fork
repository, which changed its GitHub repository ID, and HACS keys custom
repositories by that ID.

Switch to the catalog entry:

1. HACS → **Thermia Genesis** → ⋮ → **Remove**. This removes the HACS
   _download_ only, not your devices or entities.
2. HACS → ⋮ → **Custom repositories** → remove `JanJoh/thermiagenesis` if it's
   still listed. You don't need to add it again, because the integration is in
   the default HACS catalog now.
3. Search HACS for **Thermia Genesis**, download it (now 1.0.0+) and
   **restart** Home Assistant.

**Do not** delete the integration from _Settings → Devices & Services_. That
removes the config entry and erases your entity renames, areas, and anything
referencing those entities. The steps above touch only the HACS download, so
your devices, entities, history and automations are preserved.
