import argparse
import json
import struct
from pathlib import Path
from compression import zstd

parser = argparse.ArgumentParser(description="Build the TOTK 1.4.3 shield surfing mod.")
parser.add_argument("romfs", type=Path, help="Directory containing index.json and romfs.bin")
romfs = parser.parse_args().romfs
manifest = json.loads((romfs.parent / "totk-install.json").read_text(encoding="utf-8"))
if manifest.get("version") != "1.4.3":
    parser.error("This patcher requires TOTK 1.4.3.")
index = {entry["path"]: entry for entry in json.loads((romfs / "index.json").read_text(encoding="utf-8"))["files"]}


def read_pack(image, path):
    entry = index[path]
    image.seek(entry["offset"])
    return image.read(entry["size"])


def members(data):
    header = struct.unpack_from("<H", data, 4)[0]
    start = struct.unpack_from("<I", data, 12)[0]
    count = struct.unpack_from("<H", data, header + 6)[0]
    names = header + 12 + count * 16 + 8
    for i in range(count):
        _, attributes, low, high = struct.unpack_from("<4I", data, header + 12 + i * 16)
        name = names + (attributes & 0xffffff) * 4
        yield data[name:data.index(0, name)].decode(), start + low, start + high


def patch_pack(original):
    patched = bytearray(original)
    changes = []
    for name, low, high in members(original):
        if "/ShieldParam/" not in name:
            continue
        data = original[low:high]
        if data[:2] != b"YB":
            raise ValueError(f"Unexpected BYML header in {name}")
        keys, root = struct.unpack_from("<I4xI", data, 4)
        if data[root] != 0xc1:
            raise ValueError(f"Unexpected BYML root in {name}")
        for i in range(int.from_bytes(data[root + 1:root + 4], "little")):
            entry = root + 4 + 8 * i
            key = int.from_bytes(data[entry:entry + 3], "little")
            offset = keys + struct.unpack_from("<I", data, keys + 4 + 4 * key)[0]
            if data[offset:data.index(0, offset)] != b"ShieldSurfingDamageRatio":
                continue
            if data[entry + 3] != 0xd2:
                raise ValueError(f"Unexpected shield surfing ratio type in {name}")
            value_offset = entry + 4
            old = struct.unpack_from("<f", data, value_offset)[0]
            struct.pack_into("<f", patched, low + value_offset, 0.0)
            changes.append({"member": name, "old": old, "offset": low + value_offset})
    return patched, changes


output = Path("No_Surfing_Shield_Damage_143/romfs")
report = []
with (romfs / "romfs.bin").open("rb") as image:
    dictionaries = {}
    dictionary_pack = zstd.decompress(read_pack(image, "Pack/ZsDic.pack.zs"))
    for _, low, high in members(dictionary_pack):
        dictionary = zstd.ZstdDict(dictionary_pack[low:high])
        dictionaries[dictionary.dict_id] = dictionary
    for path in index:
        if not (path.startswith("Pack/Actor/Weapon_Shield_") and path.endswith(".pack.zs")):
            continue
        raw = read_pack(image, path)
        dictionary = dictionaries.get(zstd.get_frame_info(raw).dictionary_id)
        original = zstd.decompress(raw, zstd_dict=dictionary)
        patched, changes = patch_pack(original)
        if not changes:
            continue
        allowed = {change["offset"] + i for change in changes for i in range(4)}
        if len(original) != len(patched) or any(a != b and i not in allowed for i, (a, b) in enumerate(zip(original, patched))):
            raise ValueError(f"Unexpected change in {path}")
        compressed = zstd.compress(patched, level=10, zstd_dict=dictionary)
        if zstd.decompress(compressed, zstd_dict=dictionary) != patched:
            raise ValueError(f"Compression verification failed for {path}")
        destination = output / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(compressed)
        report.append({"path": path, "changes": changes, "original_size": len(original)})

if not report:
    parser.error("No shield surfing durability parameters were found.")
Path("shield_patch_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(f"Patched {len(report)} shield packs. Output: {output.parent}")
