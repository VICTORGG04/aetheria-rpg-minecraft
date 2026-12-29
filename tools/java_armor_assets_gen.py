#!/usr/bin/env python3
"""Generate custom Minecraft 1.21.4 armor assets for Aetheria RPG v4.1.

Outputs (Java Fabric 1.21.4 ONLY — does NOT touch Java sources or Bedrock packs):
  1. assets/aetheria/equipment/<set_id>.json  (31 sets)
  2. assets/aetheria/textures/entity/equipment/humanoid/<set_id>.png  (31 × 64×32 RGBA)
  3. assets/aetheria/textures/entity/equipment/humanoid_leggings/<set_id>.png  (31 × 64×32 RGBA)
  4. assets/aetheria/textures/item/<item_id>.png  (111 × 32×32 HD RGBA matching icons)
  5. Contact sheet showcase PNG (front + back worn preview + icons + Mithril vs Diamond + tier strip)
"""

from __future__ import annotations

import json
import math
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "java-fabric" / "src" / "main" / "resources" / "assets" / "aetheria"
EQUIP_JSON_DIR = ASSETS / "equipment"
HUMANOID_DIR = ASSETS / "textures" / "entity" / "equipment" / "humanoid"
LEGGINGS_DIR = ASSETS / "textures" / "entity" / "equipment" / "humanoid_leggings"
ITEM_TEX_DIR = ASSETS / "textures" / "item"

SHOWCASE_PATH = Path(
    "/home/ingrid-cavalcante/.gemini/antigravity/brain/"
    "62482b77-e1d9-4552-afae-aadeb346ddf0/armors_v41_showcase.png"
)

RGBA = Tuple[int, int, int, int]
Ramp = Tuple[RGBA, RGBA, RGBA, RGBA, RGBA]  # outline, shadow, base, highlight, specular


def hx(s: str, a: int = 255) -> RGBA:
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


def mix(c1: RGBA, c2: RGBA, t: float) -> RGBA:
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
        int(round(c1[3] + (c2[3] - c1[3]) * t)),
    )


def ramp(outline: str, shadow: str, base: str, hi: str, spec: str) -> Ramp:
    return (hx(outline), hx(shadow), hx(base), hx(hi), hx(spec))


@dataclass(frozen=True)
class ArmorSpec:
    set_id: str
    display_name: str
    archetype: str  # plate, mithril, runic, volcanic, winged, abyssal, shadow, robe, ranger, bard, vampire
    tier: int       # 1, 2, 3 (standalone sets pick their visual tier 1..3)
    primary: Ramp
    trim: Ramp
    accent: Ramp    # glowing runes / gems / feathers / visor eyes
    cloth: Ramp     # under-tunic / cloak / leather lining
    accent2: Optional[RGBA] = None  # optional secondary glow (e.g. dual cyan+magenta runes)
    visor_glow: bool = False
    boot_height: int = 6            # 6 or 7 px from bottom of 12px leg box
    head_style: str = "helm"        # helm, winged, horned, hood, crown, circlet, beret, abyssal, halo, visor
    back_style: str = "cape"        # plate, wings, cape, rune_spine, quiver, bat_wings, sash, emblem
    item_map: Dict[str, str] = None # slot -> texture filename stem (no .png)


def _std_class_items(set_id: str) -> Dict[str, str]:
    return {
        "helmet": f"{set_id}_capacete",
        "chestplate": f"{set_id}_peitoral",
        "leggings": f"{set_id}_calcas",
        "boots": f"{set_id}_botas",
    }


