#!/usr/bin/env python3
"""Gerador de Bosses 3D Monumentais (Não-Humanoides), Texturas 256x256, Animações e Poderes.

Compatível com Minecraft Bedrock 1.21.90+ e @minecraft/server 2.0.0 (zero Beta APIs, zero runCommandAsync).

Exporta:
  - gerar_bosses_3d(BP, RP, ROOT)
  - BOSS_POWERS_JS
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw


# --------------------------------------------------------------------------- helpers
def _h(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def _sh(c: tuple[int, int, int], f: float) -> tuple[int, int, int]:
    return tuple(max(0, min(255, int(v * f + (8 if f > 1.0 else 0)))) for v in c)


def _blend(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(max(0, min(255, int(a[i] * (1.0 - t) + b[i] * t))) for i in range(3))


def _wjson(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _cube(
    origin: list[float],
    size: list[float],
    col: str,
    style: str = "stone",
    accent: str | None = None,
    glow: bool = False,
) -> dict:
    return {
        "o": [round(float(v), 2) for v in origin],
        "s": [round(float(v), 2) for v in size],
        "col": _h(col),
        "style": style,
        "accent": _h(accent) if accent else None,
        "glow": glow,
    }


def _bone(
    name: str,
    parent: str | None,
    pivot: list[float],
    cubes: list[dict] | None = None,
    rotation: list[float] | None = None,
) -> dict:
    b: dict = {
        "name": name,
        "parent": parent,
        "pivot": [round(float(v), 2) for v in pivot],
        "cubes": cubes or [],
    }
    if rotation is not None:
        b["rotation"] = [round(float(v), 2) for v in rotation]
    return b


# --------------------------------------------------------------------------- 4 boss definitions
def _spec_ancient_golem() -> dict:
    """Titã Colossal de Runas — 35 cubes, hollow chest + floating core + siege hammer + 4-obelisk ring."""
    stone = "65707a"
    stone_dk = "464f57"
    stone_lt = "84909c"
    moss = "4b7338"
    gold = "f4b932"
    amber = "ffae19"
    cyan = "4ef2ff"

    bones = [
        _bone("root", None, [0, 0, 0]),
        _bone(
            "body",
            "root",
            [0, 14, 0],
            [
                # Pelvis & lower torso base
                _cube([-9, 13, -5], [18, 5, 10], stone_dk, "rune_stone", amber),
                # Hollow chest framing: left & right monolithic ribs/pillars
                _cube([5, 18, -6], [7, 13, 12], stone, "rune_stone", amber),
                _cube([-12, 18, -6], [7, 13, 12], stone, "rune_stone", amber),
                # Upper chest collarbone arch
                _cube([-12, 31, -6], [24, 5, 12], stone_lt, "rune_stone", gold),
                # Back monolith spine wall (leaves front chest deeply hollow!)
                _cube([-6, 18, 3], [12, 13, 5], stone_dk, "stone", moss),
                # Hunched upper dorsal ridge
                _cube([-8, 33, 3], [16, 6, 6], stone, "moss_stone", moss),
                # Jagged left stone pauldron + crystal/stone spike
                _cube([11, 29, -7], [9, 8, 14], stone_lt, "moss_stone", gold),
                _cube([14, 37, -3], [4, 7, 6], stone_dk, "rune_stone", amber),
                # Jagged right stone pauldron + heavier spike
                _cube([-20, 29, -7], [9, 9, 14], stone_lt, "moss_stone", gold),
                _cube([-19, 38, -3], [5, 8, 6], stone_dk, "rune_stone", amber),
                # Lower chest rune collar
                _cube([-5, 17, -7], [10, 3, 2], gold, "gold", amber),
            ],
        ),
        _bone(
            "core",
            "body",
            [0, 24, -1],
            [
                # Floating glowing amber crystal core inside hollow chest
                _cube([-3.5, 21, -4.5], [7, 7, 7], amber, "crystal", "fff4b8", glow=True),
                _cube([-2, 28, -3], [4, 2.5, 4], cyan, "crystal", "ffffff", glow=True),
                _cube([-2, 18.5, -3], [4, 2.5, 4], cyan, "crystal", "ffffff", glow=True),
            ],
        ),
        _bone(
            "head",
            "body",
            [0, 35, -3],
            [
                _cube([-5, 35, -8], [10, 9, 10], stone, "golem_face", amber),
                _cube([-6, 42, -9], [12, 3, 11], stone_dk, "moss_stone", gold),
                _cube([4, 44, -5], [3, 5, 4], stone_lt, "rune_stone", amber),
                _cube([-7, 44, -5], [3, 5, 4], stone_lt, "rune_stone", amber),
            ],
        ),
        _bone(
            "leftArm",
            "body",
            [15, 30, 0],
            [
                # Heavy gorilla-like stone arm
                _cube([13, 17, -4], [7, 13, 8], stone, "rune_stone", moss),
                _cube([12.5, 5, -5.5], [8, 12, 10], stone_dk, "rune_stone", amber),
                _cube([12, 13, -6], [9, 3, 11], gold, "gold", amber),
            ],
        ),
        _bone(
            "rightArm",
            "body",
            [-15, 30, 0],
            [
                # Asymmetric massive siege arm
                _cube([-21, 18, -4.5], [8, 12, 9], stone, "rune_stone", amber),
                _cube([-22, 7, -5], [9, 11, 10], stone_dk, "rune_stone", gold),
            ],
        ),
        _bone(
            "hammer",
            "rightArm",
            [-18, 10, -2],
            [
                # Colossal siege hammer haft
                _cube([-19.5, 8, -22], [3, 3, 28], "4d3420", "metal", gold),
                # Main monolithic hammerhead
                _cube([-25, 3, -29], [14, 13, 11], stone_dk, "rune_stone", amber),
                # Gilded strike faces
                _cube([-26, 4, -28], [2, 11, 9], gold, "gold", amber),
                _cube([-12, 4, -28], [2, 11, 9], gold, "gold", amber),
                # Dorsal glowing rune spike on hammer
                _cube([-20, 16, -26], [4, 5, 5], amber, "crystal", "fff4b8", glow=True),
            ],
        ),
        _bone(
            "leftLeg",
            "root",
            [7, 14, 1],
            [
                _cube([3, 6, -4], [8, 8, 9], stone, "moss_stone", moss),
                _cube([2.5, 0, -6], [9, 6, 12], stone_dk, "rune_stone", amber),
            ],
        ),
        _bone(
            "rightLeg",
            "root",
            [-7, 14, 1],
            [
                _cube([-11, 6, -4], [8, 8, 9], stone, "moss_stone", moss),
                _cube([-11.5, 0, -6], [9, 6, 12], stone_dk, "rune_stone", amber),
            ],
        ),
        _bone(
            "orbitRing",
            "body",
            [0, 24, 0],
            [
                # 4 floating stone-rune obelisks orbiting at 360°
                _cube([-2, 20, -24], [4, 11, 4], stone_dk, "obelisk", amber),
                _cube([-2, 20, 20], [4, 11, 4], stone_dk, "obelisk", amber),
                _cube([20, 20, -2], [4, 11, 4], stone_dk, "obelisk", cyan),
                _cube([-24, 20, -2], [4, 11, 4], stone_dk, "obelisk", cyan),
            ],
        ),
    ]
    return {
        "short": "ancient_golem",
        "title": "Titã Colossal de Runas",
        "egg": ("#6b7a86", "#ffc107"),
        "bounds": (9, 8, [0, 3.0, 0]),
        "bones": bones,
    }


def _spec_ignis_overlord() -> dict:
    """Balrog Dracônico das Cinzas — 37 cubes, horned draconic skull + jaw + molten ribcage + wings + magma-blade + tail."""
    obs = "261314"
    char = "3c1b18"
    ash = "542a22"
    magma = "ff5a14"
    ember = "ffb82e"
    horn = "4a2018"

    bones = [
        _bone("root", None, [0, 0, 0]),
        _bone(
            "body",
            "root",
            [0, 15, 0],
            [
                # Obsidian demon pelvis
                _cube([-7, 14, -4.5], [14, 5, 9], obs, "obsidian", magma),
                # Glowing molten core inside ribcage
                _cube([-4.5, 19, -3.5], [9, 13, 7], magma, "magma", ember, glow=True),
                # Obsidian spine column
                _cube([-3, 19, 3], [6, 14, 4], obs, "obsidian", magma),
                # Molten ribcage bars (left & right lower + upper)
                _cube([4, 20, -5.5], [4, 3, 10], char, "obsidian", ember),
                _cube([-8, 20, -5.5], [4, 3, 10], char, "obsidian", ember),
                _cube([4.5, 25, -6], [4.5, 3.5, 11], char, "obsidian", ember),
                _cube([-9, 25, -6], [4.5, 3.5, 11], char, "obsidian", ember),
                # Broad volcanic shoulder yoke
                _cube([-11, 29, -5.5], [22, 5, 11], obs, "obsidian", magma),
            ],
        ),
        _bone(
            "head",
            "body",
            [0, 34, -3],
            [
                # Draconic skull cranium
                _cube([-5, 34, -9], [10, 7, 10], char, "dragon_face", ember),
                # Elongated draconic snout
                _cube([-3.5, 35, -14], [7, 4.5, 6], obs, "obsidian", magma),
            ],
        ),
        _bone(
            "jaw",
            "head",
            [0, 35, -6],
            [
                # Articulated fiery lower jaw
                _cube([-3.5, 32, -13.5], [7, 3, 8], magma, "magma", ember, glow=True),
            ],
        ),
        # 4 curved draconic horns
        _bone(
            "hornL1",
            "head",
            [4.5, 40, -5],
            [_cube([3.5, 40, -6.5], [3, 10, 3], horn, "horn", ember)],
            rotation=[-22, 0, 32],
        ),
        _bone(
            "hornR1",
            "head",
            [-4.5, 40, -5],
            [_cube([-6.5, 40, -6.5], [3, 10, 3], horn, "horn", ember)],
            rotation=[-22, 0, -32],
        ),
        _bone(
            "hornL2",
            "head",
            [3, 40, -1],
            [_cube([2, 40, -2], [2.5, 8, 2.5], obs, "horn", magma)],
            rotation=[-45, 0, 14],
        ),
        _bone(
            "hornR2",
            "head",
            [-3, 40, -1],
            [_cube([-4.5, 40, -2], [2.5, 8, 2.5], obs, "horn", magma)],
            rotation=[-45, 0, -14],
        ),
        # Massive articulated bat/dragon wings
        _bone(
            "leftWing",
            "body",
            [5, 31, 5],
            [
                _cube([5, 31, 4.5], [16, 3, 3], obs, "obsidian", magma),
                _cube([6, 17, 5.5], [14, 15, 1.5], char, "wing_fire", magma),
                _cube([19, 13, 5.5], [12, 19, 1.5], ash, "wing_fire", ember),
                _cube([20, 32, 4.5], [3, 6, 3], ember, "horn", "fff2a6", glow=True),
            ],
            rotation=[0, -16, -8],
        ),
        _bone(
            "rightWing",
            "body",
            [-5, 31, 5],
            [
                _cube([-21, 31, 4.5], [16, 3, 3], obs, "obsidian", magma),
                _cube([-20, 17, 5.5], [14, 15, 1.5], char, "wing_fire", magma),
                _cube([-31, 13, 5.5], [12, 19, 1.5], ash, "wing_fire", ember),
                _cube([-23, 32, 4.5], [3, 6, 3], ember, "horn", "fff2a6", glow=True),
            ],
            rotation=[0, 16, 8],
        ),
        _bone(
            "leftArm",
            "body",
            [11, 31, 0],
            [
                _cube([10, 20, -3.5], [6, 12, 7], char, "obsidian", magma),
                _cube([10.5, 10, -4.5], [5.5, 11, 7], obs, "obsidian", ember),
            ],
        ),
        _bone(
            "rightArm",
            "body",
            [-11, 31, 0],
            [
                _cube([-16, 20, -3.5], [6, 12, 7], char, "obsidian", magma),
                _cube([-16, 10, -4], [5.5, 11, 7], obs, "obsidian", ember),
            ],
        ),
        _bone(
            "magmaBlade",
            "rightArm",
            [-13.5, 12, -3],
            [
                # Flaming magma greatsword crossguard + molten blade
                _cube([-17.5, 10.5, -8], [8, 3, 3], obs, "gold", ember),
                _cube([-15.5, 10, -30], [4, 4, 23], magma, "magma", ember, glow=True),
            ],
        ),
        _bone(
            "leftLeg",
            "root",
            [5, 15, 0],
            [
                _cube([2, 7, -3.5], [6, 8, 7], char, "obsidian", magma),
                _cube([2.5, 0, -4.5], [5.5, 7, 8], obs, "obsidian", ember),
            ],
        ),
        _bone(
            "rightLeg",
            "root",
            [-5, 15, 0],
            [
                _cube([-8, 7, -3.5], [6, 8, 7], char, "obsidian", magma),
                _cube([-8, 0, -4.5], [5.5, 7, 8], obs, "obsidian", ember),
            ],
        ),
        # Articulated spiked draconic tail
        _bone(
            "tail1",
            "body",
            [0, 16, 4.5],
            [
                _cube([-3, 12, 4.5], [6, 5, 11], obs, "obsidian", magma),
                _cube([-1, 17, 7], [2, 4, 5], magma, "magma", ember, glow=True),
            ],
            rotation=[-18, 0, 0],
        ),
        _bone(
            "tail2",
            "tail1",
            [0, 11, 15],
            [
                _cube([-2, 9, 15], [4, 4, 11], char, "obsidian", magma),
                _cube([-3.5, 8.5, 25], [7, 5, 5], ember, "magma", "fff2a6", glow=True),
            ],
            rotation=[10, 0, 0],
        ),
    ]
    return {
        "short": "ignis_overlord",
        "title": "Balrog Dracônico das Cinzas",
        "egg": ("#240908", "#ffae19"),
        "bounds": (10, 9, [0, 3.2, 0]),
        "bones": bones,
    }


def _spec_shadow_queen() -> dict:
    """Imperatriz Espectral do Vórtice — 34 cubes, legless vortex skirt + 4 spectral arms + horned crown + 6 blade fan."""
    void = "1b0d30"
    royal = "3b1969"
    violet = "7b2fe0"
    magenta = "ff2e88"
    pale = "dfd0f5"
    gold = "f0be3c"

    bones = [
        _bone("root", None, [0, 0, 0]),
        # Legless floating abyssal vortex skirt
        _bone(
            "vortex1",
            "root",
            [0, 14, 0],
            [
                _cube([-6.5, 10, -6.5], [13, 8, 13], void, "vortex", violet),
                _cube([-9, 11, -3], [3, 6, 6], royal, "vortex", magenta),
                _cube([6, 11, -3], [3, 6, 6], royal, "vortex", magenta),
                _cube([-3, 11, -9], [6, 6, 3], royal, "vortex", violet),
                _cube([-3, 11, 6], [6, 6, 3], royal, "vortex", violet),
            ],
        ),
        _bone(
            "vortex2",
            "vortex1",
            [0, 7, 0],
            [
                _cube([-4.5, 4, -4.5], [9, 6, 9], void, "vortex", magenta),
                _cube([-2.5, 0.5, -2.5], [5, 4, 5], violet, "crystal", magenta, glow=True),
                _cube([4, 5, -2], [2.5, 4, 4], royal, "vortex", magenta),
                _cube([-6.5, 5, -2], [2.5, 4, 4], royal, "vortex", magenta),
            ],
        ),
        _bone(
            "body",
            "root",
            [0, 18, 0],
            [
                # Slender royal waist & armored corset
                _cube([-4, 18, -3], [8, 5, 6], void, "royal_armor", gold),
                _cube([-5, 23, -3.5], [10, 8, 7], royal, "royal_armor", magenta),
                # High gothic imperial collar behind neck
                _cube([-6, 30, 1.5], [12, 7, 2.5], void, "royal_armor", gold),
                # Flared royal pauldrons
                _cube([5, 29, -3.5], [5, 4, 7], royal, "royal_armor", gold),
                _cube([-10, 29, -3.5], [5, 4, 7], royal, "royal_armor", gold),
            ],
        ),
        _bone(
            "head",
            "body",
            [0, 31, 0],
            [
                _cube([-4, 31, -4], [8, 8, 8], pale, "queen_face", magenta),
                _cube([-4.5, 27, 2.5], [9, 12, 3], void, "vortex", violet),
                _cube([-4.5, 38, -4.5], [9, 2.5, 9], gold, "gold", magenta),
                _cube([-1, 40.5, -4.5], [2, 5, 2], magenta, "crystal", "ffb3d9", glow=True),
            ],
        ),
        _bone(
            "crownHornL",
            "head",
            [4, 39, -1],
            [_cube([3.5, 39, -2], [2, 8, 2], gold, "gold", magenta)],
            rotation=[-10, 0, 26],
        ),
        _bone(
            "crownHornR",
            "head",
            [-4, 39, -1],
            [_cube([-5.5, 39, -2], [2, 8, 2], gold, "gold", magenta)],
            rotation=[-10, 0, -26],
        ),
        # 4 articulated spectral arms
        _bone(
            "armL1",
            "body",
            [6.5, 29, 0],
            [
                _cube([6, 22, -2], [3, 8, 4], royal, "royal_armor", gold),
                _cube([6.5, 15, -2.5], [2.5, 7, 3.5], pale, "crystal", magenta),
            ],
            rotation=[0, 0, -16],
        ),
        _bone(
            "armL2",
            "body",
            [6, 24, 1],
            [
                _cube([6, 18, -0.5], [2.5, 7, 3], void, "vortex", violet),
                _cube([6.5, 12, -1], [2, 6, 2.5], magenta, "crystal", "ffb3d9", glow=True),
            ],
            rotation=[0, 0, -42],
        ),
        _bone(
            "armR1",
            "body",
            [-6.5, 29, 0],
            [
                _cube([-9, 22, -2], [3, 8, 4], royal, "royal_armor", gold),
                _cube([-9, 15, -2.5], [2.5, 7, 3.5], pale, "crystal", magenta),
            ],
            rotation=[0, 0, 16],
        ),
        _bone(
            "armR2",
            "body",
            [-6, 24, 1],
            [
                _cube([-8.5, 18, -0.5], [2.5, 7, 3], void, "vortex", violet),
                _cube([-8.5, 12, -1], [2, 6, 2.5], magenta, "crystal", "ffb3d9", glow=True),
            ],
            rotation=[0, 0, 42],
        ),
        # Fan of 6 floating pulsing shadow blades (3 left, 3 right)
        _bone("bladeFanL", "body", [10, 26, 5]),
        _bone(
            "bladeL1",
            "bladeFanL",
            [11, 31, 5],
            [_cube([11, 29, 4], [2.5, 13, 2], magenta, "blade", "ffffff", glow=True)],
            rotation=[0, 0, -28],
        ),
        _bone(
            "bladeL2",
            "bladeFanL",
            [12, 26, 5],
            [_cube([12, 24, 4], [2.5, 14, 2], violet, "blade", magenta, glow=True)],
            rotation=[0, 0, -58],
        ),
        _bone(
            "bladeL3",
            "bladeFanL",
            [11, 21, 5],
            [_cube([11, 19, 4], [2.5, 12, 2], magenta, "blade", "ffffff", glow=True)],
            rotation=[0, 0, -88],
        ),
        _bone("bladeFanR", "body", [-10, 26, 5]),
        _bone(
            "bladeR1",
            "bladeFanR",
            [-11, 31, 5],
            [_cube([-13.5, 29, 4], [2.5, 13, 2], magenta, "blade", "ffffff", glow=True)],
            rotation=[0, 0, 28],
        ),
        _bone(
            "bladeR2",
            "bladeFanR",
            [-12, 26, 5],
            [_cube([-14.5, 24, 4], [2.5, 14, 2], violet, "blade", magenta, glow=True)],
            rotation=[0, 0, 58],
        ),
        _bone(
            "bladeR3",
            "bladeFanR",
            [-11, 21, 5],
            [_cube([-13.5, 19, 4], [2.5, 12, 2], magenta, "blade", "ffffff", glow=True)],
            rotation=[0, 0, 88],
        ),
    ]
    return {
        "short": "shadow_queen",
        "title": "Imperatriz Espectral do Vórtice",
        "egg": ("#2a1245", "#9b3df0"),
        "bounds": (9, 8, [0, 2.8, 0]),
        "bones": bones,
    }


def _spec_eclipse_archon() -> dict:
    """Ophanim do Eclipse — 36 cubes, black-hole core + 4 X-seraphim wings + 2 eye-studded halos + crescent crown."""
    sing = "090514"
    void = "1c1038"
    gold = "f4bf32"
    cyan = "00f0ff"
    ivory = "f2ecff"
    violet = "8a38f5"

    bones = [
        _bone("root", None, [0, 0, 0]),
        _bone(
            "core",
            "root",
            [0, 26, 0],
            [
                # Floating black-hole singularity core
                _cube([-5, 21, -5], [10, 10, 10], sing, "singularity", cyan),
                # Horizontal glowing accretion disk
                _cube([-9, 25, -9], [18, 2, 18], violet, "crystal", cyan, glow=True),
                # Vertical eclipse corona ring
                _cube([-7, 19, -1], [14, 14, 2], gold, "gold", "fff6c4", glow=True),
                # Central all-seeing celestial eyes (front & back)
                _cube([-3, 23, -6], [6, 6, 1.5], cyan, "ophanim_eye", gold, glow=True),
                _cube([-3, 23, 4.5], [6, 6, 1.5], cyan, "ophanim_eye", gold, glow=True),
                # Lower floating gravitational anchor prism
                _cube([-2.5, 11, -2.5], [5, 7, 5], void, "gold", cyan),
            ],
        ),
        _bone(
            "crown",
            "core",
            [0, 39, 0],
            [
                # Floating crescent eclipse crown
                _cube([-6, 38, -2], [12, 3, 4], gold, "gold", cyan),
                _cube([5, 40, -1.5], [3, 6, 3], gold, "gold", "fff6c4"),
                _cube([-8, 40, -1.5], [3, 6, 3], gold, "gold", "fff6c4"),
                _cube([-2, 43, -2], [4, 5, 4], cyan, "crystal", "ffffff", glow=True),
            ],
        ),
        # 4 giant X-shaped seraphim wings (3 feather tiers each = 12 cubes)
        _bone(
            "wingTL",
            "core",
            [6, 30, 3],
            [
                _cube([6, 28, 2], [15, 5, 2], ivory, "seraph_wing", gold),
                _cube([12, 33, 2.5], [17, 4.5, 1.5], cyan, "seraph_wing", "ffffff", glow=True),
                _cube([8, 24, 2.5], [13, 4, 1.5], gold, "seraph_wing", ivory),
            ],
            rotation=[0, -10, -34],
        ),
        _bone(
            "wingTR",
            "core",
            [-6, 30, 3],
            [
                _cube([-21, 28, 2], [15, 5, 2], ivory, "seraph_wing", gold),
                _cube([-29, 33, 2.5], [17, 4.5, 1.5], cyan, "seraph_wing", "ffffff", glow=True),
                _cube([-21, 24, 2.5], [13, 4, 1.5], gold, "seraph_wing", ivory),
            ],
            rotation=[0, 10, 34],
        ),
        _bone(
            "wingBL",
            "core",
            [6, 22, 3],
            [
                _cube([6, 20, 2], [14, 4.5, 2], ivory, "seraph_wing", gold),
                _cube([11, 15.5, 2.5], [16, 4.5, 1.5], violet, "seraph_wing", cyan, glow=True),
                _cube([8, 24, 2.5], [11, 3.5, 1.5], gold, "seraph_wing", ivory),
            ],
            rotation=[0, -10, 34],
        ),
        _bone(
            "wingBR",
            "core",
            [-6, 22, 3],
            [
                _cube([-20, 20, 2], [14, 4.5, 2], ivory, "seraph_wing", gold),
                _cube([-27, 15.5, 2.5], [16, 4.5, 1.5], violet, "seraph_wing", cyan, glow=True),
                _cube([-19, 24, 2.5], [11, 3.5, 1.5], gold, "seraph_wing", ivory),
            ],
            rotation=[0, 10, -34],
        ),
        # Giant outer golden/void eye-studded halo (8 octagonal segments)
        _bone("haloOuter", "core", [0, 26, 0]),
    ]

    for i in range(8):
        ang = i * 45.0
        rad = math.radians(ang)
        r = 19.0
        cx = math.cos(rad) * r
        cy = 26.0 + math.sin(rad) * r
        bones.append(
            _bone(
                f"hOut{i}",
                "haloOuter",
                [cx, cy, 0],
                [_cube([cx - 2.0, cy - 5.5, -2.0], [4, 11, 4], gold if i % 2 == 0 else void, "ophanim_ring", cyan)],
                rotation=[0, 0, ang],
            )
        )

    # Counter-rotating inner eye-studded halo (6 hexagonal segments, tilted)
    bones.append(_bone("haloInner", "core", [0, 26, 0], rotation=[25, 0, 18]))
    for i in range(6):
        ang = i * 60.0
        rad = math.radians(ang)
        r = 12.5
        cx = math.cos(rad) * r
        cz = math.sin(rad) * r
        bones.append(
            _bone(
                f"hIn{i}",
                "haloInner",
                [cx, 26, cz],
                [_cube([cx - 2.0, 24.0, cz - 4.5], [4, 4, 9], void if i % 2 == 0 else gold, "ophanim_ring", cyan)],
                rotation=[0, -ang, 0],
            )
        )

    return {
        "short": "eclipse_archon",
        "title": "Ophanim do Eclipse",
        "egg": ("#1c1038", "#00f0ff"),
        "bounds": (10, 10, [0, 3.2, 0]),
        "bones": bones,
    }


BOSS_SPECS = [
    _spec_ancient_golem,
    _spec_ignis_overlord,
    _spec_shadow_queen,
    _spec_eclipse_archon,
]


# --------------------------------------------------------------------------- 256x256 HD UV packing & painting
def _pack_uvs_256(bones: list[dict]) -> tuple[list[tuple[int, int, dict, str]], float]:
    """Packs all 6 faces of all cubes into a 256x256 atlas with crisp pixel scaling."""
    cubes = [c for b in bones for c in b["cubes"]]
    for scale in (2.0, 1.5, 1.25, 1.0, 0.75):
        rects = []
        for c in cubes:
            W = max(2, int(round(c["s"][0] * scale)))
            H = max(2, int(round(c["s"][1] * scale)))
            D = max(2, int(round(c["s"][2] * scale)))
            for f, (u, v) in (
                ("north", (W, H)),
                ("south", (W, H)),
                ("east", (D, H)),
                ("west", (D, H)),
                ("up", (W, D)),
                ("down", (W, D)),
            ):
                rects.append((v, u, c, f))
        x = y = rowh = 0
        ok = True
        placements = {}
        for v, u, c, f in sorted(rects, key=lambda r: (-r[0], -r[1])):
            if x + u > 256:
                x = 0
                y += rowh
                rowh = 0
            if y + v > 256:
                ok = False
                break
            placements[(id(c), f)] = (x, y, u, v)
            x += u
            rowh = max(rowh, v)
        if ok:
            for c in cubes:
                c["uv"] = {}
                for f in ("north", "south", "east", "west", "up", "down"):
                    px, py, u, v = placements[(id(c), f)]
                    c["uv"][f] = {"uv": [px, py], "uv_size": [u, v]}
            return rects, scale
    raise RuntimeError("Não foi possível empacotar UVs em 256x256")


def _paint_face(
    tex: Image.Image,
    ox: int,
    oy: int,
    u: int,
    v: int,
    c: dict,
    face: str,
    rnd: random.Random,
) -> None:
    base = c["col"]
    acc = c["accent"] or _sh(base, 1.35)
    style = c["style"]
    glow = c["glow"]

    shade_map = {"up": 1.18, "north": 1.04, "south": 0.84, "east": 0.92, "west": 0.92, "down": 0.66}
    f_shade = 1.08 if glow else shade_map[face]

    def px(ix: int, iy: int, col: tuple[int, int, int]) -> None:
        if 0 <= ix < u and 0 <= iy < v:
            tex.putpixel((ox + ix, oy + iy), (col[0], col[1], col[2], 255))

    # Base shaded pixel texture with subtle bevel & vertical gradient
    for i in range(u):
        for j in range(v):
            k = f_shade * (1.0 + rnd.uniform(-0.045, 0.045))
            if not glow and face not in ("up", "down"):
                k *= 1.06 - 0.16 * (j / max(1, v - 1))
            # Bevel edge highlight/shadow
            if u >= 4 and v >= 4:
                if i == 0 or j == 0:
                    k *= 1.12
                elif i == u - 1 or j == v - 1:
                    k *= 0.78
            px(i, j, _sh(base, k))

    # Material-specific rich HD pixel art details
    if style in ("rune_stone", "obelisk"):
        # Stone cracks
        for _ in range(max(2, (u * v) // 28)):
            cx, cy = rnd.randrange(u), rnd.randrange(v)
            px(cx, cy, _sh(base, 0.58))
            px(cx + 1, cy + 1, _sh(base, 0.64))
        # Glowing rune glyph on front/sides
        if face in ("north", "south", "east", "west") and u >= 5 and v >= 6:
            mx, my = u // 2, v // 2
            for dy in range(-v // 3, v // 3 + 1):
                px(mx, my + dy, acc)
            for dx in range(-u // 4, u // 4 + 1):
                px(mx + dx, my - v // 5, acc)
                px(mx + dx, my + v // 5, acc)
            px(mx, my, _sh(acc, 1.35))

    elif style == "moss_stone":
        for i in range(u):
            moss_h = max(1, int(v * (0.22 + 0.18 * math.sin(i * 0.7))))
            for j in range(min(v, moss_h)):
                if rnd.random() < 0.72:
                    px(i, j, _sh(acc, 0.9 + rnd.uniform(0, 0.25)))

    elif style == "golem_face" and face == "north":
        # Glowing twin furnace eyes + carved rune jaw
        ey = max(2, v // 3)
        ew = max(2, u // 5)
        for dx in range(ew):
            for dy in range(max(2, v // 7)):
                px(u // 4 - ew // 2 + dx, ey + dy, acc)
                px((3 * u) // 4 - ew // 2 + dx, ey + dy, acc)
        px(u // 4, ey, (255, 255, 220))
        px((3 * u) // 4, ey, (255, 255, 220))
        for i in range(u // 5, (4 * u) // 5):
            px(i, (3 * v) // 4, _sh(base, 0.45))

    elif style == "obsidian":
        # Volcanic magma fissures
        for _ in range(max(2, (u * v) // 32)):
            sx, sy = rnd.randrange(u), rnd.randrange(v)
            for step in range(max(2, min(u, v) // 3)):
                px(sx + step, sy + (step % 2), acc)
                if step == 1:
                    px(sx + step, sy, (255, 220, 120))

    elif style == "magma":
        for i in range(u):
            for j in range(v):
                wave = 0.5 + 0.5 * math.sin(i * 0.55 + j * 0.45)
                col = _blend(base, acc, wave * 0.75)
                if wave > 0.88:
                    col = (255, 245, 190)
                px(i, j, col)

    elif style == "dragon_face" and face == "north":
        ey = max(2, v // 3)
        for dx in range(max(2, u // 4)):
            px(u // 5 + dx, ey, acc)
            px(u // 5 + dx, ey + 1, (255, 248, 180))
            px(u - u // 5 - dx - 1, ey, acc)
            px(u - u // 5 - dx - 1, ey + 1, (255, 248, 180))
        # Brow ridge
        for i in range(1, u - 1):
            px(i, max(0, ey - 2), _sh(base, 0.5))

    elif style == "wing_fire":
        # Bat-dragon membrane ribs & glowing magma veins
        for i in range(u):
            for j in range(v):
                if j >= v - max(2, v // 5):
                    px(i, j, _blend(base, acc, (j - (v - v // 5)) / max(1, v // 5)))
                elif (i + j) % max(4, u // 4) == 0:
                    px(i, j, _sh(acc, 0.85))

    elif style == "horn":
        for j in range(v):
            t = j / max(1, v - 1)
            band = 0.75 if (j % 3 == 0) else 1.05
            col = _sh(_blend(acc, base, t), band)
            for i in range(u):
                px(i, j, col)

    elif style == "vortex":
        # Swirling diagonal spectral energy bands
        for i in range(u):
            for j in range(v):
                s = 0.5 + 0.5 * math.sin((i * 0.45) + (j * 0.65))
                if s > 0.78:
                    px(i, j, _blend(base, acc, (s - 0.78) / 0.22))

    elif style == "royal_armor":
        # Gold trim & magenta center jewel
        for i in range(u):
            px(i, 0, acc)
            px(i, v - 1, _sh(acc, 0.75))
        if face == "north" and u >= 6 and v >= 6:
            mx, my = u // 2, v // 2
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if abs(dx) + abs(dy) <= 1:
                        px(mx + dx, my + dy, (255, 70, 160))
            px(mx, my, (255, 230, 250))

    elif style == "queen_face" and face == "north":
        ey = max(2, v // 2 - 1)
        for dx in range(max(2, u // 5)):
            px(u // 4 + dx, ey, acc)
            px((3 * u) // 4 - dx - 1, ey, acc)
        px(u // 4, ey, (255, 220, 240))
        px((3 * u) // 4 - 1, ey, (255, 220, 240))
        # Royal dark eyeshadow & lips
        for i in range(u // 2 - 1, u // 2 + 2):
            px(i, (3 * v) // 4, (130, 20, 70))

    elif style == "blade":
        for i in range(u):
            for j in range(v):
                center_dist = abs(i - (u - 1) / 2.0) / max(1.0, u / 2.0)
                col = _blend(acc, base, min(1.0, center_dist))
                px(i, j, col)

    elif style == "crystal":
        for i in range(u):
            for j in range(v):
                d = abs(i - u / 2.0) / max(1.0, u / 2.0) + abs(j - v / 2.0) / max(1.0, v / 2.0)
                col = _blend(acc, base, min(1.0, d * 0.75))
                px(i, j, col)

    elif style == "gold":
        for i in range(u):
            for j in range(v):
                if (i + j) % max(5, (u + v) // 4) == 0:
                    px(i, j, _sh(base, 1.25))

    elif style == "singularity":
        for i in range(u):
            for j in range(v):
                dx = (i - u / 2.0) / max(1.0, u / 2.0)
                dy = (j - v / 2.0) / max(1.0, v / 2.0)
                r = math.hypot(dx, dy)
                if r > 0.72:
                    px(i, j, _blend(base, acc, min(1.0, (r - 0.72) / 0.28)))
                else:
                    px(i, j, (6, 3, 12))

    elif style in ("ophanim_eye", "ophanim_ring"):
        # Iconic celestial eye motif
        if u >= 4 and v >= 4:
            mx, my = u // 2, v // 2
            rx, ry = max(1.5, u * 0.36), max(1.5, v * 0.30)
            for i in range(u):
                for j in range(v):
                    d = ((i - mx) / rx) ** 2 + ((j - my) / ry) ** 2
                    if d <= 0.22:
                        px(i, j, (12, 6, 28))
                    elif d <= 0.65:
                        px(i, j, acc)
                    elif d <= 1.0:
                        px(i, j, (245, 252, 255))

    elif style == "seraph_wing":
        # Layered celestial feather barbs
        for i in range(u):
            for j in range(v):
                if (i % max(3, u // 6)) == 0:
                    px(i, j, _sh(acc, 0.95))
                elif j == 0 or j == v - 1:
                    px(i, j, acc)


# --------------------------------------------------------------------------- 3D isometric preview renderer
def _rot_vec(v: tuple[float, float, float], rot_deg: list[float]) -> tuple[float, float, float]:
    x, y, z = v
    rx, ry, rz = [math.radians(a) for a in rot_deg]
    # Bedrock Euler order: X -> Y -> Z
    if rx:
        c, s = math.cos(rx), math.sin(rx)
        y, z = y * c - z * s, y * s + z * c
    if ry:
        c, s = math.cos(ry), math.sin(ry)
        x, z = x * c + z * s, -x * s + z * c
    if rz:
        c, s = math.cos(rz), math.sin(rz)
        x, y = x * c - y * s, x * s + y * c
    return (x, y, z)


def _render_preview_3d(spec: dict, out_path: Path) -> None:
    """Renders a 3/4-angle isometric 3D preview PNG of the boss model using Pillow."""
    bones_by_name = {b["name"]: b for b in spec["bones"]}

    def world_pt(pt: tuple[float, float, float], bone_name: str) -> tuple[float, float, float]:
        cur = bone_name
        p = pt
        while cur is not None:
            b = bones_by_name[cur]
            rot = b.get("rotation")
            if rot:
                pv = b["pivot"]
                rel = (p[0] - pv[0], p[1] - pv[1], p[2] - pv[2])
                rel = _rot_vec(rel, rot)
                p = (rel[0] + pv[0], rel[1] + pv[1], rel[2] + pv[2])
            cur = b["parent"]
        return p

    # Camera transform: yaw -30 deg, pitch 16 deg
    yaw, pitch = math.radians(-30.0), math.radians(16.0)
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)

    def cam_pt(p: tuple[float, float, float]) -> tuple[float, float, float]:
        x, y, z = p
        # Bedrock north is -Z; rotate so front faces camera nicely
        x1 = x * cy - z * sy
        z1 = x * sy + z * cy
        y2 = y * cp - z1 * sp
        z2 = y * sp + z1 * cp
        return (x1, y2, z2)

    # Collect all visible quads
    quads = []
    face_defs = [
        ("north", (0, 1, 2, 3), 1.04),
        ("south", (5, 4, 7, 6), 0.78),
        ("west", (4, 0, 3, 7), 0.90),
        ("east", (1, 5, 6, 2), 0.88),
        ("up", (3, 2, 6, 7), 1.18),
        ("down", (4, 5, 1, 0), 0.62),
    ]

    all_pts = []
    for b in spec["bones"]:
        bn = b["name"]
        for c in b["cubes"]:
            ox, oy, oz = c["o"]
            sx, sy_, sz = c["s"]
            corners = [
                (ox, oy, oz),
                (ox + sx, oy, oz),
                (ox + sx, oy + sy_, oz),
                (ox, oy + sy_, oz),
                (ox, oy, oz + sz),
                (ox + sx, oy, oz + sz),
                (ox + sx, oy + sy_, oz + sz),
                (ox, oy + sy_, oz + sz),
            ]
            wc = [cam_pt(world_pt(pt, bn)) for pt in corners]
            all_pts.extend(wc)
            col = c["col"]
            acc = c["accent"]
            glow = c["glow"]
            for _, idxs, shade in face_defs:
                pts = [wc[i] for i in idxs]
                # Normal Z check in camera space (backface cull)
                ux, uy = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
                vx, vy = pts[2][0] - pts[0][0], pts[2][1] - pts[0][1]
                nz = ux * vy - uy * vx
                if nz <= 0:
                    continue
                depth = sum(p[2] for p in pts) / 4.0
                fcol = _sh(col, 1.12 if glow else shade)
                outline = _sh(acc if glow and acc else col, 1.3 if glow else 0.55)
                quads.append((depth, pts, fcol, outline))

    W, H = 384, 384
    im = Image.new("RGBA", (W, H), (14, 12, 24, 255))
    d = ImageDraw.Draw(im)
    # Subtle vertical studio gradient
    for yy in range(H):
        t = yy / H
        bg = (int(18 + 16 * t), int(14 + 12 * t), int(34 + 18 * t), 255)
        d.line([(0, yy), (W, yy)], fill=bg)
    d.rectangle([4, 4, W - 5, H - 5], outline=(90, 75, 130, 255), width=2)

    xs = [p[0] for p in all_pts]
    ys = [p[1] for p in all_pts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span = max(max_x - min_x, max_y - min_y, 1.0)
    scale = 290.0 / span
    cx_m = (min_x + max_x) / 2.0
    cy_m = (min_y + max_y) / 2.0

    # Painter's algorithm (back to front: larger z is farther when looking toward -z, wait: front is smaller z)
    quads.sort(key=lambda q: -q[0])
    for _, pts, fcol, outline in quads:
        poly = [
            (W / 2.0 + (p[0] - cx_m) * scale, H / 2.0 + 10.0 - (p[1] - cy_m) * scale)
            for p in pts
        ]
        d.polygon(poly, fill=fcol + (255,), outline=outline + (255,))

    cube_count = sum(len(b["cubes"]) for b in spec["bones"])
    d.rectangle([10, H - 34, W - 10, H - 10], fill=(10, 8, 18, 220), outline=(140, 115, 190, 255))
    d.text((18, H - 28), f"{spec['title']} ({cube_count} cubos)", fill=(245, 238, 255, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path)


# --------------------------------------------------------------------------- Bedrock animations (1.8.0)
def _build_boss_animations() -> dict:
    return {
        "format_version": "1.8.0",
        "animations": {
            # ---------------- ancient_golem ----------------
            "animation.aetheria.ancient_golem.idle": {
                "loop": True,
                "animation_length": 4.0,
                "bones": {
                    "orbitRing": {
                        "rotation": {"0.0": [0, 0, 0], "2.0": [0, 180, 0], "4.0": [0, 360, 0]},
                        "position": {"0.0": [0, 0, 0], "2.0": [0, 1.8, 0], "4.0": [0, 0, 0]},
                    },
                    "core": {
                        "rotation": {"0.0": [0, 0, 0], "2.0": [0, -180, 0], "4.0": [0, -360, 0]},
                        "position": {"0.0": [0, 0, 0], "1.0": [0, 1.2, 0], "2.0": [0, 0, 0], "3.0": [0, 1.2, 0], "4.0": [0, 0, 0]},
                    },
                    "body": {
                        "position": {"0.0": [0, 0, 0], "2.0": [0, 0.8, 0], "4.0": [0, 0, 0]},
                    },
                    "rightArm": {
                        "rotation": {"0.0": [0, 0, 0], "2.0": [-6, 0, 4], "4.0": [0, 0, 0]},
                    },
                },
            },
            "animation.aetheria.ancient_golem.move": {
                "loop": True,
                "animation_length": 1.2,
                "bones": {
                    "leftLeg": {"rotation": {"0.0": [-24, 0, 0], "0.6": [24, 0, 0], "1.2": [-24, 0, 0]}},
                    "rightLeg": {"rotation": {"0.0": [24, 0, 0], "0.6": [-24, 0, 0], "1.2": [24, 0, 0]}},
                    "leftArm": {"rotation": {"0.0": [22, 0, 0], "0.6": [-22, 0, 0], "1.2": [22, 0, 0]}},
                    "rightArm": {"rotation": {"0.0": [-18, 0, 0], "0.6": [18, 0, 0], "1.2": [-18, 0, 0]}},
                    "body": {"rotation": {"0.0": [4, 0, -3], "0.6": [4, 0, 3], "1.2": [4, 0, -3]}},
                },
            },
            "animation.aetheria.ancient_golem.attack": {
                "animation_length": 0.8,
                "bones": {
                    "rightArm": {"rotation": {"0.0": [0, 0, 0], "0.35": [-130, 0, 8], "0.55": [38, 0, -6], "0.8": [0, 0, 0]}},
                    "hammer": {"rotation": {"0.0": [0, 0, 0], "0.35": [-20, 0, 0], "0.55": [25, 0, 0], "0.8": [0, 0, 0]}},
                    "body": {"rotation": {"0.0": [0, 0, 0], "0.35": [-10, 0, 0], "0.55": [16, 0, 0], "0.8": [0, 0, 0]}},
                },
            },
            # ---------------- ignis_overlord ----------------
            "animation.aetheria.ignis_overlord.idle": {
                "loop": True,
                "animation_length": 2.4,
                "bones": {
                    "leftWing": {"rotation": {"0.0": [0, -14, -6], "1.2": [6, -34, -18], "2.4": [0, -14, -6]}},
                    "rightWing": {"rotation": {"0.0": [0, 14, 6], "1.2": [6, 34, 18], "2.4": [0, 14, 6]}},
                    "tail1": {"rotation": {"0.0": [-18, -16, 0], "1.2": [-14, 16, 0], "2.4": [-18, -16, 0]}},
                    "tail2": {"rotation": {"0.0": [10, -24, 0], "1.2": [14, 24, 0], "2.4": [10, -24, 0]}},
                    "jaw": {"rotation": {"0.0": [4, 0, 0], "1.2": [18, 0, 0], "2.4": [4, 0, 0]}},
                    "body": {"position": {"0.0": [0, 0, 0], "1.2": [0, 1.0, 0], "2.4": [0, 0, 0]}},
                },
            },
            "animation.aetheria.ignis_overlord.move": {
                "loop": True,
                "animation_length": 1.0,
                "bones": {
                    "leftLeg": {"rotation": {"0.0": [-28, 0, 0], "0.5": [28, 0, 0], "1.0": [-28, 0, 0]}},
                    "rightLeg": {"rotation": {"0.0": [28, 0, 0], "0.5": [-28, 0, 0], "1.0": [28, 0, 0]}},
                    "leftWing": {"rotation": {"0.0": [0, -10, -4], "0.5": [10, -40, -20], "1.0": [0, -10, -4]}},
                    "rightWing": {"rotation": {"0.0": [0, 10, 4], "0.5": [10, 40, 20], "1.0": [0, 10, 4]}},
                    "tail1": {"rotation": {"0.0": [-16, -22, 0], "0.5": [-16, 22, 0], "1.0": [-16, -22, 0]}},
                    "body": {"rotation": {"0.0": [8, 0, 0], "0.5": [12, 0, 0], "1.0": [8, 0, 0]}},
                },
            },
            "animation.aetheria.ignis_overlord.attack": {
                "animation_length": 0.75,
                "bones": {
                    "rightArm": {"rotation": {"0.0": [0, 0, 0], "0.3": [-120, -20, 15], "0.5": [35, 25, -10], "0.75": [0, 0, 0]}},
                    "magmaBlade": {"rotation": {"0.0": [0, 0, 0], "0.3": [-15, 0, 0], "0.5": [20, 0, 0], "0.75": [0, 0, 0]}},
                    "jaw": {"rotation": {"0.0": [0, 0, 0], "0.3": [36, 0, 0], "0.75": [0, 0, 0]}},
                    "leftWing": {"rotation": {"0.0": [0, -14, -6], "0.3": [12, -48, -22], "0.75": [0, -14, -6]}},
                    "rightWing": {"rotation": {"0.0": [0, 14, 6], "0.3": [12, 48, 22], "0.75": [0, 14, 6]}},
                },
            },
            # ---------------- shadow_queen ----------------
            "animation.aetheria.shadow_queen.idle": {
                "loop": True,
                "animation_length": 3.0,
                "bones": {
                    "root": {"position": {"0.0": [0, 1.5, 0], "1.5": [0, 4.2, 0], "3.0": [0, 1.5, 0]}},
                    "vortex1": {"rotation": {"0.0": [0, 0, 0], "1.5": [0, 180, 0], "3.0": [0, 360, 0]}},
                    "vortex2": {"rotation": {"0.0": [0, 0, 0], "1.5": [0, -180, 0], "3.0": [0, -360, 0]}},
                    "bladeFanL": {
                        "position": {"0.0": [0, 0, 0], "1.5": [2.2, 1.4, -1.0], "3.0": [0, 0, 0]},
                        "rotation": {"0.0": [0, 0, 0], "1.5": [0, -12, -8], "3.0": [0, 0, 0]},
                    },
                    "bladeFanR": {
                        "position": {"0.0": [0, 0, 0], "1.5": [-2.2, 1.4, -1.0], "3.0": [0, 0, 0]},
                        "rotation": {"0.0": [0, 0, 0], "1.5": [0, 12, 8], "3.0": [0, 0, 0]},
                    },
                    "armL1": {"rotation": {"0.0": [0, 0, -16], "1.5": [-14, 0, -24], "3.0": [0, 0, -16]}},
                    "armR1": {"rotation": {"0.0": [0, 0, 16], "1.5": [-14, 0, 24], "3.0": [0, 0, 16]}},
                    "armL2": {"rotation": {"0.0": [0, 0, -42], "1.5": [12, 0, -32], "3.0": [0, 0, -42]}},
                    "armR2": {"rotation": {"0.0": [0, 0, 42], "1.5": [12, 0, 32], "3.0": [0, 0, 42]}},
                },
            },
            "animation.aetheria.shadow_queen.move": {
                "loop": True,
                "animation_length": 1.2,
                "bones": {
                    "body": {"rotation": {"0.0": [12, 0, 0], "0.6": [16, 0, 0], "1.2": [12, 0, 0]}},
                    "bladeFanL": {"rotation": {"0.0": [0, -22, -10], "0.6": [0, -32, -14], "1.2": [0, -22, -10]}},
                    "bladeFanR": {"rotation": {"0.0": [0, 22, 10], "0.6": [0, 32, 14], "1.2": [0, 22, 10]}},
                },
            },
            "animation.aetheria.shadow_queen.attack": {
                "animation_length": 0.65,
                "bones": {
                    "armL1": {"rotation": {"0.0": [0, 0, -16], "0.3": [-85, 10, -8], "0.65": [0, 0, -16]}},
                    "armR1": {"rotation": {"0.0": [0, 0, 16], "0.3": [-85, -10, 8], "0.65": [0, 0, 16]}},
                    "armL2": {"rotation": {"0.0": [0, 0, -42], "0.3": [-65, 15, -20], "0.65": [0, 0, -42]}},
                    "armR2": {"rotation": {"0.0": [0, 0, 42], "0.3": [-65, -15, 20], "0.65": [0, 0, 42]}},
                    "bladeFanL": {"rotation": {"0.0": [0, 0, 0], "0.3": [0, 38, 12], "0.65": [0, 0, 0]}},
                    "bladeFanR": {"rotation": {"0.0": [0, 0, 0], "0.3": [0, -38, -12], "0.65": [0, 0, 0]}},
                },
            },
            # ---------------- eclipse_archon ----------------
            "animation.aetheria.eclipse_archon.idle": {
                "loop": True,
                "animation_length": 4.0,
                "bones": {
                    "core": {"position": {"0.0": [0, 0, 0], "2.0": [0, 3.5, 0], "4.0": [0, 0, 0]}},
                    "crown": {"position": {"0.0": [0, 0, 0], "2.0": [0, 2.0, 0], "4.0": [0, 0, 0]}},
                    "haloOuter": {"rotation": {"0.0": [0, 0, 0], "2.0": [0, 0, 180], "4.0": [0, 0, 360]}},
                    "haloInner": {"rotation": {"0.0": [25, 0, 18], "2.0": [25, -180, 18], "4.0": [25, -360, 18]}},
                    "wingTL": {"rotation": {"0.0": [0, -10, -34], "2.0": [8, -28, -44], "4.0": [0, -10, -34]}},
                    "wingTR": {"rotation": {"0.0": [0, 10, 34], "2.0": [8, 28, 44], "4.0": [0, 10, 34]}},
                    "wingBL": {"rotation": {"0.0": [0, -10, 34], "2.0": [-8, -28, 44], "4.0": [0, -10, 34]}},
                    "wingBR": {"rotation": {"0.0": [0, 10, -34], "2.0": [-8, 28, -44], "4.0": [0, 10, -34]}},
                },
            },
            "animation.aetheria.eclipse_archon.move": {
                "loop": True,
                "animation_length": 1.6,
                "bones": {
                    "core": {"rotation": {"0.0": [10, 0, 0], "0.8": [14, 0, 0], "1.6": [10, 0, 0]}},
                    "wingTL": {"rotation": {"0.0": [0, -14, -30], "0.8": [12, -38, -46], "1.6": [0, -14, -30]}},
                    "wingTR": {"rotation": {"0.0": [0, 14, 30], "0.8": [12, 38, 46], "1.6": [0, 14, 30]}},
                    "wingBL": {"rotation": {"0.0": [0, -14, 30], "0.8": [-12, -38, 46], "1.6": [0, -14, 30]}},
                    "wingBR": {"rotation": {"0.0": [0, 14, -30], "0.8": [-12, 38, -46], "1.6": [0, 14, -30]}},
                },
            },
            "animation.aetheria.eclipse_archon.attack": {
                "animation_length": 0.8,
                "bones": {
                    "core": {"position": {"0.0": [0, 0, 0], "0.35": [0, 2.5, -3.5], "0.8": [0, 0, 0]}},
                    "wingTL": {"rotation": {"0.0": [0, -10, -34], "0.35": [0, 22, -20], "0.8": [0, -10, -34]}},
                    "wingTR": {"rotation": {"0.0": [0, 10, 34], "0.35": [0, -22, 20], "0.8": [0, 10, 34]}},
                    "wingBL": {"rotation": {"0.0": [0, -10, 34], "0.35": [0, 22, 20], "0.8": [0, -10, 34]}},
                    "wingBR": {"rotation": {"0.0": [0, 10, -34], "0.35": [0, -22, -20], "0.8": [0, 10, -34]}},
                },
            },
        },
    }


# --------------------------------------------------------------------------- gerar_bosses_3d
def gerar_bosses_3d(BP: Path | str, RP: Path | str, ROOT: Path | str) -> dict[str, int]:
    """Gera geometrias 3D (1.12.0), texturas 256x256, animações (1.8.0), client entities e prévias."""
    _ = Path(BP)
    RP = Path(RP)
    ROOT = Path(ROOT)

    cube_counts: dict[str, int] = {}

    for spec_fn in BOSS_SPECS:
        spec = spec_fn()
        short = spec["short"]
        bones = spec["bones"]
        cube_count = sum(len(b["cubes"]) for b in bones)
        assert 26 <= cube_count <= 38, f"{short} tem {cube_count} cubos (esperado 26..38)"
        cube_counts[short] = cube_count

        # 1. Empacota UVs e pinta textura 256x256 HD
        rects, _ = _pack_uvs_256(bones)
        tex = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        rnd = random.Random(f"aetheria_boss_3d_{short}")
        for _, _, c, f in rects:
            ox, oy = c["uv"][f]["uv"]
            u, v = c["uv"][f]["uv_size"]
            _paint_face(tex, ox, oy, u, v, c, f, rnd)
        tex_path = RP / f"textures/entity/{short}.png"
        tex_path.parent.mkdir(parents=True, exist_ok=True)
        tex.save(tex_path)

        # 2. Exporta geometria 1.12.0
        out_bones = []
        for b in bones:
            entry: dict = {"name": b["name"], "pivot": b["pivot"]}
            if b["parent"]:
                entry["parent"] = b["parent"]
            if "rotation" in b:
                entry["rotation"] = b["rotation"]
            if b["cubes"]:
                entry["cubes"] = [
                    {"origin": c["o"], "size": c["s"], "uv": c["uv"]}
                    for c in b["cubes"]
                ]
            out_bones.append(entry)

        bw, bh, boff = spec["bounds"]
        geo_doc = {
            "format_version": "1.12.0",
            "minecraft:geometry": [
                {
                    "description": {
                        "identifier": f"geometry.aetheria.{short}",
                        "texture_width": 256,
                        "texture_height": 256,
                        "visible_bounds_width": bw,
                        "visible_bounds_height": bh,
                        "visible_bounds_offset": boff,
                    },
                    "bones": out_bones,
                }
            ],
        }
        _wjson(RP / f"models/entity/{short}.geo.json", geo_doc)

        # 3. Exporta RP/entity/<boss>.entity.json (1.10.0)
        egg_base, egg_ov = spec["egg"]
        ent_doc = {
            "format_version": "1.10.0",
            "minecraft:client_entity": {
                "description": {
                    "identifier": f"aetheria:{short}",
                    "materials": {"default": "entity_alphatest"},
                    "textures": {"default": f"textures/entity/{short}"},
                    "geometry": {"default": f"geometry.aetheria.{short}"},
                    "animations": {
                        "idle": f"animation.aetheria.{short}.idle",
                        "move": f"animation.aetheria.{short}.move",
                        "attack": f"animation.aetheria.{short}.attack",
                    },
                    "scripts": {
                        "animate": [
                            "idle",
                            {"move": "query.modified_move_speed > 0.02"},
                            {"attack": "variable.attack_time > 0.0"},
                        ]
                    },
                    "render_controllers": ["controller.render.default"],
                    "spawn_egg": {"base_color": egg_base, "overlay_color": egg_ov},
                }
            },
        }
        _wjson(RP / f"entity/{short}.entity.json", ent_doc)

        # 4. Gera prévia 3D isométrica em tools/previas/<boss>.png
        _render_preview_3d(spec, ROOT / f"tools/previas/{short}.png")

    # 5. Exporta RP/animations/bosses.animation.json (1.8.0)
    _wjson(RP / "animations/bosses.animation.json", _build_boss_animations())
    return cube_counts


# --------------------------------------------------------------------------- BOSS_POWERS_JS (@minecraft/server 2.0.0)
BOSS_POWERS_JS = r'''
// ==================== PODERES ESPECIAIS DOS 4 BOSSES (@minecraft/server 2.0.0) ====================
const _BP_TYPES = [
  "aetheria:ancient_golem",
  "aetheria:ignis_overlord",
  "aetheria:shadow_queen",
  "aetheria:eclipse_archon"
];
const _bpCooldowns = new Map();
const _bpNextSkill = new Map();
const _bpPending = [];
const _bpTracked = new Set();
let _bpLastScan = -100;

function _bpValid(e) {
  try { return typeof e?.isValid === "function" ? e.isValid() : Boolean(e?.isValid); } catch { return false; }
}

function _bpPlayersNear(dim, loc, radius) {
  try { return dim.getPlayers({ location: loc, maxDistance: radius }); } catch { return []; }
}

function _bpParticleRing(dim, center, radius, count, particleId, yOff = 0.4) {
  for (let i = 0; i < count; i++) {
    const a = (i / count) * Math.PI * 2;
    try {
      dim.spawnParticle(particleId, {
        x: center.x + Math.cos(a) * radius,
        y: center.y + yOff,
        z: center.z + Math.sin(a) * radius
      });
    } catch {}
  }
}

function _bpSoundNear(players, soundId, volume = 1.0, pitch = 1.0) {
  for (const p of players) {
    try { p.playSound(soundId, { volume, pitch }); } catch {}
  }
}

function _bpWarn(players, chatText, barText) {
  for (const p of players) {
    try { p.sendMessage(chatText); } catch {}
    try { p.onScreenDisplay.setActionBar(barText); } catch {}
  }
}

function _bpKnockback(ent, dx, dz, hStr, vStr) {
  try {
    const len = Math.hypot(dx, dz) || 1;
    ent.applyKnockback({ x: (dx / len) * hStr, z: (dz / len) * hStr }, vStr);
  } catch {}
}

function _bpDamage(target, amount, cause, boss) {
  try { target.applyDamage(amount, { cause, damagingEntity: boss }); } catch {}
}

function _bpEffect(target, effectId, duration, amplifier = 0) {
  try { target.addEffect(effectId, duration, { amplifier, showParticles: true }); } catch {}
}

function _bpScanBosses(now) {
  if (now - _bpLastScan < 60) return;
  _bpLastScan = now;
  for (const dimId of ["overworld", "nether", "the_end"]) {
    let dim;
    try { dim = world.getDimension(dimId); } catch { continue; }
    for (const type of _BP_TYPES) {
      try {
        for (const e of dim.getEntities({ type })) {
          if (_bpValid(e)) _bpTracked.add(e);
        }
      } catch {}
    }
  }
}

function _bpStartPower(boss, now) {
  const dim = boss.dimension;
  const loc = boss.location;
  const near = _bpPlayersNear(dim, loc, 20);
  if (near.length === 0) return;

  const idx = (_bpNextSkill.get(boss.id) ?? 0) % 2;
  _bpNextSkill.set(boss.id, idx + 1);

  if (boss.typeId === "aetheria:ancient_golem") {
    if (idx === 0) {
      // Seismic Slam
      _bpWarn(near, "§6⚠ [Golem Ancestral] §eErgue o Martelo Sísmico! Afaste-se!", "§6⚠ MARTELO SÍSMICO — AFASTE-SE!");
      _bpParticleRing(dim, loc, 8.5, 22, "minecraft:critical_hit_emitter", 0.5);
      _bpSoundNear(near, "mob.irongolem.throw", 1.2, 0.75);
      _bpPending.push({ boss, power: "golem_slam", due: now + 30 });
      _bpCooldowns.set(boss.id, now + 150);
    } else {
      // Runic Barrier
      _bpWarn(near, "§6⚠ [Golem Ancestral] §bAtiva Barreira Rúnica!", "§b⚠ BARREIRA RÚNICA!");
      _bpParticleRing(dim, loc, 6.0, 20, "minecraft:endrod", 1.2);
      _bpSoundNear(near, "beacon.activate", 1.0, 1.1);
      _bpPending.push({ boss, power: "golem_barrier", due: now + 20 });
      _bpCooldowns.set(boss.id, now + 170);
    }
  } else if (boss.typeId === "aetheria:ignis_overlord") {
    if (idx === 0) {
      // Magma Nova
      _bpWarn(near, "§c⚠ [Ignaroth] §6Carregando Nova de Magma!", "§c⚠ NOVA DE MAGMA — RECUE!");
      _bpParticleRing(dim, loc, 11.0, 28, "minecraft:basic_flame_particle", 0.7);
      _bpSoundNear(near, "mob.blaze.breathe", 1.2, 0.7);
      _bpPending.push({ boss, power: "ignis_nova", due: now + 30 });
      _bpCooldowns.set(boss.id, now + 150);
    } else {
      // Ash Pull + Meteor Volley
      _bpWarn(near, "§c⚠ [Ignaroth] §ePuxão das Cinzas & Chuva de Meteoros!", "§6⚠ CHUVA DE METEOROS!");
      for (const p of near) {
        _bpParticleRing(dim, p.location, 2.5, 10, "minecraft:lava_particle", 1.5);
      }
      _bpSoundNear(near, "mob.ghast.charge", 1.1, 0.8);
      _bpPending.push({ boss, power: "ignis_meteor", due: now + 30 });
      _bpCooldowns.set(boss.id, now + 165);
    }
  } else if (boss.typeId === "aetheria:shadow_queen") {
    if (idx === 0) {
      // Void Blink
      const target = near[0];
      _bpWarn(near, "§5⚠ [Rainha Sombria] §dDesaparece no Vórtice...", "§5⚠ SALTO DO VAZIO!");
      _bpParticleRing(dim, loc, 3.0, 16, "minecraft:dragon_breath_trail", 1.0);
      _bpParticleRing(dim, target.location, 2.5, 14, "minecraft:dragon_breath_trail", 0.6);
      _bpSoundNear(near, "mob.endermen.portal", 1.1, 0.85);
      _bpPending.push({ boss, power: "queen_blink", due: now + 24, target });
      _bpCooldowns.set(boss.id, now + 140);
    } else {
      // Phantom Blade Fan
      const target = near[0];
      const dx = target.location.x - loc.x;
      const dz = target.location.z - loc.z;
      const aimAngle = Math.atan2(dz, dx);
      _bpWarn(near, "§5⚠ [Rainha Sombria] §dAbre o Leque de Lâminas Espectrais!", "§d⚠ LEQUE DE LÂMINAS — DESVIE!");
      for (let k = -2; k <= 2; k++) {
        const a = aimAngle + k * 0.24;
        for (let r = 2; r <= 10; r += 2) {
          try {
            dim.spawnParticle("minecraft:endrod", {
              x: loc.x + Math.cos(a) * r,
              y: loc.y + 1.4,
              z: loc.z + Math.sin(a) * r
            });
          } catch {}
        }
      }
      _bpSoundNear(near, "mob.vex.charge", 1.1, 0.9);
      _bpPending.push({ boss, power: "queen_blades", due: now + 28, aimAngle });
      _bpCooldowns.set(boss.id, now + 155);
    }
  } else if (boss.typeId === "aetheria:eclipse_archon") {
    if (idx === 0) {
      // Gravity Well (2 stages: pull then outward blast)
      _bpWarn(near, "§b⚠ [Arconte do Eclipse] §dPoço Gravitacional — Singularidade!", "§d⚠ POÇO GRAVITACIONAL!");
      _bpParticleRing(dim, loc, 13.0, 28, "minecraft:endrod", 1.5);
      _bpSoundNear(near, "beacon.ambient", 1.2, 0.7);
      _bpPending.push({ boss, power: "archon_pull", due: now + 12 });
      _bpPending.push({ boss, power: "archon_blast", due: now + 36 });
      _bpCooldowns.set(boss.id, now + 165);
    } else {
      // Eclipse Judgment (delayed strike on marked player spots)
      const marks = near.map((p) => ({ x: p.location.x, y: p.location.y, z: p.location.z }));
      _bpWarn(near, "§b⚠ [Arconte do Eclipse] §eJulgamento do Eclipse — Saia da marca!", "§e⚠ JULGAMENTO DO ECLIPSE — MOVA-SE!");
      for (const m of marks) {
        _bpParticleRing(dim, m, 3.8, 16, "minecraft:endrod", 0.3);
      }
      _bpSoundNear(near, "ambient.weather.thunder", 1.1, 1.15);
      _bpPending.push({ boss, power: "archon_judgment", due: now + 34, marks });
      _bpCooldowns.set(boss.id, now + 175);
    }
  }
}

function _bpExecutePending(job) {
  const boss = job.boss;
  if (!_bpValid(boss)) return;
  const dim = boss.dimension;
  const loc = boss.location;

  if (job.power === "golem_slam") {
    _bpParticleRing(dim, loc, 8.5, 28, "minecraft:large_explosion", 0.5);
    const victims = _bpPlayersNear(dim, loc, 9.0);
    _bpSoundNear(victims, "random.explode", 1.1, 0.8);
    for (const p of victims) {
      _bpDamage(p, 11, EntityDamageCause.entityAttack, boss);
      _bpKnockback(p, p.location.x - loc.x, p.location.z - loc.z, 2.0, 0.65);
      _bpEffect(p, "slowness", 80, 1);
    }
  } else if (job.power === "golem_barrier") {
    _bpEffect(boss, "resistance", 100, 2);
    _bpParticleRing(dim, loc, 6.5, 24, "minecraft:endrod", 1.2);
    const victims = _bpPlayersNear(dim, loc, 7.0);
    _bpSoundNear(victims, "mob.evocation_illager.cast_spell", 1.1, 0.9);
    for (const p of victims) {
      _bpDamage(p, 6, EntityDamageCause.magic, boss);
      _bpKnockback(p, p.location.x - loc.x, p.location.z - loc.z, 2.2, 0.5);
    }
  } else if (job.power === "ignis_nova") {
    _bpParticleRing(dim, loc, 6.0, 18, "minecraft:lava_particle", 0.8);
    _bpParticleRing(dim, loc, 11.5, 32, "minecraft:basic_flame_particle", 0.8);
    try { dim.spawnParticle("minecraft:huge_explosion_emitter", loc); } catch {}
    const victims = _bpPlayersNear(dim, loc, 12.0);
    _bpSoundNear(victims, "random.explode", 1.2, 0.75);
    for (const p of victims) {
      _bpDamage(p, 12, EntityDamageCause.fire, boss);
      try { p.setOnFire(6, true); } catch {}
      _bpKnockback(p, p.location.x - loc.x, p.location.z - loc.z, 1.8, 0.55);
    }
  } else if (job.power === "ignis_meteor") {
    const victims = _bpPlayersNear(dim, loc, 14.0);
    _bpSoundNear(victims, "fire.ignite", 1.1, 0.8);
    for (const p of victims) {
      // Ash Pull inward
      _bpKnockback(p, loc.x - p.location.x, loc.z - p.location.z, 1.5, 0.35);
      // Meteor impact burst
      _bpParticleRing(dim, p.location, 2.2, 12, "minecraft:basic_flame_particle", 0.6);
      try { dim.spawnParticle("minecraft:large_explosion", { x: p.location.x, y: p.location.y + 1.0, z: p.location.z }); } catch {}
      _bpDamage(p, 10, EntityDamageCause.fire, boss);
      try { p.setOnFire(4, true); } catch {}
    }
  } else if (job.power === "queen_blink") {
    const t = job.target;
    if (_bpValid(t) && t.dimension.id === dim.id) {
      let yaw = 0;
      try { yaw = (t.getRotation().y * Math.PI) / 180; } catch {}
      const dest = {
        x: t.location.x + Math.sin(yaw) * 2.5,
        y: t.location.y + 0.5,
        z: t.location.z - Math.cos(yaw) * 2.5
      };
      try { boss.teleport(dest, { dimension: dim }); } catch {}
      _bpParticleRing(dim, dest, 3.0, 20, "minecraft:dragon_breath_trail", 0.9);
      const victims = _bpPlayersNear(dim, dest, 5.5);
      _bpSoundNear(victims, "mob.endermen.portal", 1.2, 1.1);
      for (const p of victims) {
        _bpDamage(p, 10, EntityDamageCause.magic, boss);
        _bpEffect(p, "blindness", 70, 0);
        _bpEffect(p, "wither", 80, 1);
      }
    }
  } else if (job.power === "queen_blades") {
    const aim = job.aimAngle ?? 0;
    const victims = _bpPlayersNear(dim, loc, 12.5);
    _bpSoundNear(victims, "mob.phantom.swoop", 1.2, 0.9);
    for (const p of victims) {
      const ang = Math.atan2(p.location.z - loc.z, p.location.x - loc.x);
      let diff = Math.abs(ang - aim);
      if (diff > Math.PI) diff = Math.PI * 2 - diff;
      if (diff <= 1.05) {
        _bpDamage(p, 11, EntityDamageCause.magic, boss);
        _bpEffect(p, "levitation", 40, 0);
        _bpEffect(p, "darkness", 80, 0);
        _bpParticleRing(dim, p.location, 1.5, 10, "minecraft:endrod", 1.0);
      }
    }
  } else if (job.power === "archon_pull") {
    _bpParticleRing(dim, loc, 7.0, 22, "minecraft:dragon_breath_trail", 1.2);
    const victims = _bpPlayersNear(dim, loc, 15.0);
    _bpSoundNear(victims, "mob.endermen.portal", 1.0, 0.65);
    for (const p of victims) {
      _bpKnockback(p, loc.x - p.location.x, loc.z - p.location.z, 1.9, 0.3);
    }
  } else if (job.power === "archon_blast") {
    _bpParticleRing(dim, loc, 11.0, 32, "minecraft:endrod", 1.2);
    try { dim.spawnParticle("minecraft:huge_explosion_emitter", loc); } catch {}
    const victims = _bpPlayersNear(dim, loc, 11.0);
    _bpSoundNear(victims, "random.explode", 1.2, 0.7);
    for (const p of victims) {
      _bpDamage(p, 13, EntityDamageCause.magic, boss);
      _bpKnockback(p, p.location.x - loc.x, p.location.z - loc.z, 2.4, 0.7);
      _bpEffect(p, "slowness", 60, 1);
    }
  } else if (job.power === "archon_judgment") {
    const marks = job.marks ?? [];
    for (const m of marks) {
      // Celestial lightning pillar visual
      for (let h = 0; h <= 8; h += 1) {
        try { dim.spawnParticle("minecraft:endrod", { x: m.x, y: m.y + h, z: m.z }); } catch {}
      }
      _bpParticleRing(dim, m, 4.2, 20, "minecraft:critical_hit_emitter", 0.5);
      const victims = _bpPlayersNear(dim, m, 4.5);
      _bpSoundNear(victims, "ambient.weather.lightning.impact", 1.2, 1.0);
      for (const p of victims) {
        _bpDamage(p, 14, EntityDamageCause.lightning, boss);
        _bpEffect(p, "wither", 100, 1);
        _bpEffect(p, "weakness", 100, 1);
      }
    }
  }
}

function tickBossPowers(tick) {
  let now = 0;
  try { now = system.currentTick; } catch { now = Number(tick) || 0; }
  _bpScanBosses(now);

  // Execute due telegraphed strikes
  for (let i = _bpPending.length - 1; i >= 0; i--) {
    if (_bpPending[i].due <= now) {
      const job = _bpPending.splice(i, 1)[0];
      try { _bpExecutePending(job); } catch {}
    }
  }

  // Trigger new powers for tracked bosses off cooldown
  for (const boss of [..._bpTracked]) {
    if (!_bpValid(boss)) {
      _bpTracked.delete(boss);
      _bpCooldowns.delete(boss.id);
      _bpNextSkill.delete(boss.id);
      continue;
    }
    if ((_bpCooldowns.get(boss.id) ?? 0) > now) continue;
    try { _bpStartPower(boss, now); } catch {}
  }
}
'''


if __name__ == "__main__":
    _root = Path(__file__).resolve().parent.parent
    counts = gerar_bosses_3d(_root / "AetheriaRPG_BP", _root / "AetheriaRPG_RP", _root)
    print("Bosses 3D gerados:", counts)
