# No Shield Surf Damage for TOTK

A patcher for The Legend of Zelda: Tears of the Kingdom 1.4.3 that sets the shield surfing durability damage ratio to zero. It builds the mod from your local game files.

## Build and install

1. Install Python 3.14 or newer. The patcher expects a TOTK 1.4.3 installation with `totk-install.json` beside the `romfs` folder, and `index.json` and `romfs.bin` inside `romfs`.
2. Download [patch_shields.py](patch_shields.py) and run this command from its folder in PowerShell. Replace the example path with your own.

   ```powershell
   python patch_shields.py "C:\path\to\TOTK\romfs"
   ```

3. Copy the generated `No_Surfing_Shield_Damage_143` folder into your installation’s `mods` folder. The resulting layout should be `mods/No_Surfing_Shield_Damage_143/romfs/Pack/Actor`.
4. To uninstall, remove `No_Surfing_Shield_Damage_143` from `mods`.

The patcher writes `shield_patch_report.json` with the original values and offsets. Mods that replace the same shield actor packs may conflict.
