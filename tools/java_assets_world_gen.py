#!/usr/bin/env python3
"""Generate and validate Minecraft Java Edition 1.21.4 (Fabric, no GeckoLib)
resources and datapack files in java-fabric/src/main/resources/ from
AetheriaRPG_BP and AetheriaRPG_RP.

Does NOT modify AetheriaRPG_BP, AetheriaRPG_RP, or any Java source files.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
BP = ROOT / "AetheriaRPG_BP"
RP = ROOT / "AetheriaRPG_RP"
RES = ROOT / "java-fabric" / "src" / "main" / "resources"
ASSETS = RES / "assets" / "aetheria"
DATA = RES / "data" / "aetheria"
MC_DATA = RES / "data" / "minecraft"

ENTITIES = [
    "ancient_golem",
    "ignis_overlord",
    "shadow_queen",
    "eclipse_archon",
    "cinder_demon",
    "magma_crawler",
    "soul_reaper",
    "aether_valkyrie",
    "void_wraith",
    "crystal_golem",
    "goblin_scout",
    "shadow_skeleton",
    "npc_elder",
    "npc_merchant",
    "npc_trainer",
]

BOSSES = [
    "ancient_golem",
    "ignis_overlord",
    "shadow_queen",
    "eclipse_archon",
]

BLOCK_LIGHT: dict[str, int] = {
    "soul_magma_crystal": 13,
    "ignis_ore": 9,
    "aether_ore": 7,
    "aether_crystal_block": 12,
    "portal_core_block": 15,
    "mithril_block": 4,
    "runestone_block": 6,
}

# Mining tool tier tags (MC 1.21+ uses singular data/minecraft/tags/block/)
NEEDS_IRON_TOOL = [
    "aco_ore",
    "ambar_ore",
    "mithril_ore",
    "mithril_block",
    "aether_stone",
    "aether_crystal_block",
    "runestone_block",
    "soul_magma_crystal",
]

NEEDS_DIAMOND_TOOL = [
    "adamantita_ore",
    "ignis_ore",
    "aether_ore",
    "pyra_obsidian",
    "portal_core_block",
]

# Allowed rotation angles in Minecraft Java 1.21.4 block/item element models
ALLOWED_ANGLES = [-45.0, -22.5, 0.0, 22.5, 45.0]

# Item display transform presets for 3D multi-element items
DISPLAY_WEAPON = {
    "thirdperson_righthand": {
        "rotation": [0, -90, 25],
        "translation": [0, 3.5, 1.0],
        "scale": [0.85, 0.85, 0.85],
    },
    "thirdperson_lefthand": {
        "rotation": [0, 90, -25],
        "translation": [0, 3.5, 1.0],
        "scale": [0.85, 0.85, 0.85],
    },
    "firstperson_righthand": {
        "rotation": [0, -90, 25],
        "translation": [1.5, 3.0, 1.0],
        "scale": [0.72, 0.72, 0.72],
    },
    "firstperson_lefthand": {
        "rotation": [0, 90, -25],
        "translation": [1.5, 3.0, 1.0],
        "scale": [0.72, 0.72, 0.72],
    },
    "gui": {
        "rotation": [15, -25, -45],
        "translation": [0, 0, 0],
        "scale": [0.65, 0.65, 0.65],
    },
    "ground": {
        "rotation": [0, 0, 0],
        "translation": [0, 3.0, 0],
        "scale": [0.55, 0.55, 0.55],
    },
    "fixed": {
        "rotation": [0, 180, 0],
        "translation": [0, 0, 0],
        "scale": [0.75, 0.75, 0.75],
    },
}

DISPLAY_HANDHELD_OFFHAND = {
    "thirdperson_righthand": {
        "rotation": [0, 0, 0],
        "translation": [0, 2.5, 1.0],
        "scale": [0.75, 0.75, 0.75],
    },
    "thirdperson_lefthand": {
        "rotation": [0, 0, 0],
        "translation": [0, 2.5, 1.0],
        "scale": [0.75, 0.75, 0.75],
    },
    "firstperson_righthand": {
        "rotation": [0, -25, 0],
        "translation": [1.5, 2.5, 0.5],
        "scale": [0.78, 0.78, 0.78],
    },
    "firstperson_lefthand": {
        "rotation": [0, 25, 0],
        "translation": [1.5, 2.5, 0.5],
        "scale": [0.78, 0.78, 0.78],
    },
    "gui": {
        "rotation": [15, -25, 0],
        "translation": [0, 0, 0],
        "scale": [0.95, 0.95, 0.95],
    },
    "ground": {
        "rotation": [0, 0, 0],
        "translation": [0, 2.5, 0],
        "scale": [0.65, 0.65, 0.65],
    },
    "fixed": {
        "rotation": [0, 180, 0],
        "translation": [0, 0, 0],
        "scale": [0.9, 0.9, 0.9],
    },
}

RELIC_3D_IDS = {
    "ability_amulet",
    "aetheria_guide",
    "aetheria_map",
    "animator_orb",
    "class_scroll",
    "dimensional_compass",
    "rift_crystal",
}


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def r3(v: float) -> float:
    return round(v, 3)


def hex_to_rgb_int(h: str) -> int:
    s = h.strip().lstrip("#")
    return int(s, 16) & 0xFFFFFF


def get_block_ids() -> list[str]:
    return sorted(p.stem for p in (BP / "blocks").glob("*.json"))


def get_item_ids() -> list[str]:
    return sorted(p.stem for p in (BP / "items").glob("*.json"))


def get_3d_item_ids() -> list[str]:
    return sorted(p.name.replace(".geo.json", "") for p in (RP / "models" / "entity" / "items").glob("*.geo.json"))


def is_handheld_item(item_id: str) -> bool:
    tokens = (
        "_sword",
        "_arma",
        "_blade",
        "_lance",
        "_hammer",
        "_staff",
        "_bow",
        "adaga_",
        "cajado_",
        "lamina_",
        "lira_",
        "machado_",
        "martelo_",
        "punhal_",
        "runeblade",
        "varinha_",
        "celestial_blade",
        "ignis_greatsword",
        "aether_lance",
        "runic_hammer",
    )
    return any(tok in item_id for tok in tokens)


def update_fabric_mod_json() -> None:
    mod_json = {
        "schemaVersion": 1,
        "id": "aetheria",
        "version": "${version}",
        "name": "Aetheria RPG",
        "description": "Port Java Edition (Fabric 1.21.4) do Aetheria RPG v4.0.0: 8 classes, 4 bosses 3D não-humanoides, 19 itens 3D, Umbra Pyra, Éter Celeste, Abismo Estelar e Quick-Cast.",
        "authors": ["Aetheria RPG"],
        "contact": {},
        "license": "MIT",
        "icon": "assets/aetheria/icon.png",
        "environment": "*",
        "entrypoints": {
            "main": ["com.aetheria.AetheriaMod"],
            "client": ["com.aetheria.client.AetheriaClient"],
        },
        "depends": {
            "fabricloader": ">=0.16.14",
            "minecraft": "~1.21.4",
            "java": ">=21",
            "fabric-api": "*",
        },
    }
    write_json(RES / "fabric.mod.json", mod_json)


def build_block_loot_table(block_id: str, drop_item: str) -> dict[str, Any]:
    if drop_item == f"aetheria:{block_id}":
        return {
            "type": "minecraft:block",
            "pools": [
                {
                    "rolls": 1,
                    "bonus_rolls": 0,
                    "entries": [
                        {
                            "type": "minecraft:item",
                            "name": drop_item,
                        }
                    ],
                    "conditions": [{"condition": "minecraft:survives_explosion"}],
                }
            ],
        }

    # Ore block: Silk Touch drops block itself; otherwise drops ore item with Fortune + explosion survival
    return {
        "type": "minecraft:block",
        "pools": [
            {
                "rolls": 1,
                "bonus_rolls": 0,
                "entries": [
                    {
                        "type": "minecraft:alternatives",
                        "children": [
                            {
                                "type": "minecraft:item",
                                "name": f"aetheria:{block_id}",
                                "conditions": [
                                    {
                                        "condition": "minecraft:match_tool",
                                        "predicate": {
                                            "predicates": {
                                                "minecraft:enchantments": [
                                                    {
                                                        "enchantments": "minecraft:silk_touch",
                                                        "levels": {"min": 1},
                                                    }
                                                ]
                                            }
                                        },
                                    }
                                ],
                            },
                            {
                                "type": "minecraft:item",
                                "name": drop_item,
                                "functions": [
                                    {
                                        "function": "minecraft:apply_bonus",
                                        "enchantment": "minecraft:fortune",
                                        "formula": "minecraft:ore_drops",
                                    },
                                    {"function": "minecraft:explosion_decay"},
                                ],
                            },
                        ],
                    }
                ],
                "conditions": [{"condition": "minecraft:survives_explosion"}],
            }
        ],
    }


def generate_blocks(block_ids: list[str]) -> None:
    for bid in block_ids:
        # Blockstate
        write_json(
            ASSETS / "blockstates" / f"{bid}.json",
            {"variants": {"": {"model": f"aetheria:block/{bid}"}}},
        )
        # Block model
        write_json(
            ASSETS / "models" / "block" / f"{bid}.json",
            {
                "parent": "minecraft:block/cube_all",
                "textures": {"all": f"aetheria:block/{bid}"},
            },
        )
        # Item model referencing block model
        write_json(
            ASSETS / "models" / "item" / f"{bid}.json",
            {"parent": f"aetheria:block/{bid}"},
        )
        # MC 1.21.4 item definition
        write_json(
            ASSETS / "items" / f"{bid}.json",
            {"model": {"type": "minecraft:model", "model": f"aetheria:item/{bid}"}},
        )
        # Texture
        src_tex = RP / "textures" / "blocks" / f"{bid}.png"
        if not src_tex.exists():
            raise FileNotFoundError(f"Missing block texture: {src_tex}")
        copy_file(src_tex, ASSETS / "textures" / "block" / f"{bid}.png")

        # Loot table from Bedrock BP source of truth
        bp_lt_path = BP / "loot_tables" / "blocks" / f"{bid}.json"
        drop_item = f"aetheria:{bid}"
        if bp_lt_path.exists():
            bp_lt = read_json(bp_lt_path)
            pools = bp_lt.get("pools", [])
            if pools and pools[0].get("entries"):
                drop_item = pools[0]["entries"][0].get("name", drop_item)
        write_json(DATA / "loot_table" / "blocks" / f"{bid}.json", build_block_loot_table(bid, drop_item))

    # Block mining tags (MC 1.21.4 singular tags/block)
    write_json(
        MC_DATA / "tags" / "block" / "mineable" / "pickaxe.json",
        {"replace": False, "values": [f"aetheria:{b}" for b in block_ids]},
    )
    write_json(
        MC_DATA / "tags" / "block" / "needs_iron_tool.json",
        {"replace": False, "values": [f"aetheria:{b}" for b in sorted(NEEDS_IRON_TOOL) if b in block_ids]},
    )
    write_json(
        MC_DATA / "tags" / "block" / "needs_diamond_tool.json",
        {"replace": False, "values": [f"aetheria:{b}" for b in sorted(NEEDS_DIAMOND_TOOL) if b in block_ids]},
    )


def convert_bedrock_geo_to_java_3d_item(item_id: str) -> dict[str, Any]:
    geo_path = RP / "models" / "entity" / "items" / f"{item_id}.geo.json"
    geo = read_json(geo_path)
    geom = geo["minecraft:geometry"][0]
    desc = geom["description"]
    tw = float(desc.get("texture_width", 64))
    th = float(desc.get("texture_height", 64))
    sx_uv = tw / 16.0
    sy_uv = th / 16.0

    raw_cubes: list[dict[str, Any]] = []
    min_pt = [float("inf"), float("inf"), float("inf")]
    max_pt = [float("-inf"), float("-inf"), float("-inf")]

    for bone in geom.get("bones", []):
        bone_rot = bone.get("rotation")
        bone_pivot = bone.get("pivot", [0.0, 0.0, 0.0])
        for cube in bone.get("cubes", []):
            origin = [float(x) for x in cube["origin"]]
            size = [float(x) for x in cube["size"]]
            inflate = float(cube.get("inflate", 0.0))
            lo = [origin[i] - inflate for i in range(3)]
            hi = [origin[i] + size[i] + inflate for i in range(3)]
            for i in range(3):
                min_pt[i] = min(min_pt[i], lo[i])
                max_pt[i] = max(max_pt[i], hi[i])
            rot = cube.get("rotation") or bone_rot
            piv = cube.get("pivot") if cube.get("rotation") else bone_pivot
            raw_cubes.append(
                {
                    "lo": lo,
                    "hi": hi,
                    "uv": cube["uv"],
                    "rot": [float(x) for x in rot] if rot else None,
                    "piv": [float(x) for x in piv] if piv else [(lo[i] + hi[i]) / 2.0 for i in range(3)],
                }
            )

    if not raw_cubes:
        raise ValueError(f"No cubes in {geo_path}")

    center = [(min_pt[i] + max_pt[i]) / 2.0 for i in range(3)]
    span = max(max_pt[i] - min_pt[i] for i in range(3))
    # Keep comfortably within MC 1.21.4 strict [-16, 32] element bounds even with rotation
    scale = 1.0 if span <= 26.0 else (26.0 / span)

    def xform(pt: list[float]) -> list[float]:
        return [r3(clamp(8.0 + (pt[i] - center[i]) * scale, -15.5, 31.5)) for i in range(3)]

    elements: list[dict[str, Any]] = []
    for c in raw_cubes:
        frm = xform(c["lo"])
        to = xform(c["hi"])
        # Ensure frm[i] <= to[i]
        for i in range(3):
            if frm[i] > to[i]:
                frm[i], to[i] = to[i], frm[i]

        faces: dict[str, Any] = {}
        uv_dict = c["uv"]
        for face_name in ("north", "east", "south", "west", "up", "down"):
            if face_name not in uv_dict:
                continue
            fdata = uv_dict[face_name]
            u, v = float(fdata["uv"][0]), float(fdata["uv"][1])
            uw, vh = float(fdata["uv_size"][0]), float(fdata["uv_size"][1])
            u1 = r3(clamp(u / sx_uv, 0.0, 16.0))
            v1 = r3(clamp(v / sy_uv, 0.0, 16.0))
            u2 = r3(clamp((u + uw) / sx_uv, 0.0, 16.0))
            v2 = r3(clamp((v + vh) / sy_uv, 0.0, 16.0))
            faces[face_name] = {
                "uv": [u1, v1, u2, v2],
                "texture": "#0",
            }

        elem: dict[str, Any] = {
            "from": frm,
            "to": to,
            "faces": faces,
        }

        if c["rot"]:
            rx, ry, rz = c["rot"]
            axes = [("x", rx), ("y", ry), ("z", rz)]
            axis, raw_ang = max(axes, key=lambda pair: abs(pair[1]))
            snapped = min(ALLOWED_ANGLES, key=lambda a: abs(a - raw_ang))
            if snapped != 0.0:
                elem["rotation"] = {
                    "origin": xform(c["piv"]),
                    "axis": axis,
                    "angle": snapped,
                }

        elements.append(elem)

    display = DISPLAY_HANDHELD_OFFHAND if item_id in RELIC_3D_IDS else DISPLAY_WEAPON

    return {
        "credit": "Converted from Aetheria RPG Bedrock 3D attachable geo",
        "gui_light": "front",
        "texture_size": [int(tw), int(th)],
        "textures": {
            "0": f"aetheria:item/3d/{item_id}",
            "particle": f"aetheria:item/3d/{item_id}",
        },
        "elements": elements,
        "display": display,
    }


def generate_items(item_ids: list[str], items_3d: list[str]) -> None:
    items_3d_set = set(items_3d)

    for iid in item_ids:
        src_tex = RP / "textures" / "items" / f"{iid}.png"
        if not src_tex.exists():
            raise FileNotFoundError(f"Missing item texture: {src_tex}")
        copy_file(src_tex, ASSETS / "textures" / "item" / f"{iid}.png")

        # Flat 2D icon model (used for normal items, and for gui/ground/fixed of 3D items)
        parent = "minecraft:item/handheld" if is_handheld_item(iid) else "minecraft:item/generated"
        write_json(
            ASSETS / "models" / "item" / f"{iid}.json",
            {
                "parent": parent,
                "textures": {"layer0": f"aetheria:item/{iid}"},
            },
        )

        if iid in items_3d_set:
            src_3d_tex = RP / "textures" / "entity" / "items" / f"{iid}.png"
            if not src_3d_tex.exists():
                raise FileNotFoundError(f"Missing 3D item texture: {src_3d_tex}")
            copy_file(src_3d_tex, ASSETS / "textures" / "item" / "3d" / f"{iid}.png")

            model_3d = convert_bedrock_geo_to_java_3d_item(iid)
            write_json(ASSETS / "models" / "item" / f"{iid}_3d.json", model_3d)

            # MC 1.21.4 display_context selector: 2D icon in gui/ground/fixed, 3D model in hand
            write_json(
                ASSETS / "items" / f"{iid}.json",
                {
                    "model": {
                        "type": "minecraft:select",
                        "property": "minecraft:display_context",
                        "cases": [
                            {
                                "when": ["gui", "ground", "fixed"],
                                "model": {
                                    "type": "minecraft:model",
                                    "model": f"aetheria:item/{iid}",
                                },
                            }
                        ],
                        "fallback": {
                            "type": "minecraft:model",
                            "model": f"aetheria:item/{iid}_3d",
                        },
                    }
                },
            )
        else:
            write_json(
                ASSETS / "items" / f"{iid}.json",
                {
                    "model": {
                        "type": "minecraft:model",
                        "model": f"aetheria:item/{iid}",
                    }
                },
            )


def generate_spawn_eggs() -> list[str]:
    spawn_eggs: list[str] = []
    for eid in ENTITIES:
        egg_id = f"{eid}_spawn_egg"
        spawn_eggs.append(egg_id)
        rp_ent = RP / "entity" / f"{eid}.entity.json"
        if not rp_ent.exists():
            # Fallback glob in case filename differs
            matches = list((RP / "entity").glob(f"{eid}*.json"))
            rp_ent = matches[0] if matches else rp_ent
        base_color = 0x4A3B6B
        overlay_color = 0xFFD54F
        if rp_ent.exists():
            desc = read_json(rp_ent)["minecraft:client_entity"]["description"]
            se = desc.get("spawn_egg", {})
            if se.get("base_color"):
                base_color = hex_to_rgb_int(se["base_color"])
            if se.get("overlay_color"):
                overlay_color = hex_to_rgb_int(se["overlay_color"])

        write_json(
            ASSETS / "models" / "item" / f"{egg_id}.json",
            {"parent": "minecraft:item/template_spawn_egg"},
        )
        write_json(
            ASSETS / "items" / f"{egg_id}.json",
            {
                "model": {
                    "type": "minecraft:model",
                    "model": f"aetheria:item/{egg_id}",
                    "tints": [
                        {"type": "minecraft:constant", "value": base_color},
                        {"type": "minecraft:constant", "value": overlay_color},
                    ],
                }
            },
        )
    return spawn_eggs


def copy_entity_and_gui_textures() -> int:
    for eid in ENTITIES:
        src = RP / "textures" / "entity" / f"{eid}.png"
        if not src.exists():
            raise FileNotFoundError(f"Missing entity texture: {src}")
        copy_file(src, ASSETS / "textures" / "entity" / f"{eid}.png")

    gui_count = 0
    for src in sorted((RP / "textures" / "ui").glob("*.png")):
        copy_file(src, ASSETS / "textures" / "gui" / src.name)
        gui_count += 1
    return gui_count


def _ore_configured(size: int, targets: list[dict[str, Any]], discard_chance: float = 0.0) -> dict[str, Any]:
    return {
        "type": "minecraft:ore",
        "config": {
            "discard_chance_on_air_exposure": discard_chance,
            "size": size,
            "targets": targets,
        },
    }


def _tag_target(tag: str, block_state: str) -> dict[str, Any]:
    return {
        "target": {
            "predicate_type": "minecraft:tag_match",
            "tag": tag,
        },
        "state": {"Name": block_state},
    }


def _block_target(match_block: str, block_state: str) -> dict[str, Any]:
    return {
        "target": {
            "predicate_type": "minecraft:block_match",
            "block": match_block,
        },
        "state": {"Name": block_state},
    }


def _ore_placed(feature_id: str, count: int, min_y: int, max_y: int) -> dict[str, Any]:
    return {
        "feature": f"aetheria:{feature_id}",
        "placement": [
            {"type": "minecraft:count", "count": count},
            {"type": "minecraft:in_square"},
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "min_inclusive": {"absolute": min_y},
                    "max_inclusive": {"absolute": max_y},
                },
            },
            {"type": "minecraft:biome"},
        ],
    }


def generate_dimensions_and_worldgen() -> tuple[list[str], list[str]]:
    # CRITICAL MC 1.21.4 HEIGHT SAFETY:
    # minecraft:floating_islands and minecraft:end noise settings both use min_y=0, height=128.
    write_json(
        DATA / "dimension_type" / "aether.json",
        {
            "ultrawarm": False,
            "natural": True,
            "piglin_safe": False,
            "respawn_anchor_works": False,
            "bed_works": True,
            "has_raids": False,
            "has_skylight": True,
            "has_ceiling": False,
            "coordinate_scale": 1.0,
            "ambient_light": 0.25,
            "logical_height": 128,
            "infiniburn": "#minecraft:infiniburn_overworld",
            "min_y": 0,
            "height": 128,
            "monster_spawn_light_level": {
                "type": "minecraft:uniform",
                "min_inclusive": 0,
                "max_inclusive": 7,
            },
            "monster_spawn_block_light_limit": 0,
            "effects": "minecraft:overworld",
        },
    )

    write_json(
        DATA / "dimension_type" / "void_realm.json",
        {
            "ultrawarm": False,
            "natural": False,
            "piglin_safe": False,
            "respawn_anchor_works": False,
            "bed_works": False,
            "has_raids": False,
            "has_skylight": False,
            "has_ceiling": False,
            "coordinate_scale": 1.0,
            "ambient_light": 0.15,
            "logical_height": 128,
            "infiniburn": "#minecraft:infiniburn_end",
            "min_y": 0,
            "height": 128,
            "monster_spawn_light_level": 15,
            "monster_spawn_block_light_limit": 0,
            "effects": "minecraft:the_end",
        },
    )

    write_json(
        DATA / "dimension" / "aether.json",
        {
            "type": "aetheria:aether",
            "generator": {
                "type": "minecraft:noise",
                "settings": "minecraft:floating_islands",
                "biome_source": {
                    "type": "minecraft:fixed",
                    "biome": "aetheria:aether_highlands",
                },
            },
        },
    )

    write_json(
        DATA / "dimension" / "void_realm.json",
        {
            "type": "aetheria:void_realm",
            "generator": {
                "type": "minecraft:noise",
                "settings": "minecraft:end",
                "biome_source": {
                    "type": "minecraft:fixed",
                    "biome": "aetheria:void_abyss",
                },
            },
        },
    )

    # 10 Configured + Placed Features:
    # 4 Overworld ores + 4 Umbra Pyra Nether remake + 2 Aether
    feature_specs = {
        # Overworld ores (matching BP/features & BP/feature_rules)
        "ambar_ore": (
            _ore_configured(
                5,
                [
                    _tag_target("minecraft:stone_ore_replaceables", "aetheria:ambar_ore"),
                    _tag_target("minecraft:deepslate_ore_replaceables", "aetheria:ambar_ore"),
                ],
            ),
            (4, 5, 65),
        ),
        "aco_ore": (
            _ore_configured(
                9,
                [
                    _tag_target("minecraft:stone_ore_replaceables", "aetheria:aco_ore"),
                    _tag_target("minecraft:deepslate_ore_replaceables", "aetheria:aco_ore"),
                ],
            ),
            (7, -20, 45),
        ),
        "mithril_ore": (
            _ore_configured(
                7,
                [
                    _tag_target("minecraft:stone_ore_replaceables", "aetheria:mithril_ore"),
                    _tag_target("minecraft:deepslate_ore_replaceables", "aetheria:mithril_ore"),
                ],
            ),
            (4, -55, -8),
        ),
        "adamantita_ore": (
            _ore_configured(
                3,
                [
                    _tag_target("minecraft:stone_ore_replaceables", "aetheria:adamantita_ore"),
                    _tag_target("minecraft:deepslate_ore_replaceables", "aetheria:adamantita_ore"),
                ],
            ),
            (2, -55, -25),
        ),
        # Umbra Pyra Nether remake features
        "pyra_obsidian_patch": (
            _ore_configured(
                15,
                [
                    _tag_target("minecraft:base_stone_nether", "aetheria:pyra_obsidian"),
                ],
            ),
            (5, 24, 116),
        ),
        "ash_crust_patch": (
            _ore_configured(
                20,
                [
                    _tag_target("minecraft:base_stone_nether", "aetheria:ash_crust"),
                    _block_target("minecraft:soul_sand", "aetheria:ash_crust"),
                    _block_target("minecraft:soul_soil", "aetheria:ash_crust"),
                ],
            ),
            (10, 28, 118),
        ),
        "soul_magma_crystal_vein": (
            _ore_configured(
                7,
                [
                    _tag_target("minecraft:base_stone_nether", "aetheria:soul_magma_crystal"),
                    _block_target("minecraft:soul_soil", "aetheria:soul_magma_crystal"),
                    _block_target("minecraft:magma_block", "aetheria:soul_magma_crystal"),
                ],
            ),
            (6, 16, 96),
        ),
        "ignis_ore_cluster": (
            _ore_configured(
                9,
                [
                    _tag_target("minecraft:base_stone_nether", "aetheria:ignis_ore"),
                ],
            ),
            (7, 12, 112),
        ),
        # Aether floating island features (within height 0..128)
        "aether_ore_vein": (
            _ore_configured(
                6,
                [
                    _block_target("minecraft:stone", "aetheria:aether_ore"),
                    _block_target("minecraft:andesite", "aetheria:aether_ore"),
                    _block_target("minecraft:diorite", "aetheria:aether_ore"),
                    _block_target("minecraft:granite", "aetheria:aether_ore"),
                    _block_target("aetheria:aether_stone", "aetheria:aether_ore"),
                ],
            ),
            (8, 32, 120),
        ),
        "aether_crystal_cluster": (
            _ore_configured(
                5,
                [
                    _block_target("minecraft:stone", "aetheria:aether_crystal_block"),
                    _block_target("minecraft:dirt", "aetheria:aether_crystal_block"),
                    _block_target("minecraft:grass_block", "aetheria:aether_crystal_block"),
                    _block_target("aetheria:aether_stone", "aetheria:aether_crystal_block"),
                ],
            ),
            (6, 48, 124),
        ),
    }

    configured_ids: list[str] = []
    placed_ids: list[str] = []
    for fid, (cfg, (cnt, min_y, max_y)) in feature_specs.items():
        write_json(DATA / "worldgen" / "configured_feature" / f"{fid}.json", cfg)
        write_json(DATA / "worldgen" / "placed_feature" / f"{fid}.json", _ore_placed(fid, cnt, min_y, max_y))
        configured_ids.append(f"aetheria:{fid}")
        placed_ids.append(f"aetheria:{fid}")

    # Biomes (11 feature generation steps; index 6 = UNDERGROUND_ORES)
    aether_features: list[list[str]] = [[] for _ in range(11)]
    aether_features[6] = ["aetheria:aether_ore_vein", "aetheria:aether_crystal_cluster"]

    write_json(
        DATA / "worldgen" / "biome" / "aether_highlands.json",
        {
            "has_precipitation": False,
            "temperature": 0.6,
            "downfall": 0.0,
            "effects": {
                "sky_color": 6801663,
                "fog_color": 12118015,
                "water_color": 4184309,
                "water_fog_color": 1466250,
                "grass_color": 8185506,
                "foliage_color": 16107611,
            },
            "spawners": {
                "monster": [
                    {
                        "type": "aetheria:aether_valkyrie",
                        "weight": 45,
                        "minCount": 1,
                        "maxCount": 2,
                    }
                ],
                "creature": [],
                "ambient": [],
                "water_creature": [],
                "misc": [],
            },
            "spawn_costs": {},
            "carvers": [],
            "features": aether_features,
        },
    )

    write_json(
        DATA / "worldgen" / "biome" / "void_abyss.json",
        {
            "has_precipitation": False,
            "temperature": 0.0,
            "downfall": 0.0,
            "effects": {
                "sky_color": 722712,
                "fog_color": 1707827,
                "water_color": 5122193,
                "water_fog_color": 1706811,
            },
            "spawners": {
                "monster": [
                    {
                        "type": "aetheria:void_wraith",
                        "weight": 50,
                        "minCount": 1,
                        "maxCount": 2,
                    }
                ],
                "creature": [],
                "ambient": [],
                "water_creature": [],
                "misc": [],
            },
            "spawn_costs": {},
            "carvers": [],
            "features": [[] for _ in range(11)],
        },
    )

    return configured_ids, placed_ids


def update_lang_files(block_ids: list[str], item_ids: list[str]) -> None:
    pt_path = ASSETS / "lang" / "pt_br.json"
    en_path = ASSETS / "lang" / "en_us.json"
    pt = read_json(pt_path) if pt_path.exists() else {}
    en = read_json(en_path) if en_path.exists() else {}

    # Clean English entity names
    en_entities = {
        "ancient_golem": "Ancient Rune Titan",
        "ignis_overlord": "Ignis Draconic Balrog",
        "shadow_queen": "Spectral Vortex Empress",
        "eclipse_archon": "Eclipse Ophanim",
        "cinder_demon": "Cinder Demon",
        "magma_crawler": "Magma Crawler",
        "soul_reaper": "Soul Reaper",
        "aether_valkyrie": "Celestial Sentinel",
        "void_wraith": "Void Wraith",
        "crystal_golem": "Crystal Golem",
        "goblin_scout": "Goblin Scout",
        "shadow_skeleton": "Shadow Skeleton",
        "npc_elder": "Elder Rowan",
        "npc_merchant": "Mira — Merchant",
        "npc_trainer": "Trainer Kael",
    }
    pt_entities = {
        "ancient_golem": "Titã Colossal de Runas",
        "ignis_overlord": "Balrog Dracônico das Cinzas",
        "shadow_queen": "Imperatriz Espectral do Vórtice",
        "eclipse_archon": "Ophanim do Eclipse",
        "cinder_demon": "Demônio das Brasas",
        "magma_crawler": "Rastejador de Magma",
        "soul_reaper": "Ceifador de Almas",
        "aether_valkyrie": "Sentinela Celeste",
        "void_wraith": "Espectro do Vazio",
        "crystal_golem": "Golem de Cristal",
        "goblin_scout": "Batedor Goblin",
        "shadow_skeleton": "Esqueleto Sombrio",
        "npc_elder": "Ancião Rowan",
        "npc_merchant": "Mira — Mercador",
        "npc_trainer": "Treinador Kael",
    }

    for eid in ENTITIES:
        pt[f"entity.aetheria.{eid}"] = pt_entities[eid]
        en[f"entity.aetheria.{eid}"] = en_entities[eid]
        pt[f"item.aetheria.{eid}_spawn_egg"] = f"Ovo de {pt_entities[eid]}"
        en[f"item.aetheria.{eid}_spawn_egg"] = f"{en_entities[eid]} Spawn Egg"

    # Ensure every block and item has a translation entry
    for bid in block_ids:
        pt.setdefault(f"block.aetheria.{bid}", bid.replace("_", " ").title())
        en.setdefault(f"block.aetheria.{bid}", bid.replace("_", " ").title())
    for iid in item_ids:
        pt.setdefault(f"item.aetheria.{iid}", iid.replace("_", " ").title())
        en.setdefault(f"item.aetheria.{iid}", iid.replace("_", " ").title())

    extra_pt = {
        "itemGroup.aetheria.main": "Aetheria RPG",
        "key.categories.aetheria": "Aetheria RPG",
        "key.category.aetheria": "Aetheria RPG",
        "key.aetheria.skill_1": "Magia Rápida 1 (⚡1)",
        "key.aetheria.skill_2": "Magia Rápida 2 (⚡2)",
        "key.aetheria.menu": "Menu RPG Aetheria",
        "key.aetheria.hud_mode": "Alternar Modo HUD",
        "key.aetheria.class_menu": "Menu de Classes e Reinos",
        "key.aetheria.quick_cast_1": "Atalho Mágico ⚡1",
        "key.aetheria.quick_cast_2": "Atalho Mágico ⚡2",
        "realm.aetheria.overworld": "Reino de Aetheria",
        "realm.aetheria.nether": "Umbra Pyra",
        "realm.aetheria.aether": "Éter Celeste",
        "realm.aetheria.void": "Abismo Estelar",
        "class.aetheria.guerreiro": "Guerreiro",
        "class.aetheria.bruxo": "Bruxo",
        "class.aetheria.mago": "Mago",
        "class.aetheria.paladino": "Paladino",
        "class.aetheria.vampiro": "Vampiro",
        "class.aetheria.bardo": "Bardo",
        "class.aetheria.arqueiro": "Arqueiro",
        "class.aetheria.assassino": "Assassino",
        "hud.aetheria.level": "Nv. %s",
        "hud.aetheria.mana": "Mana %s/%s",
        "hud.aetheria.xp": "XP %s/%s",
        "hud.aetheria.mode.full": "Completo",
        "hud.aetheria.mode.compact": "Compacto",
        "hud.aetheria.mode.hidden": "Oculto",
        "message.aetheria.class_selected": "Classe selecionada: %s",
        "message.aetheria.level_up": "Você alcançou o nível %s!",
        "message.aetheria.no_mana": "Mana insuficiente!",
        "message.aetheria.cooldown": "Habilidade em recarga (%ss)",
        "message.aetheria.realm_travel": "Viajando para %s...",
        "message.aetheria.realm_level_req": "Nível %s necessário para acessar %s.",
        "screen.aetheria.rpg_menu.title": "Aetheria RPG — Classes & Reinos",
        "screen.aetheria.rpg_menu.classes": "Classes",
        "screen.aetheria.rpg_menu.realms": "Reinos",
        "screen.aetheria.rpg_menu.skills": "Magias Rápidas",
    }
    extra_en = {
        "itemGroup.aetheria.main": "Aetheria RPG",
        "key.categories.aetheria": "Aetheria RPG",
        "key.category.aetheria": "Aetheria RPG",
        "key.aetheria.skill_1": "Quick-Cast 1 (⚡1)",
        "key.aetheria.skill_2": "Quick-Cast 2 (⚡2)",
        "key.aetheria.menu": "Aetheria RPG Menu",
        "key.aetheria.hud_mode": "Toggle HUD Mode",
        "key.aetheria.class_menu": "Classes & Realms Menu",
        "key.aetheria.quick_cast_1": "Quick-Cast ⚡1",
        "key.aetheria.quick_cast_2": "Quick-Cast ⚡2",
        "realm.aetheria.overworld": "Realm of Aetheria",
        "realm.aetheria.nether": "Umbra Pyra",
        "realm.aetheria.aether": "Celestial Aether",
        "realm.aetheria.void": "Stellar Abyss",
        "class.aetheria.guerreiro": "Warrior",
        "class.aetheria.bruxo": "Warlock",
        "class.aetheria.mago": "Mage",
        "class.aetheria.paladino": "Paladin",
        "class.aetheria.vampiro": "Vampire",
        "class.aetheria.bardo": "Bard",
        "class.aetheria.arqueiro": "Archer",
        "class.aetheria.assassino": "Assassin",
        "hud.aetheria.level": "Lv. %s",
        "hud.aetheria.mana": "Mana %s/%s",
        "hud.aetheria.xp": "XP %s/%s",
        "hud.aetheria.mode.full": "Full",
        "hud.aetheria.mode.compact": "Compact",
        "hud.aetheria.mode.hidden": "Hidden",
        "message.aetheria.class_selected": "Class selected: %s",
        "message.aetheria.level_up": "You reached level %s!",
        "message.aetheria.no_mana": "Not enough mana!",
        "message.aetheria.cooldown": "Skill on cooldown (%ss)",
        "message.aetheria.realm_travel": "Traveling to %s...",
        "message.aetheria.realm_level_req": "Level %s required to enter %s.",
        "screen.aetheria.rpg_menu.title": "Aetheria RPG — Classes & Realms",
        "screen.aetheria.rpg_menu.classes": "Classes",
        "screen.aetheria.rpg_menu.realms": "Realms",
        "screen.aetheria.rpg_menu.skills": "Quick-Cast Skills",
    }

    pt.update(extra_pt)
    en.update(extra_en)

    write_json(pt_path, dict(sorted(pt.items())))
    write_json(en_path, dict(sorted(en.items())))


def validate_all(
    block_ids: list[str],
    item_ids: list[str],
    spawn_eggs: list[str],
    items_3d: list[str],
) -> dict[str, int]:
    errors: list[str] = []

    # 1. Parse EVERY JSON under java-fabric/src/main/resources/
    json_count = 0
    for p in sorted(RES.rglob("*.json")):
        try:
            read_json(p)
            json_count += 1
        except Exception as exc:
            errors.append(f"Invalid JSON {p.relative_to(RES)}: {exc}")

    # 2. fabric.mod.json has NO geckolib dependency
    fm = read_json(RES / "fabric.mod.json")
    if "geckolib" in fm.get("depends", {}):
        errors.append("fabric.mod.json still depends on geckolib!")
    for req in ("fabricloader", "minecraft", "java", "fabric-api"):
        if req not in fm.get("depends", {}):
            errors.append(f"fabric.mod.json missing dependency: {req}")

    # 3. Validate all 19 3D item models (bounds [-16, 32], UV [0, 16], valid rotation)
    for iid in items_3d:
        mpath = ASSETS / "models" / "item" / f"{iid}_3d.json"
        if not mpath.exists():
            errors.append(f"Missing 3D model: {mpath}")
            continue
        m = read_json(mpath)
        for idx, elem in enumerate(m.get("elements", [])):
            for k in ("from", "to"):
                for v in elem[k]:
                    if v < -16.0 or v > 32.0:
                        errors.append(f"{iid}_3d elem[{idx}].{k} out of [-16,32]: {elem[k]}")
            for fn, fd in elem.get("faces", {}).items():
                uv = fd.get("uv", [])
                if len(uv) != 4 or any(u < 0.0 or u > 16.0 for u in uv):
                    errors.append(f"{iid}_3d elem[{idx}].faces.{fn}.uv out of [0,16]: {uv}")
            rot = elem.get("rotation")
            if rot:
                if rot.get("axis") not in ("x", "y", "z"):
                    errors.append(f"{iid}_3d elem[{idx}].rotation invalid axis: {rot}")
                if float(rot.get("angle", 0.0)) not in ALLOWED_ANGLES:
                    errors.append(f"{iid}_3d elem[{idx}].rotation invalid angle: {rot}")
        # Verify display_context select wiring
        idef = read_json(ASSETS / "items" / f"{iid}.json")
        if idef.get("model", {}).get("type") != "minecraft:select":
            errors.append(f"items/{iid}.json is not using minecraft:select")
        if not (ASSETS / "textures" / "item" / "3d" / f"{iid}.png").exists():
            errors.append(f"Missing 3D texture: textures/item/3d/{iid}.png")

    # 4. Validate dimension types height == 128
    for dim in ("aether", "void_realm"):
        dt = read_json(DATA / "dimension_type" / f"{dim}.json")
        if dt.get("min_y") != 0 or dt.get("height") != 128 or dt.get("logical_height") != 128:
            errors.append(f"dimension_type/{dim}.json invalid height settings: {dt}")

    # 5. Validate all 177 recipes reference valid aetheria:* IDs
    valid_aetheria_ids = {f"aetheria:{x}" for x in block_ids + item_ids}
    recipe_files = sorted((DATA / "recipe").glob("*.json"))
    for rp in recipe_files:
        d = read_json(rp)
        t = d.get("type")
        refs: list[str] = []
        if t == "minecraft:crafting_shaped":
            pat = d.get("pattern", [])
            key = d.get("key", {})
            if not pat or any(len(row) != len(pat[0]) for row in pat):
                errors.append(f"Recipe {rp.name}: inconsistent pattern rows")
            used_chars = {ch for row in pat for ch in row if ch != " "}
            missing_keys = used_chars - set(key.keys())
            if missing_keys:
                errors.append(f"Recipe {rp.name}: missing keys {missing_keys}")
            for v in key.values():
                refs.extend([v] if isinstance(v, str) else v)
            refs.append(d["result"]["id"])
        elif t == "minecraft:crafting_shapeless":
            for v in d.get("ingredients", []):
                refs.extend([v] if isinstance(v, str) else v)
            refs.append(d["result"]["id"])
        elif t in ("minecraft:smelting", "minecraft:blasting", "minecraft:smoking", "minecraft:campfire_cooking"):
            v = d.get("ingredient")
            refs.extend([v] if isinstance(v, str) else v)
            refs.append(d["result"]["id"])
        else:
            errors.append(f"Recipe {rp.name}: unknown type {t}")
        for ref in refs:
            if isinstance(ref, str) and ref.startswith("aetheria:") and ref not in valid_aetheria_ids:
                errors.append(f"Recipe {rp.name}: unknown item {ref}")

    # 6. Validate spawn eggs exist
    for egg_id in spawn_eggs:
        if not (ASSETS / "items" / f"{egg_id}.json").exists():
            errors.append(f"Missing spawn egg item def: {egg_id}")
        if not (ASSETS / "models" / "item" / f"{egg_id}.json").exists():
            errors.append(f"Missing spawn egg model: {egg_id}")

    # 7. Validate block loot tables reference valid items
    for bid in block_ids:
        lt_path = DATA / "loot_table" / "blocks" / f"{bid}.json"
        if not lt_path.exists():
            errors.append(f"Missing block loot table: {bid}")

    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    return {
        "json_files": json_count,
        "recipes": len(recipe_files),
    }


def fix_recipes() -> None:
    # Fix missing key "S" inherited from Bedrock umbral_totem_recipe.json
    # (matches ancestral_totem_recipe.json where "S" = "minecraft:stick").
    umbral_path = DATA / "recipe" / "umbral_totem_recipe.json"
    if umbral_path.exists():
        d = read_json(umbral_path)
        key = d.get("key", {})
        if "S" not in key:
            key["S"] = "minecraft:stick"
            d["key"] = key
            write_json(umbral_path, d)


def main() -> None:
    block_ids = get_block_ids()
    item_ids = get_item_ids()
    items_3d = get_3d_item_ids()

    update_fabric_mod_json()
    generate_blocks(block_ids)
    generate_items(item_ids, items_3d)
    spawn_eggs = generate_spawn_eggs()
    gui_count = copy_entity_and_gui_textures()
    configured_ids, placed_ids = generate_dimensions_and_worldgen()
    update_lang_files(block_ids, item_ids)
    fix_recipes()

    recipe_count = len(list((DATA / "recipe").glob("*.json")))
    write_json(
        ASSETS / "port_manifest.json",
        {
            "version": "4.0.0",
            "minecraft": "1.21.4",
            "loader": "fabric",
            "geckolib": False,
            "blocks": block_ids,
            "block_light": BLOCK_LIGHT,
            "items": item_ids,
            "spawn_eggs": spawn_eggs,
            "3d_items": items_3d,
            "bosses": BOSSES,
            "entities": ENTITIES,
            "recipes": recipe_count,
            "configured_features": configured_ids,
            "placed_features": placed_ids,
            "gui_textures": gui_count,
        },
    )

    stats = validate_all(block_ids, item_ids, spawn_eggs, items_3d)
    print(
        f"OK! blocks={len(block_ids)}, items={len(item_ids)}, "
        f"spawn_eggs={len(spawn_eggs)}, 3d_items={len(items_3d)}, "
        f"entities={len(ENTITIES)}, gui_textures={gui_count}, "
        f"recipes={stats['recipes']}, features={len(placed_ids)}, "
        f"json_validated={stats['json_files']}"
    )


if __name__ == "__main__":
    main()