def build_specs() -> List[ArmorSpec]:
    specs: List[ArmorSpec] = [
        # ------------------------------------------------------------------
        # 7 STANDALONE SETS
        # ------------------------------------------------------------------
        ArmorSpec(
            set_id="aco",
            display_name="Aço Rochoso",
            archetype="plate",
            tier=1,
            primary=ramp("#1b1f26", "#39404b", "#566070", "#7c8899", "#a9b5c4"),
            trim=ramp("#26190e", "#5b3a20", "#8e5c32", "#bf834b", "#e6b47e"),
            accent=ramp("#26190e", "#6e4422", "#b87a3d", "#e0a960", "#ffe0a3"),
            cloth=ramp("#141518", "#26282e", "#3a3d46", "#4e535e", "#636a78"),
            visor_glow=False,
            boot_height=6,
            head_style="visor",
            back_style="plate",
            item_map={"helmet": "aco_helmet", "chestplate": "aco_chestplate", "boots": "aco_boots"},
        ),
        ArmorSpec(
            set_id="mithril",
            display_name="Mithril",
            archetype="mithril",
            tier=3,
            # Pearlescent silver-platinum — ZERO resemblance to vanilla Diamond blue!
            primary=ramp("#2d3646", "#7a8699", "#c8d3e0", "#e9f0f8", "#ffffff"),
            trim=ramp("#4d3a16", "#9a7b32", "#d8b85a", "#f4df92", "#fff6cf"),
            accent=ramp("#0a3b52", "#1490b8", "#3ad8f5", "#96f2ff", "#e8feff"),
            cloth=ramp("#1f2836", "#3d4d66", "#5e7494", "#8298b8", "#a8bcda"),
            accent2=hx("#f7e396"),
            visor_glow=True,
            boot_height=7,
            head_style="winged",
            back_style="wings",
            item_map={"helmet": "mithril_helmet", "chestplate": "mithril_chestplate", "boots": "mithril_boots"},
        ),
        ArmorSpec(
            set_id="runica",
            display_name="Armadura Rúnica",
            archetype="runic",
            tier=3,
            primary=ramp("#110a1a", "#26163b", "#3c2359", "#5c3982", "#865cb0"),
            trim=ramp("#422a0a", "#8f6218", "#d49f2e", "#f7d463", "#fff0a8"),
            accent=ramp("#4d084a", "#b01fa6", "#f050e8", "#ff9cfa", "#ffe0fe"),
            cloth=ramp("#0c0814", "#1b112c", "#2b1c45", "#3f2c61", "#5a4282"),
            accent2=hx("#38f5ff"),
            visor_glow=True,
            boot_height=7,
            head_style="crown",
            back_style="rune_spine",
            item_map={"helmet": "runica_helmet", "chestplate": "runica_chestplate", "boots": "runica_boots"},
        ),
        ArmorSpec(
            set_id="adamantita",
            display_name="Adamantita",
            archetype="volcanic",
            tier=3,
            primary=ramp("#120808", "#2b1315", "#471c20", "#6e292e", "#9c3b40"),
            trim=ramp("#1a0c0a", "#3c1a16", "#6b261e", "#9e3b2b", "#cf5d42"),
            accent=ramp("#591202", "#b82d08", "#ff621a", "#ffb038", "#fff0a6"),
            cloth=ramp("#0d080a", "#1f1214", "#331b1d", "#4a282b", "#66393c"),
            accent2=hx("#ffdd55"),
            visor_glow=True,
            boot_height=7,
            head_style="horned",
            back_style="rune_spine",
            item_map={"helmet": "adamantita_helmet", "chestplate": "adamantita_chestplate", "boots": "adamantita_boots"},
        ),
        ArmorSpec(
            set_id="aether_wings",
            display_name="Manto Alado do Éter",
            archetype="winged",
            tier=3,
            primary=ramp("#4a4f61", "#9ba4b8", "#dde4f0", "#f4f7fc", "#ffffff"),
            trim=ramp("#4d350a", "#a6791e", "#e5b83b", "#ffe07d", "#fff7d1"),
            accent=ramp("#0a3266", "#1678d9", "#42c8ff", "#9ce8ff", "#e8fbff"),
            cloth=ramp("#2c4166", "#4b72a8", "#74a2d9", "#a3ccf5", "#d9ecff"),
            accent2=hx("#ffe88a"),
            visor_glow=True,
            boot_height=7,
            head_style="halo",
            back_style="wings",
            item_map={"chestplate": "aether_wings_chestplate"},
        ),
        ArmorSpec(
            set_id="abismo",
            display_name="Elmo do Abismo",
            archetype="abyssal",
            tier=3,
            primary=ramp("#080614", "#181233", "#2b2054", "#44347d", "#6a54b0"),
            trim=ramp("#060512", "#121029", "#241d4a", "#3d3373", "#5f52a3"),
            accent=ramp("#043b4d", "#0e9ec2", "#3af0ff", "#a1faff", "#e8ffff"),
            cloth=ramp("#05040d", "#110d24", "#1f173d", "#312459", "#48377d"),
            accent2=hx("#c04aff"),
            visor_glow=True,
            boot_height=7,
            head_style="abyssal",
            back_style="rune_spine",
            item_map={"helmet": "elmo_do_abismo"},
        ),
        ArmorSpec(
            set_id="manto_sombrio",
            display_name="Manto Sombrio",
            archetype="shadow",
            tier=3,
            primary=ramp("#09090d", "#191922", "#2b2a38", "#413f54", "#5f5c78"),
            trim=ramp("#280e3d", "#5a2180", "#9642cc", "#c97aff", "#efd1ff"),
            accent=ramp("#3b0e5e", "#7d29b8", "#c25cff", "#e3a6ff", "#f9e3ff"),
            cloth=ramp("#060609", "#121118", "#1f1d29", "#302d40", "#454159"),
            accent2=hx("#75f0ff"),
            visor_glow=True,
            boot_height=6,
            head_style="hood",
            back_style="cape",
            item_map={"chestplate": "manto_sombrio"},
        ),

        # ------------------------------------------------------------------
        # 24 CLASS ARMOR SETS (8 classes × 3 tiers)
        # ------------------------------------------------------------------
        # 1. GUERREIRO: bronze-crimson iron -> crimson-gold plate -> blazing lion-lord gold/ruby
        ArmorSpec(
            set_id="guerreiro_1", display_name="Guerreiro T1", archetype="plate", tier=1,
            primary=ramp("#1e1a1a", "#473b38", "#6e5c56", "#968077", "#bfaba2"),
            trim=ramp("#2e1711", "#6b2f21", "#9e4832", "#c7684e", "#e89278"),
            accent=ramp("#33100d", "#7a1f1b", "#bd332c", "#e65b4c", "#ff9a8a"),
            cloth=ramp("#171312", "#302421", "#4a3833", "#664e47", "#85675e"),
            visor_glow=False, boot_height=6, head_style="helm", back_style="plate",
            item_map=_std_class_items("guerreiro_1"),
        ),
        ArmorSpec(
            set_id="guerreiro_2", display_name="Guerreiro T2", archetype="plate", tier=2,
            primary=ramp("#2b0b0c", "#63191c", "#99282c", "#c93e40", "#f26b66"),
            trim=ramp("#3d2908", "#8a6016", "#d19b2e", "#f5cf5b", "#fff0a6"),
            accent=ramp("#4d090e", "#a81922", "#e8353f", "#ff7878", "#ffc2be"),
            cloth=ramp("#1c0e10", "#381c20", "#592b30", "#7a3d42", "#9e5459"),
            visor_glow=True, boot_height=6, head_style="visor", back_style="cape",
            item_map=_std_class_items("guerreiro_2"),
        ),
        ArmorSpec(
            set_id="guerreiro_3", display_name="Guerreiro T3", archetype="plate", tier=3,
            primary=ramp("#3d2405", "#8f590f", "#d9981f", "#f7cc4d", "#fff2a8"),
            trim=ramp("#38050b", "#7d0e1a", "#c41d2e", "#f5424f", "#ff9494"),
            accent=ramp("#5e050a", "#c71422", "#ff3b30", "#ff9933", "#fff5b8"),
            cloth=ramp("#26080b", "#541118", "#851c26", "#b32c37", "#d94550"),
            accent2=hx("#ffdc5c"),
            visor_glow=True, boot_height=7, head_style="crown", back_style="cape",
            item_map=_std_class_items("guerreiro_3"),
        ),

        # 2. BRUXO: ashen violet cloak -> eldritch purple/cyan runes -> abyssal star-purple gold
        ArmorSpec(
            set_id="bruxo_1", display_name="Bruxo T1", archetype="shadow", tier=1,
            primary=ramp("#14101a", "#2f263d", "#4b3d5e", "#6a5882", "#8d7aa6"),
            trim=ramp("#1c1524", "#3d2f4d", "#634c7d", "#896dab", "#b094d1"),
            accent=ramp("#261238", "#572a82", "#8d4ac7", "#bc82f0", "#e3c4ff"),
            cloth=ramp("#0f0c14", "#211b2b", "#362c45", "#4d3f61", "#685680"),
            visor_glow=False, boot_height=6, head_style="hood", back_style="cape",
            item_map=_std_class_items("bruxo_1"),
        ),
        ArmorSpec(
            set_id="bruxo_2", display_name="Bruxo T2", archetype="runic", tier=2,
            primary=ramp("#140921", "#31164f", "#512680", "#763db3", "#9f64db"),
            trim=ramp("#0b303d", "#156e87", "#2bb3d4", "#6ce4ff", "#c7f8ff"),
            accent=ramp("#093d47", "#149ab0", "#38edff", "#9cfaff", "#e6ffff"),
            cloth=ramp("#0d0617", "#201036", "#351b57", "#4d2a7a", "#6a3da1"),
            accent2=hx("#d15cff"),
            visor_glow=True, boot_height=6, head_style="hood", back_style="rune_spine",
            item_map=_std_class_items("bruxo_2"),
        ),
        ArmorSpec(
            set_id="bruxo_3", display_name="Bruxo T3", archetype="runic", tier=3,
            primary=ramp("#0b0417", "#210c42", "#3b1770", "#5d28a6", "#8c4ee0"),
            trim=ramp("#422b08", "#916216", "#dbb035", "#fce074", "#fff5c4"),
            accent=ramp("#420b5e", "#a124d6", "#e666ff", "#f7b5ff", "#ffe8ff"),
            cloth=ramp("#07030f", "#140929", "#251047", "#3a1b6b", "#542a94"),
            accent2=hx("#52f9ff"),
            visor_glow=True, boot_height=7, head_style="horned", back_style="rune_spine",
            item_map=_std_class_items("bruxo_3"),
        ),

        # 3. MAGO: cobalt robe -> sapphire-gold archmage -> celestial indigo/diamond-star
        ArmorSpec(
            set_id="mago_1", display_name="Mago T1", archetype="robe", tier=1,
            primary=ramp("#0c1830", "#1c366b", "#2d55a3", "#4979cf", "#76a2eb"),
            trim=ramp("#2e2618", "#61502e", "#947c48", "#c2a667", "#ebd294"),
            accent=ramp("#0f345c", "#2472bd", "#52b2ff", "#9cd8ff", "#dbf2ff"),
            cloth=ramp("#081021", "#142447", "#223b70", "#335599", "#4a72bd"),
            visor_glow=False, boot_height=6, head_style="hood", back_style="sash",
            item_map=_std_class_items("mago_1"),
        ),
        ArmorSpec(
            set_id="mago_2", display_name="Mago T2", archetype="robe", tier=2,
            primary=ramp("#071538", "#103280", "#1c54c7", "#3b80f0", "#73b0ff"),
            trim=ramp("#422d08", "#916516", "#d9a930", "#fae070", "#fff5bf"),
            accent=ramp("#0a3b61", "#1a8fe0", "#4cd4ff", "#a3edff", "#e8fbff"),
            cloth=ramp("#050f29", "#0e245c", "#193b8f", "#2754bd", "#3f72de"),
            accent2=hx("#ffe066"),
            visor_glow=True, boot_height=6, head_style="circlet", back_style="sash",
            item_map=_std_class_items("mago_2"),
        ),
        ArmorSpec(
            set_id="mago_3", display_name="Mago T3", archetype="robe", tier=3,
            primary=ramp("#080826", "#16185e", "#2b309e", "#4b55d6", "#808aff"),
            trim=ramp("#264459", "#5ca8c9", "#9fe8ff", "#d9f9ff", "#ffffff"),
            accent=ramp("#0f4d66", "#2ed4ff", "#94f6ff", "#dcfeff", "#ffffff"),
            cloth=ramp("#05051a", "#0e1040", "#1a1f70", "#2c33a3", "#464fd1"),
            accent2=hx("#ffe68a"),
            visor_glow=True, boot_height=7, head_style="halo", back_style="wings",
            item_map=_std_class_items("mago_3"),
        ),

        # 4. PALADINO: silver-white -> sun-gold holy plate -> radiant angelic white/gold
        ArmorSpec(
            set_id="paladino_1", display_name="Paladino T1", archetype="plate", tier=1,
            primary=ramp("#333842", "#6e7685", "#a8b1bf", "#d1d8e3", "#f0f4fa"),
            trim=ramp("#362b17", "#6e5629", "#a88742", "#d4b468", "#f5dca0"),
            accent=ramp("#4d3c11", "#9e7c24", "#deb847", "#f7dc7e", "#fff5c9"),
            cloth=ramp("#242936", "#4b556e", "#7381a3", "#9aa9c9", "#c2cde3"),
            visor_glow=False, boot_height=6, head_style="helm", back_style="plate",
            item_map=_std_class_items("paladino_1"),
        ),
        ArmorSpec(
            set_id="paladino_2", display_name="Paladino T2", archetype="plate", tier=2,
            primary=ramp("#422b08", "#946416", "#d9a22b", "#f7d45e", "#fff2a8"),
            trim=ramp("#404654", "#8a94a8", "#cfd8e8", "#eef3fa", "#ffffff"),
            accent=ramp("#5e3e08", "#c98916", "#ffd038", "#ffea8f", "#fffbe0"),
            cloth=ramp("#2e1810", "#6b3822", "#a35736", "#cf7b53", "#f0a57d"),
            accent2=hx("#ffffff"),
            visor_glow=True, boot_height=7, head_style="visor", back_style="cape",
            item_map=_std_class_items("paladino_2"),
        ),
        ArmorSpec(
            set_id="paladino_3", display_name="Paladino T3", archetype="winged", tier=3,
            primary=ramp("#4d473b", "#aba393", "#e8e3d8", "#f9f7f2", "#ffffff"),
            trim=ramp("#523608", "#b37b14", "#f0b929", "#ffe275", "#fff7d1"),
            accent=ramp("#5e4206", "#d49817", "#ffdc4d", "#fff2a6", "#ffffff"),
            cloth=ramp("#423620", "#877145", "#c7ab71", "#ebd5a2", "#fff0cb"),
            accent2=hx("#9ef2ff"),
            visor_glow=True, boot_height=7, head_style="halo", back_style="wings",
            item_map=_std_class_items("paladino_3"),
        ),

        # 5. VAMPIRO: charcoal-burgundy -> blood-crimson obsidian -> royal scarlet/gold fangs
        ArmorSpec(
            set_id="vampiro_1", display_name="Vampiro T1", archetype="shadow", tier=1,
            primary=ramp("#140d10", "#301e26", "#4f323f", "#734a5c", "#99667c"),
            trim=ramp("#21090e", "#4f1521", "#802235", "#ad344c", "#d6546e"),
            accent=ramp("#450611", "#8f0e25", "#d41e3c", "#f7526c", "#ffa1b0"),
            cloth=ramp("#0c0709", "#1c1016", "#2e1a24", "#452736", "#61394c"),
            visor_glow=False, boot_height=6, head_style="hood", back_style="cape",
            item_map=_std_class_items("vampiro_1"),
        ),
        ArmorSpec(
            set_id="vampiro_2", display_name="Vampiro T2", archetype="vampire", tier=2,
            primary=ramp("#0d070a", "#241118", "#3d1b26", "#5e293a", "#853d53"),
            trim=ramp("#3b050d", "#870c1e", "#c91631", "#f23b57", "#ff8799"),
            accent=ramp("#52040e", "#bd0b23", "#ff2640", "#ff7888", "#ffc4cc"),
            cloth=ramp("#090406", "#1a090e", "#2e0f18", "#471825", "#662436"),
            visor_glow=True, boot_height=7, head_style="circlet", back_style="bat_wings",
            item_map=_std_class_items("vampiro_2"),
        ),
        ArmorSpec(
            set_id="vampiro_3", display_name="Vampiro T3", archetype="vampire", tier=3,
            primary=ramp("#26040a", "#5c0918", "#961127", "#cf213c", "#f54c66"),
            trim=ramp("#422b08", "#946314", "#d9a429", "#fae06e", "#fff4bd"),
            accent=ramp("#5e0210", "#d40826", "#ff2e4d", "#ff8c9e", "#ffe0e6"),
            cloth=ramp("#0f0306", "#24080f", "#3d0d1a", "#5c1528", "#80203a"),
            accent2=hx("#ffe278"),
            visor_glow=True, boot_height=7, head_style="crown", back_style="bat_wings",
            item_map=_std_class_items("vampiro_3"),
        ),

        # 6. BARDO: emerald-amber tunic -> gilded teal-gold maestro -> festival sapphire/gold
        ArmorSpec(
            set_id="bardo_1", display_name="Bardo T1", archetype="bard", tier=1,
            primary=ramp("#0e241b", "#1e4d3b", "#30785d", "#4ca382", "#78ccab"),
            trim=ramp("#3b260b", "#7d5119", "#bf802a", "#e8ae54", "#ffd58f"),
            accent=ramp("#4d2c08", "#a86614", "#eb9e2a", "#ffd06b", "#ffedc2"),
            cloth=ramp("#1c150e", "#3d2f20", "#614b34", "#85684a", "#ab8965"),
            visor_glow=False, boot_height=6, head_style="beret", back_style="sash",
            item_map=_std_class_items("bardo_1"),
        ),
        ArmorSpec(
            set_id="bardo_2", display_name="Bardo T2", archetype="bard", tier=2,
            primary=ramp("#082429", "#115059", "#1e7f8c", "#35b0bf", "#6edbe6"),
            trim=ramp("#422d08", "#946716", "#dbb02c", "#fae06c", "#fff5bf"),
            accent=ramp("#4d3806", "#b88a12", "#ffd238", "#ffec8c", "#fffad1"),
            cloth=ramp("#0c1c21", "#1d404a", "#306473", "#498a9c", "#6cb0c2"),
            accent2=hx("#ff944d"),
            visor_glow=False, boot_height=6, head_style="beret", back_style="sash",
            item_map=_std_class_items("bardo_2"),
        ),
        ArmorSpec(
            set_id="bardo_3", display_name="Bardo T3", archetype="bard", tier=3,
            primary=ramp("#09193d", "#153a8a", "#2461cf", "#4a8ef2", "#87bdff"),
            trim=ramp("#4d3408", "#ab7716", "#f0be2e", "#ffe87d", "#fff8d4"),
            accent=ramp("#4d133e", "#bd2d90", "#ff5cc8", "#fface3", "#ffe6f7"),
            cloth=ramp("#0d152b", "#1e3261", "#335196", "#4f72c2", "#7498e6"),
            accent2=hx("#ffe166"),
            visor_glow=True, boot_height=7, head_style="crown", back_style="cape",
            item_map=_std_class_items("bardo_3"),
        ),

        # 7. ARQUEIRO: forest leather/leaf -> emerald-bronze ranger -> ethereal jade/gold sylvan
        ArmorSpec(
            set_id="arqueiro_1", display_name="Arqueiro T1", archetype="ranger", tier=1,
            primary=ramp("#182112", "#334726", "#506e3c", "#729958", "#98bf7e"),
            trim=ramp("#24170c", "#52351c", "#80542f", "#ad7849", "#d49f6e"),
            accent=ramp("#2a3d14", "#5d872c", "#92c44d", "#c2e87d", "#e7fac2"),
            cloth=ramp("#1a140d", "#382b1c", "#59452e", "#7a6042", "#9e805c"),
            visor_glow=False, boot_height=6, head_style="hood", back_style="quiver",
            item_map=_std_class_items("arqueiro_1"),
        ),
        ArmorSpec(
            set_id="arqueiro_2", display_name="Arqueiro T2", archetype="ranger", tier=2,
            primary=ramp("#0d291a", "#1c5737", "#2e8a58", "#4ab87c", "#7ce0a8"),
            trim=ramp("#33210e", "#734b20", "#b37936", "#deaa5c", "#f7d494"),
            accent=ramp("#104728", "#229c59", "#48e08a", "#9cf5bf", "#dbffe9"),
            cloth=ramp("#141a14", "#2b382b", "#455944", "#617a60", "#829e80"),
            visor_glow=False, boot_height=6, head_style="hood", back_style="quiver",
            item_map=_std_class_items("arqueiro_2"),
        ),
        ArmorSpec(
            set_id="arqueiro_3", display_name="Arqueiro T3", archetype="ranger", tier=3,
            primary=ramp("#082924", "#125c51", "#209482", "#3ec7b0", "#82f0dc"),
            trim=ramp("#422f08", "#946c16", "#dbb22c", "#fae370", "#fff6c7"),
            accent=ramp("#0a4d3f", "#1ec4a0", "#61ffe0", "#b8fff0", "#ebfffb"),
            cloth=ramp("#0a1f1c", "#17423c", "#27665d", "#3c8c80", "#5ab3a5"),
            accent2=hx("#ffe675"),
            visor_glow=True, boot_height=7, head_style="winged", back_style="quiver",
            item_map=_std_class_items("arqueiro_3"),
        ),

        # 8. ASSASSINO: slate-indigo shadow -> midnight teal-silver -> void-obsidian neon-violet
        ArmorSpec(
            set_id="assassino_1", display_name="Assassino T1", archetype="shadow", tier=1,
            primary=ramp("#0e1017", "#212536", "#373e59", "#525c80", "#737fa6"),
            trim=ramp("#171824", "#31334a", "#4e5273", "#70759c", "#959bc2"),
            accent=ramp("#1b2140", "#3a498a", "#6278cf", "#94a8f0", "#cbd6ff"),
            cloth=ramp("#0a0b10", "#171a24", "#262b3b", "#394054", "#505973"),
            visor_glow=False, boot_height=6, head_style="hood", back_style="cape",
            item_map=_std_class_items("assassino_1"),
        ),
        ArmorSpec(
            set_id="assassino_2", display_name="Assassino T2", archetype="shadow", tier=2,
            primary=ramp("#08141c", "#122c3d", "#1e4761", "#31698c", "#4d91ba"),
            trim=ramp("#2c343d", "#627080", "#9aaab8", "#cbd6e0", "#f0f5fa"),
            accent=ramp("#083842", "#128ca6", "#2ee3ff", "#94f3ff", "#e0fcff"),
            cloth=ramp("#060c12", "#0f1c26", "#1a2f3d", "#294659", "#3c6178"),
            visor_glow=True, boot_height=6, head_style="hood", back_style="cape",
            item_map=_std_class_items("assassino_2"),
        ),
        ArmorSpec(
            set_id="assassino_3", display_name="Assassino T3", archetype="shadow", tier=3,
            primary=ramp("#06050c", "#120f21", "#201a38", "#342a59", "#514285"),
            trim=ramp("#2e094a", "#6a18a6", "#a833ff", "#d485ff", "#f2d6ff"),
            accent=ramp("#3b0563", "#9b1fff", "#d454ff", "#f2adff", "#fde6ff"),
            cloth=ramp("#040308", "#0c0917", "#161129", "#241c40", "#382b61"),
            accent2=hx("#4ef7ff"),
            visor_glow=True, boot_height=7, head_style="hood", back_style="rune_spine",
            item_map=_std_class_items("assassino_3"),
        ),
    ]
    assert len(specs) == 31, f"Expected 31 armor sets, got {len(specs)}"
    return specs


