#!/usr/bin/env python3
"""Convert Aetheria Java Fabric melee weapons to classic minecraft:item/handheld models.

Rewrites items/<id>.json and models/item/<id>.json for all 24 melee weapons
(12 standalone + 12 class weapons) so they render using Minecraft's classic
diagonal handheld layout instead of blocky *_3d.json display_context overrides.

Leaves non-weapon 3D relics, armor, textures, and Bedrock packs untouched.
"""

from __future__ import annotations

import json
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "java-fabric" / "src" / "main" / "resources" / "assets" / "aetheria"
ITEMS_DIR = ASSETS_DIR / "items"
MODELS_DIR = ASSETS_DIR / "models" / "item"
TEXTURES_DIR = ASSETS_DIR / "textures" / "item"

STANDALONE_MELEE_WEAPONS: tuple[str, ...] = (
    "aco_sword",
    "mithril_sword",
    "adamantita_sword",
    "ignis_greatsword",
    "celestial_blade",
    "aether_lance",
    "runeblade",
    "lamina_do_abismo",
    "machado_do_guerreiro",
    "martelo_do_paladino",
    "adaga_do_assassino",
    "punhal_carmesim",
)

CLASS_MELEE_WEAPONS: tuple[str, ...] = (
    "guerreiro_1_arma",
    "guerreiro_2_arma",
    "guerreiro_3_arma",
    "paladino_1_arma",
    "paladino_2_arma",
    "paladino_3_arma",
    "assassino_1_arma",
    "assassino_2_arma",
    "assassino_3_arma",
    "vampiro_1_arma",
    "vampiro_2_arma",
    "vampiro_3_arma",
)

ALL_MELEE_WEAPONS: tuple[str, ...] = STANDALONE_MELEE_WEAPONS + CLASS_MELEE_WEAPONS

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def validate_rgba_png(path: Path) -> tuple[int, int, int]:
    """Validate that path is a non-empty RGBA PNG with at least one opaque pixel.

    Returns (width, height, opaque_pixel_count).
    """
    if not path.is_file():
        raise FileNotFoundError(f"Missing texture: {path}")
    raw = path.read_bytes()
    if len(raw) == 0:
        raise ValueError(f"Empty texture file: {path}")
    if raw[:8] != PNG_SIGNATURE:
        raise ValueError(f"Invalid PNG signature: {path}")

    pos = 8
    width = height = bit_depth = color_type = interlace = None
    idat_chunks: list[bytes] = []
    saw_iend = False

    while pos < len(raw):
        if pos + 8 > len(raw):
            raise ValueError(f"Truncated PNG chunk header: {path}")
        length, ctype = struct.unpack(">I4s", raw[pos : pos + 8])
        pos += 8
        if pos + length + 4 > len(raw):
            raise ValueError(f"Truncated PNG chunk body: {path}")
        data = raw[pos : pos + length]
        pos += length + 4  # skip CRC

        if ctype == b"IHDR":
            width, height, bit_depth, color_type, _comp, _filt, interlace = struct.unpack(
                ">IIBBBBB", data
            )
        elif ctype == b"IDAT":
            idat_chunks.append(data)
        elif ctype == b"IEND":
            saw_iend = True
            break

    if not saw_iend or width is None or height is None:
        raise ValueError(f"Incomplete PNG structure: {path}")
    if width <= 0 or height <= 0:
        raise ValueError(f"Invalid PNG dimensions {width}x{height}: {path}")
    if color_type != 6:
        raise ValueError(f"Expected RGBA PNG (color_type=6), got {color_type}: {path}")
    if bit_depth != 8:
        raise ValueError(f"Expected 8-bit RGBA PNG, got bit_depth={bit_depth}: {path}")

    opaque = -1
    if interlace == 0 and idat_chunks:
        decompressed = zlib.decompress(b"".join(idat_chunks))
        stride = width * 4
        expected = height * (1 + stride)
        if len(decompressed) != expected:
            raise ValueError(f"Unexpected PNG scanline buffer size in {path}")
        prev = bytearray(stride)
        opaque = 0
        offset = 0
        for _ in range(height):
            filt = decompressed[offset]
            row = bytearray(decompressed[offset + 1 : offset + 1 + stride])
            offset += 1 + stride
            if filt == 1:  # Sub
                for i in range(4, stride):
                    row[i] = (row[i] + row[i - 4]) & 0xFF
            elif filt == 2:  # Up
                for i in range(stride):
                    row[i] = (row[i] + prev[i]) & 0xFF
            elif filt == 3:  # Average
                for i in range(stride):
                    left = row[i - 4] if i >= 4 else 0
                    row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
            elif filt == 4:  # Paeth
                for i in range(stride):
                    a = row[i - 4] if i >= 4 else 0
                    b = prev[i]
                    c = prev[i - 4] if i >= 4 else 0
                    p = a + b - c
                    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                    pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                    row[i] = (row[i] + pr) & 0xFF
            elif filt != 0:
                raise ValueError(f"Unknown PNG filter {filt} in {path}")
            for i in range(3, stride, 4):
                if row[i] > 0:
                    opaque += 1
            prev = row
        if opaque == 0:
            raise ValueError(f"Fully transparent texture (0 opaque pixels): {path}")

    return width, height, opaque


def write_json_if_changed(path: Path, payload: dict) -> bool:
    """Write formatted JSON with trailing newline; return True if file changed."""
    content = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if path.is_file() and path.read_text(encoding="utf-8") == content:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def main() -> int:
    if len(ALL_MELEE_WEAPONS) != 24:
        raise AssertionError(f"Expected 24 melee weapons, got {len(ALL_MELEE_WEAPONS)}")

    items_updated: list[str] = []
    models_updated: list[str] = []
    verified_textures: list[str] = []

    for weapon_id in ALL_MELEE_WEAPONS:
        texture_path = TEXTURES_DIR / f"{weapon_id}.png"
        width, height, opaque = validate_rgba_png(texture_path)
        verified_textures.append(f"{weapon_id} ({width}x{height}, {opaque}px)")

        model_payload = {
            "parent": "minecraft:item/handheld",
            "textures": {
                "layer0": f"aetheria:item/{weapon_id}",
            },
        }
        item_payload = {
            "model": {
                "type": "minecraft:model",
                "model": f"aetheria:item/{weapon_id}",
            },
        }

        if write_json_if_changed(MODELS_DIR / f"{weapon_id}.json", model_payload):
            models_updated.append(weapon_id)
        if write_json_if_changed(ITEMS_DIR / f"{weapon_id}.json", item_payload):
            items_updated.append(weapon_id)

    print(
        f"Verified {len(verified_textures)}/{len(ALL_MELEE_WEAPONS)} RGBA melee weapon textures."
    )
    print(
        f"models/item/: {len(ALL_MELEE_WEAPONS)} set to minecraft:item/handheld "
        f"({len(models_updated)} updated)."
    )
    print(
        f"items/: {len(ALL_MELEE_WEAPONS)} set to minecraft:model "
        f"({len(items_updated)} updated)."
    )
    if items_updated:
        print(f"Removed 3D/select overrides from ({len(items_updated)}): {', '.join(items_updated)}")
    if models_updated:
        print(f"Updated model JSONs ({len(models_updated)}): {', '.join(models_updated)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
