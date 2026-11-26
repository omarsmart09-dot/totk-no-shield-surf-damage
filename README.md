# No Shield Surf Damage for TOTK

A mod for The Legend of Zelda: Tears of the Kingdom 1.4.3 that sets the shield surfing durability damage ratio to zero.

## Install the ready-made mod

If you have a decompiled TOTK 1.4.3 setup and already have the ready-made `No_Surfing_Shield_Damage_143` folder, just put that folder inside your game’s `mods` folder. That’s how I installed it. **No Python is needed for this step.**

The resulting layout should be `mods/No_Surfing_Shield_Damage_143/romfs/Pack/Actor`. To uninstall, remove the `No_Surfing_Shield_Damage_143` folder from `mods`.

## Generate the mod folder from this repository

This repository provides the patcher. If you need to generate the mod folder yourself, use Python 3.14 or newer. The patcher expects a TOTK 1.4.3 installation with `totk-install.json` beside the `romfs` folder, and `index.json` and `romfs.bin` inside `romfs`.

Download [patch_shields.py](patch_shields.py) and run this command from its folder in PowerShell. Replace the example path with your own.

```powershell
python patch_shields.py "C:\path\to\TOTK\romfs"
```

Copy the generated mod folder into `mods` as described above. The patcher also writes `shield_patch_report.json` with the original values and offsets. Mods that replace the same shield actor packs may conflict.