# ==============================================================================
# PIXEL HELPER
# ==============================================================================

class Canvas:
    def __init__(self, w: int, h: int):
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.w = w
        self.h = h

    def p(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        for yy in range(y0, y0 + h):
            for xx in range(x0, x0 + w):
                self.p(xx, yy, c)

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for xx in range(x0, x1 + 1):
            self.p(xx, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for yy in range(y0, y1 + 1):
            self.p(x, yy, c)

    def clear_rect(self, x0: int, y0: int, w: int, h: int) -> None:
        self.rect(x0, y0, w, h, (0, 0, 0, 0))

    def mirror_box_x(self, x0: int, y0: int, w: int, h: int) -> None:
        half = w // 2
        for dy in range(h):
            for dx in range(half):
                c = self.get(x0 + dx, y0 + dy)
                self.p(x0 + w - 1 - dx, y0 + dy, c)

    def shade_metal_panel(self, x0: int, y0: int, w: int, h: int, r: Ramp, brushed: bool = False,
                          edge_outline: bool = True) -> None:
        o, sh, ba, hi, sp = r
        for dy in range(h):
            for dx in range(w):
                if edge_outline and (dx == 0 or dx == w - 1):
                    c = sh
                elif edge_outline and dy == h - 1:
                    c = sh if h > 4 else o
                elif dy == 0 and w >= 4:
                    c = hi
                else:
                    # smooth vertical + horizontal curved metal bevel
                    ny = dy / max(1, h - 1)
                    nx = abs((dx - (w - 1) / 2.0) / max(1.0, w / 2.0))
                    val = 0.88 - 0.50 * ny - 0.36 * nx
                    if brushed and ((dx + dy) % 4 == 0):
                        val -= 0.12
                    if val > 0.72:
                        c = sp
                    elif val > 0.44:
                        c = hi
                    elif val > 0.16:
                        c = ba
                    else:
                        c = sh
                self.p(x0 + dx, y0 + dy, c)


def _acc2(s: ArmorSpec) -> RGBA:
    return s.accent2 if s.accent2 is not None else s.accent[3]


# ==============================================================================
# HUMANOID 64×32 WORN LAYER GENERATOR
# ==============================================================================

def _draw_head_base(cv: Canvas, s: ArmorSpec) -> None:
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    acc2 = _acc2(s)

    # Top (8,0)-(15,7)
    cv.shade_metal_panel(8, 0, 8, 8, P, brushed=(s.archetype == "plate"))
    if s.set_id == "aco":
        cv.vline(11, 0, 7, P[4]); cv.vline(12, 0, 7, P[3])
        cv.p(11, 1, T[3]); cv.p(12, 1, T[3])
    else:
        cv.vline(11, 0, 7, T[3]); cv.vline(12, 0, 7, T[2])
    if s.tier >= 2 or s.archetype in ("mithril", "runic", "volcanic", "winged", "abyssal"):
        cv.p(11, 3, A[3]); cv.p(12, 3, A[4])

    # Bottom (16,0)-(23,7) — dark interior opening for neck
    cv.rect(16, 0, 8, 8, P[0])
    cv.rect(18, 2, 4, 4, (0, 0, 0, 0))

    # Right side (0,8)-(7,15), Left side (16,8)-(23,15)
    for ox in (0, 16):
        cv.shade_metal_panel(ox, 8, 8, 8, P, brushed=(s.archetype == "plate"))
        # Subtle brow band + lower trim
        if s.set_id == "aco":
            cv.hline(ox, ox + 7, 9, P[1]); cv.hline(ox, ox + 7, 14, T[2])
            cv.p(ox + 1, 9, T[3]); cv.p(ox + 6, 9, T[3])
        else:
            cv.hline(ox, ox + 7, 9, T[2])
            cv.hline(ox, ox + 7, 14, T[1])
        # Ear/temple ornament
        if s.archetype in ("mithril", "winged"):
            cv.p(ox + 3, 10, A[3]); cv.p(ox + 4, 10, A[4])
            cv.p(ox + 2, 11, T[3]); cv.p(ox + 5, 11, T[3])
        elif s.archetype == "runic":
            cv.p(ox + 3, 12, A[3]); cv.p(ox + 4, 12, acc2)
        elif s.archetype == "volcanic":
            cv.p(ox + 2, 11, A[3]); cv.p(ox + 3, 12, A[2]); cv.p(ox + 5, 13, A[3])
        elif s.archetype == "abyssal":
            cv.p(ox + 3, 11, acc2); cv.p(ox + 4, 12, A[3])
        elif s.set_id == "aco":
            cv.p(ox + 2, 13, T[4]); cv.p(ox + 5, 13, T[4])
        else:
            cv.p(ox + 3, 12, T[3]); cv.p(ox + 4, 12, T[2])

    # Back (24,8)-(31,15)
    cv.shade_metal_panel(24, 8, 8, 8, P, brushed=(s.archetype == "plate"))
    cv.hline(24, 31, 14, T[1])
    if s.set_id == "aco":
        cv.vline(27, 8, 15, P[3]); cv.vline(28, 8, 15, P[4])
        cv.p(27, 10, T[3]); cv.p(28, 10, T[3])
    else:
        cv.hline(24, 31, 9, T[2])
        cv.vline(27, 8, 15, P[1]); cv.vline(28, 8, 15, T[2])
    if s.tier >= 2:
        cv.p(27, 11, A[3]); cv.p(28, 11, A[4])
    if s.head_style in ("hood",):
        # Hood drapes over back/sides in cloth tone
        cv.shade_metal_panel(24, 8, 8, 8, C)
        cv.vline(27, 9, 14, C[0]); cv.vline(28, 9, 14, C[1])
        cv.hline(24, 31, 14, T[2])
        if s.tier >= 2:
            cv.p(27, 10, T[3]); cv.p(28, 10, T[4])
        for ox in (0, 16):
            cv.shade_metal_panel(ox, 8, 8, 8, C)
            cv.hline(ox, ox + 7, 14, T[2])
            if s.tier >= 2:
                cv.hline(ox, ox + 7, 9, T[2])

    # Front (8,8)-(15,15)
    if s.head_style == "hood":
        cv.shade_metal_panel(8, 8, 8, 8, C)
        # Hood rim framing face
        cv.hline(8, 15, 8, C[3]); cv.hline(8, 15, 9, T[3])
        cv.vline(8, 8, 15, C[2]); cv.vline(15, 8, 15, C[1])
        cv.vline(9, 10, 14, T[2]); cv.vline(14, 10, 14, T[1])
        # Deep shadowed cowl interior around face
        cv.rect(10, 10, 4, 5, (0, 0, 0, 0))
        if s.visor_glow:
            # Subtle mysterious glowing eyes inside hood shadow!
            cv.rect(10, 10, 4, 4, (8, 5, 14, 210))
            cv.p(10, 12, A[3]); cv.p(11, 12, A[4])
            cv.p(12, 12, A[4]); cv.p(13, 12, A[3])
        else:
            # Lower mouth scarf / open face
            cv.rect(10, 13, 4, 2, C[1])
            cv.hline(10, 13, 13, T[2])
        cv.p(11, 9, A[3]); cv.p(12, 9, A[4])
    elif s.head_style == "abyssal":
        cv.shade_metal_panel(8, 8, 8, 8, P)
        # Chitinous brow ribs + glowing central abyssal eye
        cv.hline(8, 15, 8, T[3])
        cv.p(8, 9, P[0]); cv.p(15, 9, P[0])
        cv.p(11, 9, A[3]); cv.p(12, 9, A[4]); cv.p(11, 10, acc2); cv.p(12, 10, A[4])
        # Dark hollow maw/visor with fierce cyan eyes
        cv.rect(9, 11, 6, 3, (6, 4, 16, 235))
        cv.p(10, 12, A[4]); cv.p(11, 12, A[3])
        cv.p(12, 12, A[3]); cv.p(13, 12, A[4])
        cv.p(9, 11, acc2); cv.p(14, 11, acc2)
        cv.hline(8, 15, 14, T[2])
        cv.p(11, 15, T[3]); cv.p(12, 15, T[3])
    elif s.head_style == "winged":
        # Open royal brow showing heroic face + ornate nasal & forehead gem
        cv.shade_metal_panel(8, 8, 8, 4, P)
        cv.hline(8, 15, 8, T[4]); cv.hline(8, 15, 9, T[3])
        cv.p(11, 9, A[3]); cv.p(12, 9, A[4]); cv.p(11, 10, A[4]); cv.p(12, 10, A[3])
        # Cheek guards + open eyes
        cv.rect(8, 11, 2, 5, P[2]); cv.vline(8, 11, 15, P[0]); cv.vline(9, 11, 15, T[3])
        cv.rect(14, 11, 2, 5, P[2]); cv.vline(15, 11, 15, P[0]); cv.vline(14, 11, 15, T[2])
        cv.rect(10, 12, 4, 3, (0, 0, 0, 0))
        cv.vline(11, 10, 12, T[3]); cv.vline(12, 10, 12, T[4])  # slender nasal guard
        cv.p(10, 11, A[3]); cv.p(13, 11, A[3])
        # Chin rim
        cv.hline(9, 14, 15, (0, 0, 0, 0))
        cv.p(8, 15, T[2]); cv.p(15, 15, T[2])
    elif s.head_style in ("circlet", "beret", "halo"):
        # Open face with ornate crown/circlet/beret band!
        cv.clear_rect(8, 10, 8, 6)
        cv.shade_metal_panel(8, 8, 8, 2, T)
        cv.p(11, 8, A[4]); cv.p(12, 8, A[4])
        cv.p(11, 9, A[3]); cv.p(12, 9, A[2])
        if s.head_style == "beret":
            cv.shade_metal_panel(8, 8, 8, 3, P)
            cv.hline(8, 15, 10, T[3])
            cv.p(13, 9, A[4]); cv.p(14, 9, A[3])  # jaunty feather clasp
        elif s.head_style == "halo":
            # Celestial brow + side cheeks open
            cv.rect(8, 10, 1, 5, T[3]); cv.rect(15, 10, 1, 5, T[2])
            cv.p(9, 10, A[3]); cv.p(14, 10, A[3])
    else:
        # Classic heroic knight / horned / crowned visor helmet
        cv.shade_metal_panel(8, 8, 8, 8, P, brushed=(s.archetype == "plate"))
        # Brow plate + central crest trim
        cv.hline(8, 15, 9, T[3])
        cv.vline(11, 8, 10, T[4]); cv.vline(12, 8, 10, T[3])
        # Visor slit (dark recess or glowing eyes!)
        cv.rect(9, 11, 6, 2, (12, 10, 16, 240))
        if s.visor_glow:
            cv.p(10, 11, A[3]); cv.p(11, 11, A[4])
            cv.p(12, 11, A[4]); cv.p(13, 11, A[3])
        else:
            # Open eyehole slit letting player eyes peek cleanly
            cv.rect(10, 11, 4, 1, (0, 0, 0, 0))
            cv.p(11, 11, T[2]); cv.p(12, 11, T[2])
        # Nasal / breather grill
        cv.vline(11, 12, 14, T[3]); cv.vline(12, 12, 14, T[2])
        cv.p(9, 13, P[0]); cv.p(10, 13, P[1]); cv.p(13, 13, P[1]); cv.p(14, 13, P[0])
        cv.hline(9, 14, 15, T[2])
        if s.head_style == "crown":
            cv.p(11, 9, A[4]); cv.p(12, 9, acc2)
        if s.head_style == "horned":
            cv.p(9, 10, A[3]); cv.p(14, 10, A[3])
            cv.p(10, 14, A[2]); cv.p(13, 14, A[2])
        if s.archetype == "plate" and s.set_id == "aco":
            # Signature bronze rivets on Aço Rochoso helm
            cv.p(9, 9, T[4]); cv.p(14, 9, T[4])
            cv.p(8, 13, T[4]); cv.p(15, 13, T[4])


def _draw_head_overlay(cv: Canvas, s: ArmorSpec) -> None:
    """Hat overlay (32,0) renders +0.5px inflated above head — true 3D silhouette depth!"""
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    acc2 = _acc2(s)

    if s.head_style == "winged":
        # Dramatic feathered wing-crest sweeping up both sides of helmet (like Mithril / Valkyrie!)
        for ox in (32, 48):
            # Wing feathers rising diagonally back
            cv.p(ox + 2, 12, T[3]); cv.p(ox + 3, 11, P[4]); cv.p(ox + 4, 10, P[4])
            cv.p(ox + 5, 9, A[4]);  cv.p(ox + 6, 8, A[3])
            cv.p(ox + 3, 12, A[3]); cv.p(ox + 4, 11, P[3]); cv.p(ox + 5, 10, P[4])
            cv.p(ox + 6, 9, P[4]);  cv.p(ox + 7, 8, A[4])
            cv.p(ox + 4, 12, T[4]); cv.p(ox + 5, 11, A[3]); cv.p(ox + 6, 10, P[3])
            cv.p(ox + 7, 9, P[3])
        # Front wing-brow tiara + gem
        cv.p(40, 8, T[4]); cv.p(41, 8, P[4]); cv.p(42, 9, T[3])
        cv.p(43, 8, A[4]); cv.p(44, 8, A[4]); cv.p(43, 9, A[3]); cv.p(44, 9, A[3])
        cv.p(45, 9, T[3]); cv.p(46, 8, P[4]); cv.p(47, 8, T[4])
        # Wing tips visible on back edges
        cv.p(56, 8, P[4]); cv.p(57, 9, A[3]); cv.p(62, 9, A[3]); cv.p(63, 8, P[4])
        cv.p(56, 9, A[4]); cv.p(63, 9, A[4])

    elif s.head_style == "horned":
        # Fierce curved volcanic/demon horns on front-sides!
        for ox in (32, 48):
            cv.p(ox + 4, 10, T[3]); cv.p(ox + 3, 9, P[4]); cv.p(ox + 2, 8, A[3])
            cv.p(ox + 5, 10, P[3]); cv.p(ox + 4, 9, A[2]); cv.p(ox + 3, 8, A[4])
            cv.p(ox + 1, 8, A[4])
        # Front horn bases + brow crest
        cv.p(40, 8, A[4]); cv.p(40, 9, T[3]); cv.p(41, 9, P[3])
        cv.p(47, 8, A[4]); cv.p(47, 9, T[3]); cv.p(46, 9, P[3])
        cv.p(43, 8, A[4]); cv.p(44, 8, acc2); cv.p(43, 9, A[3]); cv.p(44, 9, A[3])

    elif s.head_style == "crown":
        # Royal spiked crown around top rim of overlay (40..47, 8..10) + sides + back
        for ox in (32, 40, 48, 56):
            cv.hline(ox, ox + 7, 10, T[3])
            cv.hline(ox, ox + 7, 9, T[2])
            for dx in (0, 2, 4, 6):
                cv.p(ox + dx, 8, T[4])
            cv.p(ox + 3, 8, A[4]); cv.p(ox + 4, 8, A[4])
            cv.p(ox + 1, 9, A[3]); cv.p(ox + 6, 9, acc2)
        # Prominent center jewel on front
        cv.p(43, 8, A[4]); cv.p(44, 8, A[4]); cv.p(43, 9, acc2); cv.p(44, 9, A[4])

    elif s.head_style == "halo":
        # Radiant celestial star-halo ring hovering at the crown + glowing brow
        for x in (40, 41, 42, 43, 44, 45, 46, 47):
            cv.p(x, 8, T[4] if x % 2 == 0 else A[4])
        cv.p(43, 8, A[4]); cv.p(44, 8, (255, 255, 255, 255))
        cv.p(43, 9, A[3]); cv.p(44, 9, T[4])
        # Floating star points on top face
        cv.p(40, 0, A[4]); cv.p(47, 0, A[4]); cv.p(40, 7, A[4]); cv.p(47, 7, A[4])
        cv.p(43, 0, T[4]); cv.p(44, 0, T[4]); cv.p(43, 7, T[4]); cv.p(44, 7, T[4])
        cv.p(40, 3, A[3]); cv.p(40, 4, A[3]); cv.p(47, 3, A[3]); cv.p(47, 4, A[3])
        # Side & back halo band
        for ox in (32, 48, 56):
            cv.hline(ox, ox + 7, 8, T[3])
            cv.p(ox + 3, 8, A[4]); cv.p(ox + 4, 8, A[4])

    elif s.head_style == "abyssal":
        # Curved void horns + glowing floating abyssal eye rune above forehead!
        cv.p(43, 8, A[4]); cv.p(44, 8, A[4])
        cv.p(42, 9, acc2); cv.p(43, 9, A[4]); cv.p(44, 9, A[4]); cv.p(45, 9, acc2)
        cv.p(40, 8, acc2); cv.p(40, 9, P[3]); cv.p(40, 10, P[2])
        cv.p(47, 8, acc2); cv.p(47, 9, P[3]); cv.p(47, 10, P[2])
        for ox in (32, 48):
            cv.p(ox + 2, 8, A[4]); cv.p(ox + 3, 9, acc2); cv.p(ox + 4, 10, P[3])
            cv.p(ox + 5, 8, A[3]); cv.p(ox + 6, 9, P[4])
            cv.p(ox + 1, 9, A[4])

    elif s.head_style == "hood":
        # Raised draped cowl overhang with glowing rim
        cv.hline(40, 47, 8, C[3]); cv.hline(40, 47, 9, T[3])
        cv.p(40, 10, C[2]); cv.p(47, 10, C[2])
        cv.p(40, 11, T[2]); cv.p(47, 11, T[2])
        cv.p(43, 8, A[4]); cv.p(44, 8, A[3])
        if s.tier >= 2:
            cv.p(41, 9, A[3]); cv.p(46, 9, A[3])
        for ox in (32, 48):
            cv.hline(ox, ox + 7, 8, C[3])
            cv.hline(ox, ox + 7, 9, T[2])
        # Back pointed cowl trim
        cv.hline(56, 63, 8, C[2])
        cv.p(59, 9, T[3]); cv.p(60, 9, T[3]); cv.p(59, 10, A[3]); cv.p(60, 10, A[3])

    elif s.head_style == "beret":
        # Tilted maestro plume / golden feather sweeping up side!
        cv.hline(40, 47, 8, P[3]); cv.hline(40, 47, 9, T[3])
        cv.p(46, 8, A[4]); cv.p(47, 8, A[3]); cv.p(47, 9, acc2)
        for dx in range(4):
            cv.p(50 + dx, 11 - dx, A[4] if dx >= 2 else A[3])
            cv.p(51 + dx, 11 - dx, acc2)

    elif s.head_style == "circlet":
        # Ornate diadem peaks
        cv.hline(40, 47, 9, T[3])
        cv.p(41, 8, T[4]); cv.p(43, 8, A[4]); cv.p(44, 8, A[4]); cv.p(46, 8, T[4])
        cv.p(43, 9, A[3]); cv.p(44, 9, A[4])

    elif s.head_style == "visor":
        # Sculpted brow ridge + subtle crest ridge down center
        cv.hline(40, 47, 9, T[3])
        cv.vline(43, 0, 7, T[3]); cv.vline(44, 0, 7, T[4])
        cv.p(43, 8, T[4]); cv.p(44, 8, T[4])
        if s.tier >= 2:
            cv.p(43, 9, A[4]); cv.p(44, 9, A[3])


def _draw_body(cv: Canvas, s: ArmorSpec) -> None:
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    acc2 = _acc2(s)

    # Top (20,16)-(27,19) — shoulders with transparent center neck cutout
    cv.shade_metal_panel(20, 16, 8, 4, P)
    cv.clear_rect(22, 17, 4, 2)
    cv.hline(20, 21, 16, T[3]); cv.hline(26, 27, 16, T[3])
    cv.hline(20, 21, 19, T[2]); cv.hline(26, 27, 19, T[2])

    # Bottom (28,16)-(35,19)
    cv.rect(28, 16, 8, 4, C[1])
    cv.rect(29, 17, 6, 2, C[0])

    # Sides: Right (16,20)-(19,31), Left (28,20)-(31,31)
    for ox in (16, 28):
        cv.shade_metal_panel(ox, 20, 4, 12, P, brushed=(s.archetype == "plate"))
        # Side waist belt & buckles
        cv.hline(ox, ox + 3, 28, T[2]); cv.hline(ox, ox + 3, 29, T[1])
        cv.p(ox + 1, 28, T[4]); cv.p(ox + 2, 28, T[4])
        cv.hline(ox, ox + 3, 31, T[2])
        if s.tier >= 2:
            cv.p(ox + 1, 23, A[3]); cv.p(ox + 2, 23, A[2])
            cv.p(ox + 1, 26, T[3]); cv.p(ox + 2, 26, T[3])

    # Front Chest (20,20)-(27,31)
    cv.shade_metal_panel(20, 20, 8, 12, P, brushed=(s.archetype == "plate"))
    # Gorget / collar opening
    cv.hline(22, 25, 20, C[0])
    cv.p(21, 20, T[3]); cv.p(26, 20, T[3])
    # Smooth sculpted pectorals & subtle sternum bevel
    if s.set_id == "aco":
        cv.vline(23, 21, 27, P[4]); cv.vline(24, 21, 27, P[3])
        cv.hline(21, 26, 21, P[1])
    else:
        cv.vline(23, 21, 27, P[3]); cv.vline(24, 21, 27, P[4])
        cv.hline(21, 26, 21, T[2])
    cv.p(21, 22, P[4]); cv.p(22, 22, P[4]); cv.p(25, 22, P[3]); cv.p(26, 22, P[3])
    cv.hline(21, 22, 24, P[1]); cv.hline(25, 26, 24, P[1])
    # Waist belt & ornate buckle
    cv.hline(20, 27, 28, T[1]); cv.hline(20, 27, 29, T[0])
    cv.rect(23, 28, 2, 2, T[3])
    cv.p(23, 28, A[4]); cv.p(24, 28, A[4])
    # Bottom fauld/hem trim
    cv.hline(20, 27, 30, P[2]); cv.hline(20, 27, 31, T[1])

    # Archetype-specific iconic chest motifs!
    if s.archetype == "mithril":
        # Sleek elven pearlescent breastplate with glowing cyan heart rune
        cv.p(22, 22, T[3]); cv.p(25, 22, T[3])
        cv.p(23, 23, A[4]); cv.p(24, 23, A[4])
        cv.p(23, 24, A[3]); cv.p(24, 24, acc2)
        cv.p(22, 24, A[2]); cv.p(25, 24, A[2])
        cv.p(23, 25, A[2]); cv.p(24, 25, A[2])
        cv.p(20, 31, (0, 0, 0, 0)); cv.p(27, 31, (0, 0, 0, 0))
    elif s.archetype == "runic":
        # Clean deep obsidian-violet armor with golden rim & focused vertical rune core!
        cv.shade_metal_panel(20, 20, 8, 12, P)
        cv.vline(20, 20, 31, T[2]); cv.vline(27, 20, 31, T[1])
        cv.hline(20, 27, 20, T[3]); cv.hline(20, 27, 31, T[2])
        cv.hline(20, 27, 28, T[1]); cv.hline(20, 27, 29, T[0])
        cv.rect(23, 28, 2, 2, T[4])
        # Centered glowing diamond rune + subtle shoulder glyphs
        cv.p(23, 22, A[4]); cv.p(24, 22, acc2)
        cv.p(22, 23, A[3]); cv.p(23, 23, (255, 240, 255, 255)); cv.p(24, 23, acc2); cv.p(25, 23, A[3])
        cv.p(23, 24, A[3]); cv.p(24, 24, A[4])
        cv.p(23, 26, acc2); cv.p(24, 26, A[3])
        cv.p(21, 21, A[3]); cv.p(26, 21, acc2)
    elif s.archetype == "volcanic":
        # Glowing molten lava cracks radiating from chest furnace core!
        cv.p(23, 22, A[4]); cv.p(24, 22, acc2)
        cv.p(22, 23, A[3]); cv.p(23, 23, acc2); cv.p(24, 23, A[4]); cv.p(25, 23, A[3])
        cv.p(21, 24, A[2]); cv.p(23, 24, A[3]); cv.p(24, 24, A[2]); cv.p(26, 24, A[3])
        cv.p(22, 25, A[2]); cv.p(25, 25, A[2]); cv.p(23, 26, A[3]); cv.p(24, 26, A[4])
        cv.p(21, 27, A[2]); cv.p(26, 27, A[2])
    elif s.archetype == "winged":
        # Angelic feathered chest mantle + radiant azure/gold star core
        cv.p(20, 21, A[3]); cv.p(21, 21, A[4]); cv.p(26, 21, A[4]); cv.p(27, 21, A[3])
        cv.p(23, 22, A[4]); cv.p(24, 22, A[4])
        cv.p(22, 23, T[4]); cv.p(23, 23, (255, 255, 255, 255)); cv.p(24, 23, A[4]); cv.p(25, 23, T[4])
        cv.p(23, 24, A[3]); cv.p(24, 24, A[3])
        cv.p(23, 25, T[3]); cv.p(24, 25, T[3])
    elif s.archetype == "abyssal":
        # Abyssal glowing eye embedded in chest carapace!
        cv.p(21, 22, P[0]); cv.p(26, 22, P[0])
        cv.p(22, 23, acc2); cv.p(23, 23, A[4]); cv.p(24, 23, A[4]); cv.p(25, 23, acc2)
        cv.p(23, 24, P[0]); cv.p(24, 24, A[4])
        cv.p(22, 25, A[2]); cv.p(23, 25, acc2); cv.p(24, 25, acc2); cv.p(25, 25, A[2])
    elif s.archetype == "shadow":
        # Sleek obsidian-royal shadow cloak — glow ONLY on trim edges & clasp!
        cv.shade_metal_panel(20, 20, 8, 12, C)
        cv.hline(20, 27, 20, P[2]); cv.hline(20, 27, 21, P[1])
        cv.vline(20, 20, 30, T[2]); cv.vline(27, 20, 30, T[1])
        cv.p(22, 22, T[3]); cv.p(23, 23, T[3]); cv.p(24, 24, T[2]); cv.p(25, 25, T[2])
        cv.p(23, 22, A[4]); cv.p(24, 22, A[3])
        cv.hline(20, 27, 28, P[0]); cv.rect(23, 28, 2, 2, T[3]); cv.p(23, 28, A[4])
        cv.p(20, 31, (0, 0, 0, 0)); cv.p(27, 31, (0, 0, 0, 0))
    elif s.archetype == "robe":
        # Ornate vertical wizard stole + glowing star emblems
        cv.shade_metal_panel(20, 20, 8, 12, C)
        cv.vline(21, 20, 31, P[3]); cv.vline(22, 20, 31, P[2])
        cv.vline(25, 20, 31, P[2]); cv.vline(26, 20, 31, P[3])
        cv.vline(23, 20, 31, T[2]); cv.vline(24, 20, 31, T[3])
        cv.hline(20, 27, 28, T[2]); cv.hline(20, 27, 31, T[2])
        cv.p(23, 22, A[4]); cv.p(24, 22, A[4])
        cv.p(23, 25, A[3]); cv.p(24, 25, acc2)
        cv.p(23, 29, A[4]); cv.p(24, 29, A[4])
    elif s.archetype == "ranger":
        # Leather leaf-mantle + cross-strap + brass buckle
        cv.shade_metal_panel(20, 20, 8, 12, P)
        cv.hline(20, 27, 20, P[3]); cv.hline(20, 27, 21, P[4]); cv.hline(20, 27, 22, P[1])
        cv.p(20, 23, P[2]); cv.p(22, 23, P[2]); cv.p(25, 23, P[2]); cv.p(27, 23, P[2])
        for i in range(6):
            cv.p(21 + i, 22 + i, T[3])
        cv.p(23, 24, A[4]); cv.p(24, 24, A[3])
        cv.hline(20, 27, 28, T[2]); cv.rect(23, 28, 2, 2, T[4])
    elif s.archetype == "bard":
        # Ruffled festival doublet + diagonal golden sash + musical brooch
        cv.shade_metal_panel(20, 20, 8, 12, P)
        cv.p(23, 20, C[4]); cv.p(24, 20, C[4]); cv.p(23, 21, C[3]); cv.p(24, 21, C[4])
        for i in range(7):
            cv.p(20 + i, 21 + i, T[4] if i % 2 == 0 else T[3])
        cv.p(24, 23, A[4]); cv.p(25, 23, acc2)
        cv.hline(20, 27, 28, T[3]); cv.hline(20, 27, 31, T[3])
    elif s.archetype == "vampire":
        # High-collared royal coat + crimson diamond brooch + fang lapels
        cv.shade_metal_panel(20, 20, 8, 12, P)
        cv.vline(20, 20, 22, T[3]); cv.vline(27, 20, 22, T[3])
        cv.p(22, 21, T[4]); cv.p(25, 21, T[4])
        cv.p(23, 22, A[4]); cv.p(24, 22, A[4]); cv.p(23, 23, A[3]); cv.p(24, 23, A[2])
        cv.vline(23, 24, 30, C[1]); cv.vline(24, 24, 30, C[2])
        cv.hline(20, 27, 28, T[3]); cv.rect(23, 28, 2, 2, T[4])
        cv.p(21, 30, T[3]); cv.p(26, 30, T[3])
    else:
        # Heavy Plate / Paladin / Guerreiro heroic emblem
        if s.tier >= 2:
            cv.p(23, 22, A[4]); cv.p(24, 22, A[4])
            cv.p(22, 23, A[3]); cv.p(23, 23, A[4]); cv.p(24, 23, A[4]); cv.p(25, 23, A[3])
            cv.p(23, 24, A[3]); cv.p(24, 24, A[2])
            cv.p(23, 25, T[3]); cv.p(24, 25, T[3])
        if s.set_id == "aco":
            cv.p(21, 21, T[4]); cv.p(26, 21, T[4])
            cv.p(21, 27, T[4]); cv.p(26, 27, T[4])
            cv.p(21, 30, T[4]); cv.p(26, 30, T[4])
            cv.hline(20, 27, 28, T[2]); cv.hline(20, 27, 29, T[0])
        if s.tier == 3:
            cv.p(21, 22, T[4]); cv.p(26, 22, T[4])

    # Back (32,20)-(39,31)
    cv.shade_metal_panel(32, 20, 8, 12, P, brushed=(s.archetype == "plate"))
    cv.hline(32, 39, 28, T[2]); cv.hline(32, 39, 29, T[1])
    cv.hline(32, 39, 31, T[2])

    if s.back_style == "wings":
        # Luminous sweeping feathered wings across the entire back!
        cv.rect(32, 20, 8, 12, C[1])
        wing_rows = [
            "X......X",
            "XX....XX",
            "XAX..XAX",
            ".XAAXAX.",
            ".XXAAXX.",
            "..XGGX..",
            "..XAAX..",
            ".XX..XX.",
            ".X....X.",
        ]
        for ry, row in enumerate(wing_rows):
            for rx, ch in enumerate(row):
                if ch == "X":
                    cv.p(32 + rx, 20 + ry, P[4])
                elif ch == "A":
                    cv.p(32 + rx, 20 + ry, A[3] if ry % 2 == 0 else A[4])
                elif ch == "G":
                    cv.p(32 + rx, 20 + ry, T[4])
        # Lower feather tips
        cv.p(33, 29, A[3]); cv.p(34, 29, P[4]); cv.p(37, 29, P[4]); cv.p(38, 29, A[3])
        cv.p(34, 30, A[4]); cv.p(37, 30, A[4])
        cv.vline(35, 20, 29, T[3]); cv.vline(36, 20, 29, T[4])

    elif s.back_style == "bat_wings":
        # Sharp crimson/obsidian vampire bat-wing cape across back!
        cv.rect(32, 20, 8, 12, C[0])
        for x in (32, 39):
            cv.vline(x, 20, 30, T[3])
        cv.p(33, 21, A[3]); cv.p(38, 21, A[3])
        cv.p(34, 22, A[4]); cv.p(37, 22, A[4])
        cv.p(35, 23, T[4]); cv.p(36, 23, T[4])
        cv.p(34, 24, A[3]); cv.p(37, 24, A[3])
        cv.p(33, 25, T[3]); cv.p(38, 25, T[3])
        cv.p(32, 26, A[2]); cv.p(39, 26, A[2])
        # Tattered bat hem
        cv.p(33, 31, (0, 0, 0, 0)); cv.p(35, 31, (0, 0, 0, 0)); cv.p(36, 31, (0, 0, 0, 0)); cv.p(38, 31, (0, 0, 0, 0))

    elif s.back_style == "rune_spine":
        # Sculpted glowing energy spine down the back!
        cv.vline(35, 20, 31, P[0]); cv.vline(36, 20, 31, P[0])
        for ry in (21, 23, 25, 27, 29):
            col = A[4] if (ry // 2) % 2 == 0 else acc2
            cv.p(35, ry, col); cv.p(36, ry, col)
            cv.p(34, ry + 1, T[3]); cv.p(37, ry + 1, T[3])
        cv.p(33, 22, A[3]); cv.p(38, 22, A[3])
        cv.p(33, 26, acc2); cv.p(38, 26, acc2)

    elif s.back_style == "quiver":
        # Ranger cloak + diagonal leather quiver & feathered arrows!
        cv.shade_metal_panel(32, 20, 8, 12, P)
        for i in range(6):
            cv.p(33 + i, 21 + i, T[3])
            cv.p(34 + i, 21 + i, T[1])
        # Arrow fletchings poking at top-right shoulder
        cv.p(32, 20, A[4]); cv.p(33, 20, C[4]); cv.p(32, 21, A[3])
        cv.hline(32, 39, 28, T[2]); cv.hline(32, 39, 31, T[3])

    elif s.back_style == "cape":
        # Draped royal cloak with border trim & emblem
        cv.shade_metal_panel(32, 20, 8, 12, C)
        cv.vline(32, 20, 31, T[3]); cv.vline(39, 20, 31, T[2])
        cv.hline(32, 39, 20, P[3]); cv.hline(32, 39, 31, T[3])
        if s.tier >= 2:
            cv.p(35, 23, T[4]); cv.p(36, 23, T[4])
            cv.p(35, 24, A[4]); cv.p(36, 24, A[4])
            cv.p(34, 24, T[3]); cv.p(37, 24, T[3])
            cv.p(35, 25, A[3]); cv.p(36, 25, A[3])
        if s.tier == 3:
            cv.p(34, 29, A[3]); cv.p(35, 30, A[4]); cv.p(36, 30, A[4]); cv.p(37, 29, A[3])

    elif s.back_style == "sash":
        cv.shade_metal_panel(32, 20, 8, 12, P)
        cv.vline(35, 20, 31, T[3]); cv.vline(36, 20, 31, T[4])
        cv.hline(32, 39, 28, T[3]); cv.hline(32, 39, 31, T[4])
        cv.p(35, 23, A[4]); cv.p(36, 23, A[4])
        cv.p(35, 26, acc2); cv.p(36, 26, A[3])

    else:
        # Solid articulated backplate
        cv.vline(35, 20, 30, T[2]); cv.vline(36, 20, 30, T[3])
        cv.hline(33, 38, 22, P[4]); cv.hline(33, 38, 25, P[1])
        if s.set_id == "aco":
            cv.p(33, 21, T[4]); cv.p(38, 21, T[4])
            cv.p(33, 26, T[4]); cv.p(38, 26, T[4])


def _draw_arms(cv: Canvas, s: ArmorSpec) -> None:
    """Right arm UV at (40,16) — MC mirrors automatically onto left arm."""
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    acc2 = _acc2(s)

    # Top shoulder cap (44,16)-(47,19)
    cv.shade_metal_panel(44, 16, 4, 4, P)
    cv.hline(44, 47, 16, T[3]); cv.vline(44, 16, 19, T[3])
    if s.tier >= 2:
        cv.p(45, 17, A[4]); cv.p(46, 17, A[3])

    # Bottom cuff (48,16)-(51,19)
    cv.rect(48, 16, 4, 4, C[0])

    # Arm faces: outer (40,20), front (44,20), inner (48,20), back (52,20), each 4×12
    # Cover v=20..28 (pauldron 20..24 + vambrace 25..28), leaving v=29..31 open/light cuff
    for ox in (40, 44, 48, 52):
        # Pauldron top cap
        cv.shade_metal_panel(ox, 20, 4, 5, P, brushed=(s.archetype == "plate"), edge_outline=False)
        cv.hline(ox, ox + 3, 20, T[3] if s.set_id != "aco" else P[4])
        cv.hline(ox, ox + 3, 24, T[2] if s.set_id != "aco" else P[1])
        # Under-sleeve elbow
        cv.rect(ox, 25, 4, 1, C[0])
        # Gauntlet / bracer
        cv.shade_metal_panel(ox, 26, 4, 3, P, edge_outline=False)
        cv.hline(ox, ox + 3, 26, T[2] if s.set_id != "aco" else T[3])
        cv.hline(ox, ox + 3, 28, T[1] if s.set_id != "aco" else P[0])
        # Leave fingertips clear for natural hand visibility on T1, dark fingerless glove rim on T3
        if s.tier == 3 and s.archetype in ("plate", "mithril", "runic", "volcanic", "winged", "abyssal"):
            cv.hline(ox, ox + 3, 29, C[1])

    # Prominent outer pauldron motif (40,20)-(43,24)
    if s.archetype in ("mithril", "winged"):
        cv.p(41, 21, A[4]); cv.p(42, 21, P[4]); cv.p(41, 22, P[4]); cv.p(42, 22, A[3])
        cv.p(41, 23, T[4]); cv.p(42, 23, T[4])
        cv.p(41, 27, A[3]); cv.p(42, 27, A[4])
    elif s.archetype == "runic":
        cv.p(41, 21, A[4]); cv.p(42, 22, acc2); cv.p(41, 23, A[3])
        cv.p(41, 27, acc2); cv.p(42, 27, A[3])
    elif s.archetype == "volcanic":
        cv.p(40, 21, A[4]); cv.p(41, 22, A[3]); cv.p(42, 22, acc2); cv.p(43, 23, A[2])
        cv.p(41, 27, A[3]); cv.p(42, 27, acc2)
    elif s.archetype == "abyssal":
        cv.p(41, 21, acc2); cv.p(42, 21, A[4]); cv.p(41, 22, P[0]); cv.p(42, 22, A[3])
        cv.p(41, 27, A[3]); cv.p(42, 27, acc2)
    elif s.tier >= 2:
        cv.p(41, 22, A[4]); cv.p(42, 22, A[3])
        cv.p(41, 27, T[4])
    if s.set_id == "aco":
        cv.p(40, 21, T[4]); cv.p(43, 21, T[4])
        cv.p(40, 23, T[4]); cv.p(43, 23, T[4])


def _draw_boots(cv: Canvas, s: ArmorSpec) -> None:
    """Right boot UV at (0,16) — MC mirrors automatically onto left boot."""
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    acc2 = _acc2(s)

    bh = s.boot_height  # 6 or 7 px from bottom (y=31)
    y0 = 32 - bh        # 26 or 25

    # Sole bottom face (8,16)-(11,19)
    cv.rect(8, 16, 4, 4, P[0])
    cv.rect(9, 17, 2, 2, T[1])

    for ox in (0, 4, 8, 12):
        cv.shade_metal_panel(ox, y0, 4, bh, P, brushed=(s.archetype == "plate"))
        # Top armored cuff lip
        cv.hline(ox, ox + 3, y0, T[4])
        cv.hline(ox, ox + 3, y0 + 1, T[2])
        # Reinforced sole line at y=31
        cv.hline(ox, ox + 3, 31, P[0])
        cv.hline(ox, ox + 3, 30, T[1])

    # Front shin peak & toe-cap (4, y0..31)
    cv.p(5, y0 - 1, T[4]); cv.p(6, y0 - 1, T[4])  # heroic notched greave peak!
    cv.p(5, y0 + 1, A[4] if s.tier >= 2 else T[3])
    cv.p(6, y0 + 1, acc2 if (s.tier == 3 and s.accent2) else (A[3] if s.tier >= 2 else T[4]))
    cv.hline(4, 7, 29, P[3])
    cv.p(5, 29, P[4]); cv.p(6, 29, P[4])
    cv.hline(4, 7, 30, T[2])

    # Outer side boot detail (winglet / spur / rune) (0, y0..31)
    if s.archetype in ("mithril", "winged"):
        cv.p(0, y0, A[4]); cv.p(1, y0 + 1, P[4]); cv.p(2, y0 + 2, A[3])
    elif s.archetype == "volcanic":
        cv.p(1, y0 + 2, A[4]); cv.p(2, y0 + 3, A[3])
    elif s.archetype == "runic":
        cv.p(1, y0 + 2, A[3]); cv.p(2, y0 + 3, acc2)
    elif s.set_id == "aco":
        cv.p(0, y0 + 1, T[4]); cv.p(3, y0 + 1, T[4])


def generate_humanoid_png(s: ArmorSpec) -> Image.Image:
    cv = Canvas(64, 32)
    _draw_head_base(cv, s)
    _draw_head_overlay(cv, s)
    _draw_body(cv, s)
    _draw_arms(cv, s)
    _draw_boots(cv, s)
    return cv.img


# ==============================================================================
# HUMANOID_LEGGINGS 64×32 WORN LAYER GENERATOR
# ==============================================================================

def generate_leggings_png(s: ArmorSpec) -> Image.Image:
    cv = Canvas(64, 32)
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    acc2 = _acc2(s)

    # Waistband/Pelvis box at (16,16), covering v=25..31
    y0 = 25
    h = 7
    # Bottom inner lining (28,16)-(35,19)
    cv.rect(28, 16, 8, 4, C[0])

    for ox, w in ((16, 4), (20, 8), (28, 4), (32, 8)):
        cv.shade_metal_panel(ox, y0, w, h, P, brushed=(s.archetype == "plate"))
        # Belt strap
        cv.hline(ox, ox + w - 1, 26, T[2])
        cv.hline(ox, ox + w - 1, 27, T[1])
        # Tasset rim
        cv.hline(ox, ox + w - 1, 30, P[1])
        cv.hline(ox, ox + w - 1, 31, T[2])

    # Front belt buckle & hanging tab / loincloth (20,25)-(27,31)
    cv.rect(23, 25, 2, 3, T[4])
    cv.p(23, 26, A[4]); cv.p(24, 26, acc2 if s.accent2 else A[3])
    # Decorative hanging tab
    cv.vline(23, 28, 31, T[3]); cv.vline(24, 28, 31, T[4])
    if s.tier >= 2:
        cv.p(23, 29, A[3]); cv.p(24, 29, A[4])
    # Side hip tasset rivets
    for ox in (16, 28):
        cv.p(ox + 1, 29, T[4]); cv.p(ox + 2, 29, T[4])
    # Back belt clasp
    cv.rect(35, 26, 2, 2, T[3])
    if s.tier >= 2:
        cv.p(35, 29, A[3]); cv.p(36, 29, A[3])

    # Legs box at (0,16): covers v=20..29 (leaves v=30..31 clean for boots overlap)
    for ox in (0, 4, 8, 12):
        cv.shade_metal_panel(ox, 20, 4, 10, P if s.archetype != "robe" else C, brushed=(s.archetype == "plate"))
        # Thigh trim
        cv.hline(ox, ox + 3, 20, T[2])
        # Knee strap line
        cv.hline(ox, ox + 3, 24, P[0])
        # Ankle cuff
        cv.hline(ox, ox + 3, 29, T[2])

    # Sculpted Front Knee-Cops / Poleyns (4,23)-(7,26)
    cv.rect(4, 23, 4, 4, P[2])
    cv.hline(5, 6, 23, T[4])
    cv.p(5, 24, P[4]); cv.p(6, 24, P[4])
    cv.p(5, 25, A[4] if s.tier >= 2 else T[3])
    cv.p(6, 25, acc2 if (s.tier == 3 and s.accent2) else (A[3] if s.tier >= 2 else T[4]))
    cv.hline(4, 7, 26, T[2])

    # Glowing runes / seams down outer thighs (0,20)-(3,29)
    if s.archetype in ("runic", "mithril", "volcanic", "abyssal"):
        cv.p(1, 21, A[3]); cv.p(2, 22, acc2); cv.p(1, 24, A[4]); cv.p(2, 27, acc2)
    elif s.tier >= 2:
        cv.vline(1, 21, 27, T[3]); cv.p(2, 24, A[3])

    return cv.img


# ==============================================================================
# HD 32×32 MATCHING INVENTORY ICON GENERATOR
# ==============================================================================

def _add_outline(cv: Canvas, outline_col: RGBA) -> None:
    """Add crisp 4-neighbor dark pixel-art outline around non-transparent pixels."""
    src = cv.img.copy().load()
    w, h = cv.w, cv.h
    for y in range(h):
        for x in range(w):
            if src[x, y][3] > 20:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 200:
                    cv.p(x, y, outline_col)
                    break


def _icon_shade(u: float, v: float, r: Ramp) -> RGBA:
    """Directional upper-left pixel-art bevel shading."""
    val = 0.65 - 0.55 * v - 0.35 * (u - 0.35)
    if val > 0.72:
        return r[4]
    if val > 0.45:
        return r[3]
    if val > 0.16:
        return r[2]
    return r[1]


def _draw_icon_helmet(s: ArmorSpec) -> Image.Image:
    cv = Canvas(32, 32)
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    acc2 = _acc2(s)

    # Main dome (x=7..24, y=7..25)
    for y in range(7, 25):
        for x in range(7, 25):
            # Rounded top corners & jaw taper
            if y == 7 and (x < 10 or x > 21):
                continue
            if y == 8 and (x < 9 or x > 22):
                continue
            if y == 9 and (x < 8 or x > 23):
                continue
            if y >= 21 and (x < 8 + (y - 21) or x > 23 - (y - 21)):
                continue
            # Visor cut-out
            u = (x - 7) / 17.0
            v = (y - 7) / 18.0
            if s.head_style == "hood":
                cv.p(x, y, _icon_shade(u, v, C))
            else:
                cv.p(x, y, _icon_shade(u, v, P))

    # Face / visor opening
    if s.head_style == "hood":
        cv.rect(11, 14, 10, 9, (10, 7, 16, 255))
        cv.hline(10, 21, 12, T[3]); cv.hline(10, 21, 13, T[2])
        cv.vline(10, 14, 22, T[2]); cv.vline(21, 14, 22, T[1])
        if s.visor_glow:
            cv.rect(12, 17, 3, 2, A[4]); cv.rect(17, 17, 3, 2, A[4])
            cv.p(13, 17, (255, 255, 255, 255)); cv.p(18, 17, (255, 255, 255, 255))
        else:
            cv.rect(12, 19, 8, 3, C[1])
        cv.rect(15, 9, 2, 3, A[4])
    elif s.head_style == "winged":
        # Open royal brow + nasal + sweeping side wings!
        cv.hline(8, 23, 11, T[4]); cv.hline(8, 23, 12, T[3])
        cv.rect(11, 16, 10, 8, (0, 0, 0, 0))
        cv.rect(15, 13, 2, 7, T[3]); cv.vline(15, 13, 18, T[4])
        cv.rect(11, 16, 10, 1, A[3])
        cv.rect(14, 9, 4, 3, A[3]); cv.rect(15, 10, 2, 2, (255, 255, 255, 255))
        # Jaw guards
        cv.rect(8, 16, 3, 7, P[2]); cv.rect(21, 16, 3, 7, P[1])
        cv.vline(10, 16, 22, T[3]); cv.vline(21, 16, 22, T[2])
        # Dramatic feathered wings flaring outward!
        for side in (-1, 1):
            cx = 7 if side == -1 else 24
            for i in range(5):
                cv.rect(cx + side * (i + 1), 12 - i * 1, 2, 3, P[4] if i % 2 == 0 else A[3])
                cv.p(cx + side * (i + 1), 11 - i, T[4] if i == 0 else A[4])
            cv.rect(cx + side * 2, 15, 2, 2, P[3])
            cv.p(cx + side * 3, 14, A[4])
    elif s.head_style == "horned":
        # Fierce curved horns!
        for side in (-1, 1):
            bx = 8 if side == -1 else 23
            for i, (dx, dy) in enumerate([(0, 0), (1, -1), (2, -3), (3, -5), (4, -6), (5, -7)]):
                xx = bx + side * dx
                yy = 11 + dy
                col = A[4] if i >= 4 else (A[3] if i >= 2 else T[3])
                cv.rect(xx, yy, 2, 2, col)
        # Visor slit glowing with magma/eldritch fire
        cv.rect(10, 15, 12, 4, (10, 5, 8, 255))
        cv.rect(11, 16, 4, 2, A[4]); cv.rect(17, 16, 4, 2, A[4])
        cv.p(12, 16, acc2); cv.p(18, 16, acc2)
        cv.hline(9, 22, 12, T[3]); cv.vline(15, 10, 22, T[3]); cv.vline(16, 10, 22, T[2])
        cv.rect(15, 9, 2, 3, A[4])
    elif s.head_style == "abyssal":
        # Void horns + third abyssal eye on forehead!
        for side in (-1, 1):
            bx = 8 if side == -1 else 23
            for i, (dx, dy) in enumerate([(0, 0), (2, -1), (3, -3), (3, -5), (2, -7)]):
                cv.rect(bx + side * dx, 11 + dy, 2, 2, acc2 if i % 2 else A[4])
        # Forehead third eye
        cv.rect(13, 9, 6, 3, P[0])
        cv.rect(14, 10, 4, 2, acc2); cv.rect(15, 10, 2, 2, A[4])
        # Glowing abyssal eyes
        cv.rect(10, 15, 12, 4, (5, 3, 14, 255))
        cv.rect(11, 16, 4, 2, A[4]); cv.rect(17, 16, 4, 2, A[4])
        cv.p(11, 15, acc2); cv.p(20, 15, acc2)
        cv.hline(9, 22, 23, T[3])
    elif s.head_style == "crown":
        # Golden spiked crown atop helm
        cv.hline(8, 23, 9, T[3]); cv.hline(8, 23, 8, T[4])
        for sx in (9, 13, 15, 18, 22):
            cv.rect(sx, 4 if sx in (15,) else 5, 2, 4 if sx == 15 else 3, T[4])
            cv.p(sx, 4 if sx == 15 else 5, A[4])
        cv.rect(15, 6, 2, 2, acc2)
        # Visor
        cv.rect(10, 15, 12, 3, (10, 8, 16, 255))
        if s.visor_glow:
            cv.rect(11, 16, 4, 2, A[4]); cv.rect(17, 16, 4, 2, A[4])
        cv.vline(15, 11, 22, T[3]); cv.vline(16, 11, 22, T[4])
    elif s.head_style == "halo":
        # Floating glowing ring halo above open celestial helm
        for x in range(8, 24):
            cv.p(x, 3, T[4] if x % 2 == 0 else A[4])
            cv.p(x, 4, A[3])
        cv.rect(14, 2, 4, 2, (255, 255, 255, 255))
        cv.hline(8, 23, 11, T[4]); cv.rect(11, 16, 10, 8, (0, 0, 0, 0))
        cv.rect(14, 9, 4, 3, A[4]); cv.rect(15, 10, 2, 1, (255, 255, 255, 255))
        cv.vline(10, 15, 23, T[3]); cv.vline(21, 15, 23, T[2])
    elif s.head_style == "beret":
        # Tilted maestro beret + plume!
        cv.rect(6, 8, 18, 4, P[3]); cv.hline(7, 23, 12, T[4])
        for i in range(6):
            cv.rect(20 + i, 9 - i, 2, 2, A[4] if i >= 3 else acc2)
        cv.rect(11, 16, 10, 8, (0, 0, 0, 0))
    else:
        # Classic knight visor + crest
        cv.hline(8, 23, 12, T[3]); cv.hline(8, 23, 13, T[2])
        cv.rect(15, 5, 2, 7, T[4] if s.tier >= 2 else T[3])
        cv.rect(10, 15, 12, 3, (10, 8, 14, 255))
        if s.visor_glow:
            cv.rect(11, 16, 4, 2, A[4]); cv.rect(17, 16, 4, 2, A[4])
        else:
            cv.rect(12, 16, 8, 1, (30, 24, 36, 255))
        cv.vline(15, 14, 22, T[3]); cv.vline(16, 14, 22, T[4])
        if s.set_id == "aco":
            cv.p(10, 10, T[4]); cv.p(21, 10, T[4]); cv.p(10, 20, T[4]); cv.p(21, 20, T[4])
        cv.hline(9, 22, 23, T[2])

    _add_outline(cv, P[0])
    return cv.img


def _draw_icon_chestplate(s: ArmorSpec) -> Image.Image:
    cv = Canvas(32, 32)
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    acc2 = _acc2(s)

    # Wide heroic pauldrons + chestplate torso
    for y in range(6, 27):
        for x in range(4, 28):
            # Neck scoop
            if y < 9 and 12 <= x <= 19:
                continue
            # Under-arm cutouts
            if y >= 16 and (x < 8 or x > 23):
                continue
            # Rounded shoulders
            if y == 6 and (x < 6 or x > 25):
                continue
            if y == 7 and (x < 5 or x > 26):
                continue
            # Tapered waist
            if y >= 23 and (x < 9 + (y - 23) or x > 22 - (y - 23)):
                continue
            u = (x - 4) / 23.0
            v = (y - 6) / 21.0
            base_r = C if s.archetype == "robe" else P
            cv.p(x, y, _icon_shade(u, v, base_r))

    # Shoulder pauldron rims
    cv.hline(5, 11, 7, T[4]); cv.hline(20, 26, 7, T[4])
    cv.hline(4, 9, 14, T[3]); cv.hline(22, 27, 14, T[3])
    # Neck gorget trim
    cv.hline(11, 20, 9, T[4]); cv.hline(10, 21, 10, T[2])
    # Waist belt & buckle
    cv.hline(9, 22, 21, T[2]); cv.hline(9, 22, 22, T[1])
    cv.rect(14, 20, 4, 4, T[4]); cv.rect(15, 21, 2, 2, A[4])
    # Vertical ridge
    cv.vline(15, 10, 20, T[3]); cv.vline(16, 10, 20, T[4])

    # Archetype chest centerpiece & silhouette extras!
    if s.archetype in ("winged", "mithril"):
        # Radiant sweeping azure/silver feathered wings behind shoulders!
        for side in (-1, 1):
            bx = 4 if side == -1 else 27
            for wy in range(3, 15):
                span = 3 if wy < 8 else max(1, 3 - (wy - 8) // 2)
                for dx in range(span):
                    xx = bx + side * (dx + 1)
                    if 0 <= xx < 32:
                        col = A[4] if (dx == span - 1 or wy % 3 == 0) else P[4]
                        cv.p(xx, wy, col)
        cv.rect(14, 12, 4, 4, A[3]); cv.rect(15, 13, 2, 2, (255, 255, 255, 255))
        cv.p(12, 12, T[4]); cv.p(19, 12, T[4]); cv.p(13, 16, A[4]); cv.p(18, 16, A[4])
    elif s.archetype == "runic":
        cv.rect(14, 12, 4, 4, A[4]); cv.rect(15, 13, 2, 2, acc2)
        cv.p(11, 12, A[3]); cv.p(20, 12, acc2); cv.p(11, 17, acc2); cv.p(20, 17, A[3])
        cv.p(6, 10, A[4]); cv.p(25, 10, acc2)
    elif s.archetype == "volcanic":
        # Molten chest core & glowing lava veins
        cv.rect(14, 12, 4, 4, A[4]); cv.rect(15, 13, 2, 2, acc2)
        for p in [(12, 13), (11, 14), (10, 16), (19, 13), (20, 15), (21, 17), (13, 17), (18, 17)]:
            cv.p(p[0], p[1], A[3])
        # Spiked horned pauldrons!
        for side in (-1, 1):
            bx = 5 if side == -1 else 26
            cv.rect(bx + side, 4, 2, 3, T[4]); cv.p(bx + side * 2, 3, A[4])
    elif s.archetype == "shadow":
        # Wide royal hooded mantle + sweeping shadow cloak shoulders + glowing amethyst clasp
        for wy in range(8, 22):
            for wx in (2, 3, 28, 29):
                if wy < 19:
                    cv.p(wx, wy, C[2] if wy < 14 else C[1])
            cv.p(2, wy, T[3] if wy % 2 == 0 else T[2])
            cv.p(29, wy, T[2])
        cv.hline(8, 23, 9, C[3]); cv.hline(7, 24, 10, T[3])
        cv.rect(14, 11, 4, 4, T[4]); cv.rect(15, 12, 2, 2, A[4])
        cv.vline(15, 15, 25, T[3]); cv.vline(16, 15, 25, A[3])
        cv.p(11, 14, acc2); cv.p(20, 14, acc2)
    elif s.archetype == "vampire":
        # High flared crimson collar + ruby heart brooch
        cv.rect(8, 3, 3, 4, T[3]); cv.rect(21, 3, 3, 4, T[3])
        cv.rect(14, 12, 4, 4, A[4]); cv.rect(15, 13, 2, 2, (255, 220, 220, 255))
    elif s.archetype == "robe":
        # Gold vertical stole + arcane stars
        cv.vline(14, 9, 25, T[3]); cv.vline(17, 9, 25, T[4])
        cv.rect(15, 12, 2, 2, A[4]); cv.rect(15, 17, 2, 2, acc2)
    elif s.archetype == "bard":
        # Ornate diagonal sash + gilded note emblem
        for i in range(11):
            cv.p(10 + i, 10 + i, T[4]); cv.p(11 + i, 10 + i, T[2])
        cv.rect(14, 12, 3, 3, A[4])
    elif s.archetype == "ranger":
        # Leaf shoulder cloak + leather strap
        cv.hline(6, 25, 10, P[4]); cv.hline(6, 25, 11, P[3])
        for i in range(10):
            cv.p(10 + i, 11 + i, T[3])
        cv.rect(14, 14, 3, 3, A[4])
    else:
        if s.tier >= 2:
            cv.rect(14, 12, 4, 4, A[4]); cv.rect(15, 13, 2, 2, T[4])
        if s.set_id == "aco":
            cv.p(7, 9, T[4]); cv.p(24, 9, T[4]); cv.p(11, 18, T[4]); cv.p(20, 18, T[4])

    _add_outline(cv, P[0])
    return cv.img


def _draw_icon_leggings(s: ArmorSpec) -> Image.Image:
    cv = Canvas(32, 32)
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    acc2 = _acc2(s)
    base_r = C if s.archetype == "robe" else P

    # Waistband (x=8..23, y=5..11) + two legs (8..14 & 17..23, y=12..26)
    for y in range(5, 27):
        for x in range(8, 24):
            if y >= 13 and 15 <= x <= 16:
                continue
            if y >= 25 and x in (8, 23):
                continue
            u = (x - 8) / 15.0
            v = (y - 5) / 22.0
            cv.p(x, y, _icon_shade(u, v, base_r))

    # Belt + buckle + center hanging tasset
    cv.hline(8, 23, 6, T[3]); cv.hline(8, 23, 7, T[2]); cv.hline(8, 23, 8, T[1])
    cv.rect(14, 5, 4, 5, T[4]); cv.rect(15, 6, 2, 2, A[4])
    # Knee-cops
    for lx in (9, 18):
        cv.rect(lx, 17, 5, 4, T[3])
        cv.rect(lx + 1, 18, 3, 2, A[4] if s.tier >= 2 else P[4])
        cv.hline(lx - 1, lx + 5, 25, T[2])
    if s.accent2 and s.tier == 3:
        cv.p(19, 18, acc2)
    _add_outline(cv, P[0])
    return cv.img


def _draw_icon_boots(s: ArmorSpec) -> Image.Image:
    cv = Canvas(32, 32)
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    acc2 = _acc2(s)

    # Pair of angled RPG boots (left x=4..14, right x=17..27)
    for (bx, flip) in ((4, 0), (17, 1)):
        for y in range(10, 26):
            for x in range(bx, bx + 11):
                lx = x - bx
                if flip:
                    lx = 10 - lx
                # Boot shaft (lx 3..10, y=10..20) + foot toe extending left (lx 0..10, y=20..25)
                if y < 19 and lx < 4:
                    continue
                if y == 19 and lx < 2:
                    continue
                if y == 25 and lx in (0, 10):
                    continue
                u = lx / 10.0
                v = (y - 10) / 15.0
                cv.p(x, y, _icon_shade(u, v, P))
        # Top cuff trim
        c_x0 = bx + (0 if flip else 4)
        cv.hline(c_x0, c_x0 + 6, 10, T[4]); cv.hline(c_x0, c_x0 + 6, 11, T[2])
        cv.hline(c_x0, c_x0 + 6, 12, A[4] if s.tier >= 2 else T[3])
        # Reinforced sole
        cv.hline(bx + 1, bx + 9, 24, T[1]); cv.hline(bx + 1, bx + 9, 25, P[0])
        # Ankle gem / winglet
        gx = bx + (2 if flip else 8)
        cv.p(gx, 16, acc2 if (flip and s.accent2) else A[4])
        if s.archetype in ("mithril", "winged"):
            wx = bx + (0 if not flip else 10)
            cv.p(wx, 12, A[4]); cv.p(wx, 13, P[4]); cv.p(wx, 14, A[3])

    _add_outline(cv, P[0])
    return cv.img


def generate_item_icon(s: ArmorSpec, slot: str) -> Image.Image:
    if slot == "helmet":
        return _draw_icon_helmet(s)
    if slot == "chestplate":
        return _draw_icon_chestplate(s)
    if slot == "leggings":
        return _draw_icon_leggings(s)
    return _draw_icon_boots(s)


# ==============================================================================
# WORN ARMOR 2D FRONT/BACK MANNEQUIN RENDERER (for Contact Sheet Showcase)
# ==============================================================================

def _paste_region(dst: Image.Image, src: Image.Image, sx: int, sy: int, sw: int, sh: int,
                  dx: int, dy: int, mirror: bool = False) -> None:
    crop = src.crop((sx, sy, sx + sw, sy + sh))
    if mirror:
        crop = crop.transpose(Image.FLIP_LEFT_RIGHT)
    dst.alpha_composite(crop, (dx, dy))


def render_worn_preview(humanoid: Image.Image, leggings: Image.Image,
                        back: bool = False, scale: int = 4) -> Image.Image:
    """Compose a 16×32 Minecraft player wearing the exact UV regions from both PNGs."""
    # Canvas 20×34 so hat overlay slightly overhangs
    img = Image.new("RGBA", (20, 34), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Subtle neutral dark mannequin silhouette behind transparent visor/neck/hand cutouts
    skin = (182, 146, 122, 255)
    hair = (58, 44, 38, 255)
    under = (44, 48, 58, 255)
    # Head
    d.rectangle([6, 1, 13, 8], fill=hair if back else skin)
    if not back:
        d.rectangle([7, 4, 8, 5], fill=(38, 52, 84, 255))  # left eye
        d.rectangle([11, 4, 12, 5], fill=(38, 52, 84, 255))  # right eye
    # Body
    d.rectangle([6, 9, 13, 20], fill=under)
    # Arms
    d.rectangle([2, 9, 5, 20], fill=skin)
    d.rectangle([14, 9, 17, 20], fill=skin)
    # Legs
    d.rectangle([6, 21, 9, 32], fill=under)
    d.rectangle([10, 21, 13, 32], fill=under)

    if not back:
        # Inner leggings layer
        _paste_region(img, leggings, 20, 20, 8, 12, 6, 9)               # torso/waist
        _paste_region(img, leggings, 4, 20, 4, 12, 6, 21)               # right leg (viewer left)
        _paste_region(img, leggings, 4, 20, 4, 12, 10, 21, mirror=True) # left leg (viewer right)
        # Outer humanoid layer
        _paste_region(img, humanoid, 20, 20, 8, 12, 6, 9)               # chestplate
        _paste_region(img, humanoid, 44, 20, 4, 12, 2, 9)               # right arm
        _paste_region(img, humanoid, 44, 20, 4, 12, 14, 9, mirror=True) # left arm
        _paste_region(img, humanoid, 4, 20, 4, 12, 6, 21)               # right boot
        _paste_region(img, humanoid, 4, 20, 4, 12, 10, 21, mirror=True) # left boot
        _paste_region(img, humanoid, 8, 8, 8, 8, 6, 1)                  # helmet front
        _paste_region(img, humanoid, 40, 8, 8, 8, 6, 0)                 # hat overlay front (slightly raised)
    else:
        _paste_region(img, leggings, 32, 20, 8, 12, 6, 9)
        _paste_region(img, leggings, 12, 20, 4, 12, 6, 21, mirror=True)
        _paste_region(img, leggings, 12, 20, 4, 12, 10, 21)
        _paste_region(img, humanoid, 32, 20, 8, 12, 6, 9)
        _paste_region(img, humanoid, 52, 20, 4, 12, 2, 9, mirror=True)
        _paste_region(img, humanoid, 52, 20, 4, 12, 14, 9)
        _paste_region(img, humanoid, 12, 20, 4, 12, 6, 21, mirror=True)
        _paste_region(img, humanoid, 12, 20, 4, 12, 10, 21)
        _paste_region(img, humanoid, 24, 8, 8, 8, 6, 1)
        _paste_region(img, humanoid, 56, 8, 8, 8, 6, 0)

    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)


def _draw_vanilla_diamond_ref(scale: int = 4) -> Image.Image:
    """Quick reference silhouette mimicking vanilla MC Diamond armor for comparison."""
    d_prim = ramp("#16474d", "#2c8d91", "#48c9c7", "#8cf5ee", "#d9fffc")
    ref = ArmorSpec(
        set_id="_vanilla_diamond", display_name="Vanilla Diamond",
        archetype="plate", tier=1,
        primary=d_prim, trim=d_prim, accent=d_prim, cloth=d_prim,
        visor_glow=False, boot_height=5, head_style="helm", back_style="plate",
        item_map={},
    )
    hum = generate_humanoid_png(ref)
    leg = generate_leggings_png(ref)
    return render_worn_preview(hum, leg, back=False, scale=scale)


def _load_font(size: int) -> ImageFont.ImageFont:
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def build_showcase(specs_by_id: Dict[str, ArmorSpec],
                   hum_by_id: Dict[str, Image.Image],
                   leg_by_id: Dict[str, Image.Image],
                   icons_by_item: Dict[str, Image.Image]) -> Path:
    SHOWCASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    W, H = 1760, 1180
    bg = Image.new("RGBA", (W, H), (14, 16, 26, 255))
    draw = ImageDraw.Draw(bg)

    # Subtle radial-like gradient band header
    for y in range(86):
        t = y / 86.0
        col = (int(28 - 10 * t), int(34 - 14 * t), int(62 - 28 * t), 255)
        draw.line([(0, y), (W, y)], fill=col)
    draw.line([(0, 86), (W, 86)], fill=(96, 130, 210, 255), width=2)

    f_title = _load_font(28)
    f_sub = _load_font(15)
    f_sec = _load_font(17)
    f_lbl = _load_font(13)
    f_sm = _load_font(11)

    draw.text((28, 18), "AETHERIA RPG v4.1 — 31 Conjuntos de Armaduras Customizadas (MC 1.21.4)", fill=(245, 248, 255), font=f_title)
    draw.text((28, 56), "EquipmentAsset JSON + Camadas 64x32 (humanoid & humanoid_leggings + Hat Overlay 3D) + 111 Ícones HD 32x32", fill=(168, 200, 245), font=f_sub)

    def draw_card(x: int, y: int, cw: int, ch: int, sid: str, title_override: Optional[str] = None,
                  border_col: RGBA = (68, 78, 112, 255)) -> None:
        s = specs_by_id[sid]
        draw.rounded_rectangle([x, y, x + cw, y + ch], radius=10, fill=(24, 27, 42, 255), outline=border_col, width=2)
        title = title_override or s.display_name
        draw.text((x + 12, y + 8), title, fill=(242, 246, 255), font=f_lbl)
        draw.text((x + 12, y + 25), f"id: {sid}", fill=(138, 162, 200), font=f_sm)

        front = render_worn_preview(hum_by_id[sid], leg_by_id[sid], back=False, scale=4)
        back = render_worn_preview(hum_by_id[sid], leg_by_id[sid], back=True, scale=4)
        bg.alpha_composite(front, (x + 12, y + 48))
        bg.alpha_composite(back, (x + 104, y + 48))
        draw.text((x + 32, y + 188), "Frente", fill=(150, 165, 195), font=f_sm)
        draw.text((x + 128, y + 188), "Costas", fill=(150, 165, 195), font=f_sm)

        # Icons strip underneath
        ix = x + 16
        iy = y + 210
        for slot in ("helmet", "chestplate", "leggings", "boots"):
            if slot in s.item_map:
                ic = icons_by_item[s.item_map[slot]].resize((36, 36), Image.NEAREST)
                draw.rounded_rectangle([ix - 2, iy - 2, ix + 38, iy + 38], radius=5, fill=(16, 18, 28, 255), outline=(56, 64, 92, 255))
                bg.alpha_composite(ic, (ix, iy))
                ix += 44

    # ROW 1 — 7 STANDALONE SETS
    draw.text((28, 102), "1. CONJUNTOS AVULSOS (7 SETS — Mithril agora é Prata-Platina com Runas Ciano!)", fill=(255, 224, 130), font=f_sec)
    standalone = ["aco", "mithril", "runica", "adamantita", "aether_wings", "abismo", "manto_sombrio"]
    cw, ch = 228, 260
    gap = 16
    for i, sid in enumerate(standalone):
        bcol = (90, 235, 255, 255) if sid == "mithril" else (68, 78, 112, 255)
        draw_card(28 + i * (cw + gap), 130, cw, ch, sid, border_col=bcol)

    # ROW 2 — ALL 8 TIER-3 CLASS ARMORS
    draw.text((28, 412), "2. ARMADURAS DE CLASSE — TIER 3 MÍTICO (8 CLASSES)", fill=(255, 224, 130), font=f_sec)
    t3_classes = ["guerreiro_3", "bruxo_3", "mago_3", "paladino_3", "vampiro_3", "bardo_3", "arqueiro_3", "assassino_3"]
    cw2, ch2 = 200, 260
    gap2 = 14
    for i, sid in enumerate(t3_classes):
        draw_card(28 + i * (cw2 + gap2), 440, cw2, ch2, sid)

    # ROW 3 — MITHRIL vs VANILLA DIAMOND + TIER 1->2->3 PROGRESSIONS
    draw.text((28, 728), "3. CORREÇÃO CRÍTICA: VANILLA DIAMOND vs NOVO MITHRIL  |  PROGRESSÃO TIER 1 → 2 → 3", fill=(130, 235, 255), font=f_sec)

    # Comparison card
    cx, cy = 28, 758
    draw.rounded_rectangle([cx, cy, cx + 380, cy + 380], radius=12, fill=(22, 24, 38, 255), outline=(105, 225, 255, 255), width=2)
    draw.text((cx + 16, cy + 14), "ANTES: Vanilla Diamond", fill=(255, 135, 135), font=f_sm)
    draw.text((cx + 214, cy + 14), "DEPOIS: Novo Mithril", fill=(125, 250, 255), font=f_sm)
    van = _draw_vanilla_diamond_ref(scale=6)
    new_m = render_worn_preview(hum_by_id["mithril"], leg_by_id["mithril"], back=False, scale=6)
    bg.alpha_composite(van, (cx + 26, cy + 44))
    bg.alpha_composite(new_m, (cx + 216, cy + 44))
    draw.text((cx + 174, cy + 135), "➜", fill=(255, 220, 110), font=f_title)
    # Mithril icons at bottom of comparison card
    ix = cx + 64
    for slot in ("helmet", "chestplate", "boots"):
        ic = icons_by_item[specs_by_id["mithril"].item_map[slot]].resize((56, 56), Image.NEAREST)
        draw.rounded_rectangle([ix - 4, cy + 280, ix + 60, cy + 344], radius=6, fill=(14, 18, 28, 255), outline=(88, 210, 240, 255))
        bg.alpha_composite(ic, (ix, cy + 284))
        ix += 96
    draw.text((cx + 42, cy + 352), "Prata-platina + asas + runas ciano + ouro!", fill=(205, 228, 245), font=f_sm)

    # Progressions: guerreiro, mago, paladino, assassino (T1 -> T2 -> T3)
    progs = [
        ("guerreiro", "Guerreiro (T1 → T2 → T3)"),
        ("mago", "Mago (T1 → T2 → T3)"),
        ("paladino", "Paladino (T1 → T2 → T3)"),
        ("assassino", "Assassino (T1 → T2 → T3)"),
    ]
    px0 = 434
    pw, ph = 310, 182
    pgx, pgy = 22, 16
    for idx, (slug, label) in enumerate(progs):
        gx = px0 + (idx % 2) * (pw + pgx)
        gy = 758 + (idx // 2) * (ph + pgy)
        draw.rounded_rectangle([gx, gy, gx + pw, gy + ph], radius=10, fill=(22, 26, 40, 255), outline=(72, 84, 120, 255), width=2)
        draw.text((gx + 14, gy + 10), label, fill=(242, 246, 255), font=f_lbl)
        for t in (1, 2, 3):
            sid = f"{slug}_{t}"
            pv = render_worn_preview(hum_by_id[sid], leg_by_id[sid], back=False, scale=3)
            ox = gx + 18 + (t - 1) * 96
            bg.alpha_composite(pv, (ox, gy + 36))
            draw.text((ox + 16, gy + 144), f"Tier {t}", fill=(180, 200, 230), font=f_sm)
            # Tiny helmet icon badge
            ic = icons_by_item[specs_by_id[sid].item_map["helmet"]].resize((22, 22), Image.NEAREST)
            bg.alpha_composite(ic, (ox + 54, gy + 140))

    # Summary strip on bottom-right
    sx, sy = 1098, 758
    sw, sh = 634, 380
    draw.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=12, fill=(20, 24, 36, 255), outline=(92, 118, 178, 255), width=2)
    draw.text((sx + 20, sy + 14), "COBERTURA COMPLETA (31 CONJUNTOS / 111 PEÇAS)", fill=(255, 224, 130), font=f_sec)
    lines = [
        "• 7 Avulsos: aco, mithril, runica, adamantita,",
        "  aether_wings, abismo, manto_sombrio",
        "• 24 de Classe (8 classes × 3 tiers):",
        "  guerreiro, bruxo, mago, paladino, vampiro,",
        "  bardo, arqueiro, assassino (evolução T1 → T3)",
        "• 31 EquipmentAsset JSONs + 62 PNGs 64×32",
        "  (humanoid/ & humanoid_leggings/ + Hat Overlay 3D)",
        "• 111 ícones HD 32×32 com a paleta de cada armadura.",
    ]
    yy = sy + 48
    for ln in lines:
        draw.text((sx + 20, yy), ln, fill=(214, 226, 248), font=f_lbl)
        yy += 21

    # Clean non-overlapping showcase strip of back wing/cape silhouettes
    draw.line([(sx + 20, sy + 232), (sx + sw - 20, sy + 232)], fill=(58, 72, 110, 255), width=1)
    draw.text((sx + 20, sy + 242), "Costas com asas, espinhas rúnicas e capas (3D overlay):", fill=(140, 225, 255), font=f_lbl)
    bx = sx + 22
    for sid in ("aether_wings", "mithril", "paladino_3", "adamantita", "abismo", "runica"):
        back_pv = render_worn_preview(hum_by_id[sid], leg_by_id[sid], back=True, scale=3)
        bg.alpha_composite(back_pv, (bx, sy + 264))
        draw.text((bx + 6, sy + 362), sid[:10], fill=(165, 185, 220), font=f_sm)
        bx += 98

    bg.save(SHOWCASE_PATH)
    return SHOWCASE_PATH


# ==============================================================================
# MAIN
# ==============================================================================

def main() -> int:
    for d in (EQUIP_JSON_DIR, HUMANOID_DIR, LEGGINGS_DIR, ITEM_TEX_DIR):
        d.mkdir(parents=True, exist_ok=True)

    specs = build_specs()
    specs_by_id = {s.set_id: s for s in specs}
    hum_by_id: Dict[str, Image.Image] = {}
    leg_by_id: Dict[str, Image.Image] = {}
    icons_by_item: Dict[str, Image.Image] = {}

    json_count = 0
    hum_count = 0
    leg_count = 0
    icon_count = 0

    for s in specs:
        # 1) EquipmentAsset JSON (MC 1.21.4 exact schema)
        eq_json = {
            "layers": {
                "humanoid": [{"texture": f"aetheria:{s.set_id}"}],
                "humanoid_leggings": [{"texture": f"aetheria:{s.set_id}"}],
            }
        }
        eq_path = EQUIP_JSON_DIR / f"{s.set_id}.json"
        eq_path.write_text(json.dumps(eq_json, indent=2) + "\n", encoding="utf-8")
        json_count += 1

        # 2) Worn armor 64×32 PNGs
        hum = generate_humanoid_png(s)
        leg = generate_leggings_png(s)
        hum.save(HUMANOID_DIR / f"{s.set_id}.png")
        leg.save(LEGGINGS_DIR / f"{s.set_id}.png")
        hum_by_id[s.set_id] = hum
        leg_by_id[s.set_id] = leg
        hum_count += 1
        leg_count += 1

        # 3) Matching HD 32×32 item icons
        for slot, stem in s.item_map.items():
            ic = generate_item_icon(s, slot)
            ic.save(ITEM_TEX_DIR / f"{stem}.png")
            icons_by_item[stem] = ic
            icon_count += 1

    showcase = build_showcase(specs_by_id, hum_by_id, leg_by_id, icons_by_item)

    # Self-validation
    errors: List[str] = []
    for s in specs:
        jp = EQUIP_JSON_DIR / f"{s.set_id}.json"
        data = json.loads(jp.read_text(encoding="utf-8"))
        assert data["layers"]["humanoid"][0]["texture"] == f"aetheria:{s.set_id}"
        assert data["layers"]["humanoid_leggings"][0]["texture"] == f"aetheria:{s.set_id}"
        for kind, folder in (("humanoid", HUMANOID_DIR), ("leggings", LEGGINGS_DIR)):
            p = folder / f"{s.set_id}.png"
            im = Image.open(p)
            if im.size != (64, 32) or im.mode != "RGBA":
                errors.append(f"{kind}/{s.set_id}.png invalid: {im.size} {im.mode}")
            if im.getbbox() is None:
                errors.append(f"{kind}/{s.set_id}.png is empty")
        for slot, stem in s.item_map.items():
            p = ITEM_TEX_DIR / f"{stem}.png"
            im = Image.open(p)
            if im.size != (32, 32) or im.mode != "RGBA":
                errors.append(f"item/{stem}.png invalid: {im.size} {im.mode}")
            if im.getbbox() is None:
                errors.append(f"item/{stem}.png is empty")

    if errors:
        print("VALIDATION FAILED:", *errors, sep="\n  ")
        return 1

    print(
        f"OK | sets={len(specs)} | equipment_json={json_count} | "
        f"humanoid_64x32={hum_count} | leggings_64x32={leg_count} | "
        f"icons_32x32={icon_count} | showcase={showcase}"
    )
    print("SET_IDS:", ", ".join(s.set_id for s in specs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
