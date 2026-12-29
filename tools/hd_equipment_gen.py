#!/usr/bin/env python3
"""Ultra-HD RPG Equipment, Item, Armor & Block Texture Generator for Aetheria RPG v4.3.

Upgrades ALL Java Fabric 1.21.4 textures inside:
  - assets/aetheria/textures/item/*.png                         (182 × 64×64 RGBA HD)
  - assets/aetheria/textures/entity/equipment/humanoid/*.png     (31  × 256×128 RGBA HD)
  - assets/aetheria/textures/entity/equipment/humanoid_leggings/*.png (31 × 256×128 RGBA HD)
  - assets/aetheria/textures/block/*.png                         (14  × 32×32 RGBA HD)

Features:
  - Native 64×64 procedural pixel-art for all 182 items (weapons, staves, bows, lutes,
    armor pieces, ingots, raw ores, gems, runes, scrolls, tomes, compasses, amulets,
    totems, quick-cast emblems) with multi-stop metallic/crystalline ramps and T1→T3 escalation.
  - ALL 24 melee weapons (+ 18 handheld staves/bows/lutes/hammer) oriented strictly along
    the classic bottom-left → top-right 45° diagonal for minecraft:item/handheld.
  - ALL 31 worn 3D armor sets upgraded from exact vanilla 64×32 UV layouts to 256×128 (4× HD)
    with edge-aware bevels, corner rounding, brushed plate sheen, chainmail joints, rivets,
    leather stitching, feather barbs, filigree trim, and glowing sub-pixel rune inlays.
  - ALL 6 legacy 16×16 blocks upgraded to tileable 32×32 HD (making 14/14 blocks 32×32).
  - Sodium 0.6.13 mipmap-clean: EVERY pixel with alpha == 0 is forced strictly to (0, 0, 0, 0).

Does NOT modify Java sources, JSON files, entity textures, or Bedrock packs.
"""

from __future__ import annotations

import math
import os
import random
import sys
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import java_armor_assets_gen as armor_defs  # noqa: E402

ASSETS = ROOT / "java-fabric" / "src" / "main" / "resources" / "assets" / "aetheria"
ITEM_DIR = ASSETS / "textures" / "item"
HUMANOID_DIR = ASSETS / "textures" / "entity" / "equipment" / "humanoid"
LEGGINGS_DIR = ASSETS / "textures" / "entity" / "equipment" / "humanoid_leggings"
BACKPACK_ENTITY_DIR = ASSETS / "textures" / "entity" / "backpack"
BLOCK_DIR = ASSETS / "textures" / "block"

SOPH_BACKPACKS_ZIP = Path(
    "/home/ingrid-cavalcante/.gemini/antigravity/brain/"
    "22186f4b-468b-48e4-9ea5-f230450064e2/.user_uploaded/"
    "media_1798392556529_a86ec6c7.zip"
)

DEFAULT_SHOWCASE = Path(
    "/home/ingrid-cavalcante/.gemini/antigravity/brain/"
    "001c4e06-b9be-48ff-9ea5-f230450064e2/weapons_axes_backpacks_v44.png"
)

BACKPACK_TIERS = ("leather", "iron", "gold", "diamond", "netherite")
BACKPACK_UPGRADES = ("magnet_upgrade", "feeding_upgrade", "crafting_upgrade")
NEW_AXE_IDS = ("aco_axe", "mithril_axe", "adamantita_axe", "ignis_battleaxe")
ALL_AXE_IDS = (
    "guerreiro_1_arma",
    "guerreiro_2_arma",
    "guerreiro_3_arma",
    "machado_do_guerreiro",
    *NEW_AXE_IDS,
)
ALL_HAMMER_IDS = (
    "paladino_1_arma",
    "paladino_2_arma",
    "paladino_3_arma",
    "martelo_do_paladino",
    "runic_hammer",
)
ALL_SWORD_IDS = (
    "aco_sword",
    "mithril_sword",
    "adamantita_sword",
    "ignis_greatsword",
    "celestial_blade",
    "runeblade",
    "lamina_do_abismo",
)
ALL_DAGGER_IDS = (
    "adaga_do_assassino",
    "punhal_carmesim",
    "assassino_1_arma",
    "assassino_2_arma",
    "assassino_3_arma",
    "vampiro_1_arma",
    "vampiro_2_arma",
    "vampiro_3_arma",
)
ALL_FULL_SIZE_MELEE_IDS = (*ALL_SWORD_IDS, *ALL_DAGGER_IDS, "aether_lance", *ALL_AXE_IDS, *ALL_HAMMER_IDS)
EXTRA_ITEM_IDS = (
    *NEW_AXE_IDS,
    *(f"backpack_{t}" for t in BACKPACK_TIERS),
    *(f"backpack_{u}" for u in BACKPACK_UPGRADES),
)

RGBA = Tuple[int, int, int, int]
Ramp = Tuple[RGBA, RGBA, RGBA, RGBA, RGBA]  # outline, shadow, base, hi, spec


# ==============================================================================
# COLOR & ALPHA HELPERS
# ==============================================================================

def hx(s: str, a: int = 255) -> RGBA:
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


def ramp(outline: str, shadow: str, base: str, hi: str, spec: str) -> Ramp:
    return (hx(outline), hx(shadow), hx(base), hx(hi), hx(spec))


def clamp8(v: float) -> int:
    return 0 if v <= 0 else (255 if v >= 255 else int(round(v)))


def mix(c1: RGBA, c2: RGBA, t: float) -> RGBA:
    t = 0.0 if t <= 0.0 else (1.0 if t >= 1.0 else t)
    return (
        clamp8(c1[0] + (c2[0] - c1[0]) * t),
        clamp8(c1[1] + (c2[1] - c1[1]) * t),
        clamp8(c1[2] + (c2[2] - c1[2]) * t),
        clamp8(c1[3] + (c2[3] - c1[3]) * t),
    )


def shade(c: RGBA, factor: float) -> RGBA:
    if c[3] == 0:
        return (0, 0, 0, 0)
    return (clamp8(c[0] * factor), clamp8(c[1] * factor), clamp8(c[2] * factor), c[3])


def shift_col(c: RGBA, dr: int, dg: int, db: int) -> RGBA:
    if c[3] == 0:
        return (0, 0, 0, 0)
    return (clamp8(c[0] + dr), clamp8(c[1] + dg), clamp8(c[2] + db), c[3])


def lum(c: RGBA) -> float:
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def dist_rgb(a: RGBA, b: RGBA) -> float:
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def sample_ramp(r: Ramp, t: float) -> RGBA:
    """Smoothly sample 5-stop ramp (0.0=outline .. 1.0=specular)."""
    t = max(0.0, min(1.0, t)) * 4.0
    i = min(3, int(t))
    return mix(r[i], r[i + 1], t - i)


def clean_alpha(img: Image.Image) -> Image.Image:
    """Sodium 0.6.13 mipmap hygiene: force alpha==0 pixels to exact (0,0,0,0)."""
    out = img.convert("RGBA")
    px = out.load()
    w, h = out.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                if r or g or b:
                    px[x, y] = (0, 0, 0, 0)
            elif a < 16:
                px[x, y] = (0, 0, 0, 0)
            elif a < 255:
                # Snap translucent edge specks on pixel-art sprites to crisp opaque
                # only when strong, else keep clean premultiplied-safe alpha.
                if a >= 200:
                    px[x, y] = (r, g, b, 255)
    return out


# ==============================================================================
# 64×64 DRAWING CANVAS
# ==============================================================================

class HDCanvas:
    def __init__(self, w: int = 64, h: int = 64):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def p(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 0:
                self.px[x, y] = (0, 0, 0, 0)
            elif c[3] >= 255:
                self.px[x, y] = c
            else:
                # Alpha-over blend
                br, bg, bb, ba = self.px[x, y]
                sa = c[3] / 255.0
                da = ba / 255.0
                oa = sa + da * (1.0 - sa)
                if oa <= 0:
                    self.px[x, y] = (0, 0, 0, 0)
                else:
                    nr = clamp8((c[0] * sa + br * da * (1.0 - sa)) / oa)
                    ng = clamp8((c[1] * sa + bg * da * (1.0 - sa)) / oa)
                    nb = clamp8((c[2] * sa + bb * da * (1.0 - sa)) / oa)
                    self.px[x, y] = (nr, ng, nb, clamp8(oa * 255.0))

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def disc(self, cx: float, cy: float, rx: float, ry: Optional[float] = None, c: RGBA = (255, 255, 255, 255)) -> None:
        ry = rx if ry is None else ry
        for y in range(max(0, int(cy - ry - 1)), min(self.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(self.w, int(cx + rx + 2))):
                nx = (x - cx) / max(0.01, rx)
                ny = (y - cy) / max(0.01, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.p(x, y, c)

    def line(self, x0: float, y0: float, x1: float, y1: float, c: RGBA, width: float = 1.0) -> None:
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        half = width * 0.5
        for i in range(steps + 1):
            t = i / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            if width <= 1.2:
                self.p(int(round(x)), int(round(y)), c)
            else:
                self.disc(x, y, half, half, c)

    def poly(self, pts: Sequence[Tuple[float, float]], fill_fn) -> None:
        """Scanline fill polygon with per-pixel color callback fill_fn(x, y)."""
        xs = [pt[0] for pt in pts]
        ys = [pt[1] for pt in pts]
        x0 = max(0, int(math.floor(min(xs))))
        x1 = min(self.w - 1, int(math.ceil(max(xs))))
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y0, y1 + 1):
            py = y + 0.5
            for x in range(x0, x1 + 1):
                px = x + 0.5
                inside = False
                j = n - 1
                for i in range(n):
                    xi, yi = pts[i]
                    xj, yj = pts[j]
                    if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
                        inside = not inside
                    j = i
                if inside:
                    c = fill_fn(x, y)
                    if c is not None:
                        self.p(x, y, c)

    def glow_halo(self, cx: float, cy: float, radius: float, color: RGBA, max_alpha: int = 110) -> None:
        """Store soft radial bloom behind opaque pixels when finalized cleanly."""
        if not hasattr(self, "_glow_img"):
            self._glow_img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
            self._glow_px = self._glow_img.load()
        for y in range(max(0, int(cy - radius)), min(self.h, int(cy + radius + 1))):
            for x in range(max(0, int(cx - radius)), min(self.w, int(cx + radius + 1))):
                d = math.hypot(x - cx, y - cy)
                if d <= radius:
                    falloff = (1.0 - d / radius) ** 2.2
                    a = int(max_alpha * falloff)
                    if a >= 20:
                        br, bg, bb, ba = self._glow_px[x, y]
                        sa = a / 255.0
                        da = ba / 255.0
                        oa = sa + da * (1.0 - sa)
                        if oa > 0:
                            nr = clamp8((color[0] * sa + br * da * (1.0 - sa)) / oa)
                            ng = clamp8((color[1] * sa + bg * da * (1.0 - sa)) / oa)
                            nb = clamp8((color[2] * sa + bb * da * (1.0 - sa)) / oa)
                            self._glow_px[x, y] = (nr, ng, nb, clamp8(oa * 255.0))

    def outline(self, color: RGBA, threshold: int = 128, cardinal_only: bool = True) -> None:
        """Add crisp 1px dark tinted outline around opaque pixels."""
        src = [[self.px[x, y] for x in range(self.w)] for y in range(self.h)]
        offsets = ((1, 0), (-1, 0), (0, 1), (0, -1))
        if not cardinal_only:
            offsets = offsets + ((1, 1), (1, -1), (-1, 1), (-1, -1))
        for y in range(self.h):
            for x in range(self.w):
                if src[y][x][3] >= threshold:
                    continue
                hit = False
                for dx, dy in offsets:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.w and 0 <= ny < self.h and src[ny][nx][3] >= threshold:
                        hit = True
                        break
                if hit:
                    self.px[x, y] = color

    def mirror_x_copy(self, cx: float = 31.5) -> None:
        for y in range(self.h):
            for x in range(self.w):
                if self.px[x, y][3] == 0:
                    mx = int(round(2 * cx - x))
                    if 0 <= mx < self.w and self.px[mx, y][3] > 0:
                        self.px[x, y] = self.px[mx, y]

    def finalize(self, outline_color: Optional[RGBA] = None, keep_glow: bool = False) -> Image.Image:
        if outline_color is not None:
            self.outline(outline_color, threshold=180)
        if hasattr(self, "_glow_img") and keep_glow:
            out = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
            out.alpha_composite(self._glow_img)
            out.alpha_composite(self.img)
            px = out.load()
            for y in range(self.h):
                for x in range(self.w):
                    r, g, b, a = px[x, y]
                    if a < 18:
                        px[x, y] = (0, 0, 0, 0)
            return out
        return clean_alpha(self.img)


# ==============================================================================
# MATERIAL PALETTES (Consistent with existing blocks, ingots & ArmorSpecs)
# ==============================================================================

WOOD = ramp("#1a1008", "#3d2512", "#694121", "#966136", "#c48a57")
DARK_WOOD = ramp("#120a07", "#26160f", "#3d2418", "#5c3927", "#7d523c")
LEATHER = ramp("#1a0f08", "#3b2314", "#5e3820", "#875434", "#b57850")
GOLD = ramp("#3b2606", "#87590e", "#d49820", "#fae06c", "#fff8cf")
SILVER = ramp("#2b323d", "#6e798a", "#b8c4d4", "#e3ecf5", "#ffffff")
PLATINUM = ramp("#262f3d", "#728096", "#c2cedc", "#ebf1f8", "#ffffff")
STEEL = ramp("#1a1e26", "#3b4352", "#616d82", "#8e9cb2", "#c8d4e3")
BRONZE = ramp("#26160a", "#5c381b", "#945f2f", "#c98b4d", "#f0c286")
OBSIDIAN = ramp("#0a0612", "#1c132e", "#322352", "#523b80", "#8467bf")
AMETHYST = ramp("#24083b", "#611b99", "#a445eb", "#d896ff", "#f7e3ff")
CYAN_RUNE = ramp("#063345", "#1082a8", "#33d6f5", "#9ef2ff", "#edfeff")
IGNIS = ramp("#3d0c04", "#992108", "#eb5215", "#ffaa2b", "#fff2a8")
CRIMSON = ramp("#2e040a", "#780c1c", "#c91e38", "#f75c70", "#ffc4cc")
EMERALD = ramp("#062916", "#116638", "#24b563", "#70f0a4", "#d6ffe6")
AMBER = ramp("#382004", "#8a520b", "#db9318", "#ffd452", "#fff6c4")
ADAMANTITA_ORE_R = ramp("#140f29", "#2f2668", "#6a57c9", "#9f8ef2", "#dfd8ff")
PARCHMENT = ramp("#3b2c18", "#7d6442", "#c7ad7d", "#e8d7b0", "#faf0d4")


# ==============================================================================
# DIAGONAL COORDINATE HELPERS (Strictly bottom-left -> top-right 45°!)
# ==============================================================================

def diag_pt(u: float, v: float, cx: float = 31.5, cy: float = 32.5) -> Tuple[float, float]:
    """Map weapon-local coordinates (u along blade axis -32..+32, v perpendicular)
    to image coordinates strictly along the classic 45° bottom-left → top-right line.
    u > 0 points toward top-right (tip), v > 0 points toward top-left edge.
    """
    s = 0.7071067811865476
    return (cx + u * s - v * s, cy - u * s - v * s)


def draw_diag_poly(cv: HDCanvas, uv_pts: Sequence[Tuple[float, float]], fill_uv_fn, cx: float = 31.5, cy: float = 32.5) -> None:
    """Fill polygon given in (u, v) diagonal coords; fill_uv_fn(u, v, x, y) returns RGBA."""
    pts = [diag_pt(u, v, cx, cy) for u, v in uv_pts]
    s = 0.7071067811865476

    def _fill(x: int, y: int) -> Optional[RGBA]:
        dx = (x + 0.5) - cx
        dy = (y + 0.5) - cy
        u = dx * s - dy * s
        v = -dx * s - dy * s
        return fill_uv_fn(u, v, x, y)

    cv.poly(pts, _fill)


def add_sparkle(cv: HDCanvas, x: int, y: int, c: RGBA, size: int = 3) -> None:
    cv.p(x, y, (255, 255, 255, 255))
    for i in range(1, size + 1):
        col = c if i == 1 else (c[0], c[1], c[2], 190)
        cv.p(x + i, y, col); cv.p(x - i, y, col)
        cv.p(x, y + i, col); cv.p(x, y - i, col)


# ==============================================================================
# AUTHENTIC 16×16 PIXEL-ART SPRITE COMPILER (4× NEAREST → 64×64 RGBA)
# ==============================================================================

def render_grid_16(
    rows: Sequence[str],
    palette: Dict[str, RGBA],
    *,
    auto_outline: Optional[RGBA] = None,
) -> Image.Image:
    """Compile a 16×16 ASCII pixel-art matrix and upscale strictly 4× NEAREST to 64×64."""
    assert len(rows) == 16, f"Expected 16 rows, got {len(rows)}"
    for i, row in enumerate(rows):
        assert len(row) == 16, f"Row {i} has length {len(row)}, expected 16: {row!r}"
    grid = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = grid.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            assert ch in palette, f"Unknown pixel legend char {ch!r} at ({x},{y})"
            px[x, y] = palette[ch]
    if auto_outline is not None:
        src = [[px[x, y] for x in range(16)] for y in range(16)]
        for y in range(16):
            for x in range(16):
                if src[y][x][3] > 0:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < 16 and 0 <= ny < 16 and src[ny][nx][3] > 0:
                        px[x, y] = auto_outline
                        break
    return clean_alpha(grid.resize((64, 64), Image.Resampling.NEAREST))


def weapon_palette(
    blade: Ramp,
    trim: Ramp,
    shaft: Ramp,
    accent: Ramp,
    edge: Optional[Ramp] = None,
) -> Dict[str, RGBA]:
    ed = edge if edge is not None else accent
    return {
        "o": blade[0],
        "b": blade[1],
        "B": blade[2],
        "c": blade[3],
        "C": blade[4],
        "t": trim[0],
        "g": trim[1],
        "G": trim[2],
        "y": trim[3],
        "Y": trim[4],
        "s": shaft[0],
        "h": shaft[1],
        "H": shaft[2],
        "w": shaft[3],
        "W": shaft[4],
        "r": accent[1],
        "R": accent[2],
        "a": accent[3],
        "A": accent[4],
        "e": ed[1],
        "E": ed[3],
        "F": ed[4],
        "x": (255, 255, 255, 255),
        "O": (18, 12, 22, 255),
    }


# --- 16×16 Iconic Full-Size Sword Templates (bbox ALWAYS (0,0)-(15,15)!) ---
GRID_SWORD_CLASSIC = (
    ".............ooo",
    "............oCCo",
    "...........oCBCo",
    "..........oCBbCo",
    ".........oCBbBo.",
    "........oCBbBo..",
    "..tt...oCBbBo...",
    "..tGt.oCBbBo....",
    "..tYGtCBbBo.....",
    "...tYRCbbo......",
    "...sHwYGyt......",
    "..sHws.tYGt.....",
    ".sHws...tGGt....",
    "tYtt.....ttt....",
    "tGRt............",
    "ttt.............",
)

GRID_SWORD_WINGED = (
    ".............ooo",
    "............oCxo",
    "...........oCACo",
    "..........oCaBCo",
    ".........oCBaBo.",
    ".tt.....oCBaBo..",
    ".tYt...oCBaBo...",
    "..tGt.oCBaBo....",
    "..tYGtCBaBo.....",
    "...tYGCbbo......",
    "...sHwYGYtt.....",
    "..sHws.tYGYt....",
    "tYtss...tGGYt...",
    "tARt.....tYt....",
    "tGAt......tt....",
    "ttt.............",
)

GRID_SWORD_CELESTIAL = (
    ".............ooo",
    "............oAxo",
    "...........oCAxo",
    "..........oCxACo",
    "...tt....oCCaACo",
    "..tYyt..oCBxABo.",
    "..tGYt.oCBaABo..",
    "...tYGtCBaABo...",
    "...tYACBBABo....",
    "...sHwYGGyo.....",
    "..sHws.tYGYt....",
    ".sHws...tGGYt...",
    "tYtt.....tGGt...",
    "tARt......ttt...",
    "tGAt............",
    "ttt.............",
)

GRID_SWORD_GREATSWORD = (
    ".............ooo",
    "............oCxo",
    "...........oCCBo",
    "..........oCaCCo",
    ".........oEBaECo",
    ".tt.....oEBaEBbo",
    ".tYt...oEBaEBbo.",
    ".tGYt.oEBaEBbo..",
    "..tYGtEBaEBbo...",
    "...tYACbBBbo....",
    "...sHwYGyt......",
    "..sHws.tYGyt....",
    ".sHws...tGGYt...",
    "tYtt.....tGGt...",
    "tGRt......ttt...",
    "ttt.............",
)

GRID_SWORD_IGNIS = (
    ".............ooo",
    "............oFxo",
    "...........oEFCo",
    "..........oEeEFo",
    ".........oEFBCo.",
    ".tt.....oEBbEFo.",
    ".tFt...oEFbBbo..",
    ".tEFt.oEbBFEo...",
    "..tEGtEFbBFo....",
    "...tYACBBbo.....",
    "...sHwYGYt......",
    "..sHws.tYEFt....",
    ".sHws...tGEFt...",
    "tFtt.....tFt....",
    "tERt......tt....",
    "ttt.............",
)

GRID_SWORD_RUNEBLADE = (
    ".............ooo",
    "............oAxo",
    "...........oCAao",
    "..........oCaBCo",
    ".........oEBaBbo",
    ".tt.....oCBaBbo.",
    ".tYt...oCBABbo..",
    "..tYt.oCBaBbo...",
    "..tYgtEbaBbo....",
    "...tYGCBBbo.....",
    "...sHwYGYtt.....",
    "..sHws.tYGYt....",
    ".sHws...tGGYt...",
    "tYtt.....tYt....",
    "tARt......tt....",
    "ttt.............",
)

GRID_SWORD_ABYSS_CURVED = (
    ".............ooo",
    "............oCCo",
    "...........oCaAo",
    "..........oCBaCo",
    ".........oCBaBo.",
    "........oCBaBo..",
    ".......oCBaBo...",
    "..tt..oCBaBo....",
    "..tGtoCBaBo.....",
    "..tYGCBBbo......",
    "...sHwYGYt......",
    "..sHws.tGGt.....",
    ".sHws...ttt.....",
    "tYt.............",
    "tARt............",
    "ttt.............",
)

# --- 16×16 Full-Size Sleek Curved / Serrated Daggers (0,15)→(15,0) ---
GRID_DAGGER_SLEEK = (
    "..............oo",
    ".............oCo",
    "............oCCo",
    "...........oCBCo",
    "..........oCBbo.",
    ".........oCBbo..",
    "........oCBbo...",
    ".......oCBbo....",
    "....t.oCBbo.....",
    "...tGtCBbo......",
    "...sRYGyo.......",
    "..sHws.tGt......",
    ".sHws...tt......",
    "tYt.............",
    "tARt............",
    "ttt.............",
)

GRID_DAGGER_CURVED = (
    "..............oo",
    ".............oCo",
    "............oCAo",
    "...........oCBCo",
    "..........oCaCo.",
    ".........oCBbo..",
    "........oCaCo...",
    ".......oCBbo....",
    "...tt.oCaCo.....",
    "...tGtCBbo......",
    "...sRYGYt.......",
    "..sHws.tGt......",
    ".sHws...tGt.....",
    "tYt......tt.....",
    "tARt............",
    "ttt.............",
)

GRID_DAGGER_SERRATED = (
    "..............oo",
    ".............oxo",
    "............oCAo",
    "...........oCaCo",
    "..........oEBao.",
    ".........oCBaEo.",
    "........oEBao...",
    ".......oCBaEo...",
    "...tt.oEBao.....",
    "...tGtCBbo......",
    "...sRYGYt.......",
    "..sHws.tGt......",
    ".sHws...tGt.....",
    "tYt......tt.....",
    "tARt............",
    "ttt.............",
)

# --- 16×16 Full-Size Astral Lance (0,15)→(15,0) ---
GRID_LANCE_AETHER = (
    ".............ooo",
    "............oCxo",
    "...........oCAxo",
    "..........oCBACo",
    ".........oCBACo.",
    "........oCBAaCo.",
    ".......oCBabCo..",
    "......tYBBbbo...",
    "...tt.tYGYt.....",
    "...tYttGRGt.....",
    "....tYGYtYGt....",
    "....sHw..tYyt...",
    "...sHws...tt....",
    "..sHws..........",
    ".tGRt...........",
    "ttt.............",
)

# --- 16×16 Unmistakable Full-Size Battle-Axes (ZERO floating pixels, head/shaft >= 2.3x!) ---
# 1. Hooked Bearded Axe (guerreiro_1_arma)
GRID_AXE_BEARDED = (
    ".........ooooooo",
    "........oCBCCCCo",
    ".......oCBbBBBCo",
    ".......oCBbBRBCo",
    "......oYtGRCBCCo",
    "......sHwoYGRCCo",
    ".....sHws.oCBCCo",
    "....sHws..oCBCCo",
    "...sHws...oCBCo.",
    "..sHws....oCCCo.",
    ".sHws......oCo..",
    "sHws........oo..",
    "tYtt............",
    "tGRt............",
    "tGt.............",
    "ttt.............",
)

# 2. Heavy Gunmetal-Amber Chopping Axe with Rear Spike Poll (aco_axe)
GRID_AXE_BROAD = (
    ".........ooooooo",
    "........oCCCCCCo",
    ".......oCBBBBCCo",
    "......oYtBRBCCCo",
    ".....oYGRCBbBCCo",
    "......sHwoYGRCCo",
    ".....sHws.oCBBCo",
    "....sHws..oCBCCo",
    "...sHws...oCBCo.",
    "..sHws....oCCCo.",
    ".sHws......oCCo.",
    "sHws........oo..",
    "tYtt............",
    "tARt............",
    "tGt.............",
    "ttt.............",
)

# 3. Heavy Crimson-Rimmed Berserker War-Axe (guerreiro_2_arma)
GRID_AXE_BERSERKER = (
    "........oooooooo",
    ".......oCBCEEECo",
    "......oCBbBBEECo",
    ".....oCBbBRCEECo",
    ".....oYtGRCEEECo",
    "......sHwoYGRECo",
    ".....sHws.oCBECo",
    "....sHws..oCBECo",
    "...sHws...oCEECo",
    "..sHws....oCECo.",
    ".sHws......oCo..",
    "sHws........oo..",
    "tYtt............",
    "tERt............",
    "tRt.............",
    "ttt.............",
)

# 4. Gleaming Platinum-Cyan Crescent Battle-Axe (machado_do_guerreiro)
GRID_AXE_CRESCENT = (
    ".......ooo..oooo",
    "......oCCCo.oCCo",
    ".....oCBaCooCACo",
    ".....oCBBtYGRACo",
    "......oCtYGRBBCo",
    "......sHwoYGRCCo",
    ".....sHws.oCBCCo",
    "....sHws..oCaCCo",
    "...sHws...oCCCCo",
    "..sHws....oCCCo.",
    ".sHws......oCo..",
    "sHws........oo..",
    "tYtt............",
    "tARt............",
    "tGt.............",
    "ttt.............",
)

# 5. Solid Winged Silver-Cyan Battle-Axe (mithril_axe)
GRID_AXE_WINGED = (
    ".....ooo...ooooo",
    "....oCCCo.oCCxxo",
    "...oCBAaCoCAABCo",
    "...oCBBaGtYGBBCo",
    "....oCBBtYGRBCCo",
    ".....otYGRABBCo.",
    ".....sHwtYGRCCo.",
    "....sHws.oCACCo.",
    "...sHws..oCCCCo.",
    "..sHws...oCCCo..",
    ".sHws.....oCo...",
    "sHws.......oo...",
    "tYtt............",
    "tARt............",
    "tGt.............",
    "ttt.............",
)

# 6. Solid Royal Double-Crescent Golden Labrys (guerreiro_3_arma, adamantita_axe)
GRID_AXE_LABRYS = (
    "....ooo.....oooo",
    "...oCCCo...oCCCx",
    "..oCBBCCo.oCBACo",
    "..oCBbBBCoCBABCo",
    "...oCBBGtYGBBBCo",
    "....oCBtYGRBBCCo",
    ".....otYGRABBCCo",
    ".....sHwtYGRCCCo",
    "....sHws.oCBCCo.",
    "...sHws..oCCCCo.",
    "..sHws...oCCCo..",
    ".sHws.....oCo...",
    "sHws.......oo...",
    "tYtt............",
    "tARt............",
    "ttt.............",
)

# 7. Solid Molten Volcanic Twin War-Axe (ignis_battleaxe)
GRID_AXE_IGNIS = (
    "....ooo.....oooo",
    "...oFFxo...oFFxx",
    "..oEFBFEo.oEFBFE",
    "..oEBbBFEoEFbBFE",
    "...oEFBGtYGEbFFo",
    "....oEFtYGRbFFEo",
    ".....otYGRbFFEo.",
    ".....sHwtYGEFEo.",
    "....sHws.oEFFEo.",
    "...sHws..oEFFo..",
    "..sHws...oFFo...",
    ".sHws.....oo....",
    "sHws............",
    "tFtt............",
    "tERt............",
    "ttt.............",
)

# --- 16×16 Bold Perpendicular Full-Size Warhammers (ZERO floating pixels!) ---
GRID_HAMMER_HEAVY = (
    "......oo.....ooo",
    ".....oYYo...oYxo",
    "....oYBBYo.oYBYo",
    "...oYBBBBYoYGYo.",
    "..oYBBbRBBYGYo..",
    "...oYBBbBBBYo...",
    "....oYBBtGBBYo..",
    ".....sHwoYBBBYo.",
    "....sHws.oYBBYo.",
    "...sHws...oYBYo.",
    "..sHws.....oYYo.",
    ".sHws.......oo..",
    "sHws............",
    "tYtt............",
    "tGRt............",
    "ttt.............",
)

GRID_HAMMER_ROYAL = (
    ".....ooo....oooo",
    "....oYYYo..oYxxo",
    "...oYCCBYooYCAYo",
    "..oYCBABBYtYAYo.",
    "..oYCBARBYGRYo..",
    "...oYCBBBGGRBYo.",
    "....oYBBtGRBBYo.",
    ".....sHwtGRBBBYo",
    "....sHws.oYCBBYo",
    "...sHws..oYCCBYo",
    "..sHws....oYCYo.",
    ".sHws......oYYo.",
    "sHws........oo..",
    "tYtt............",
    "tARt............",
    "ttt.............",
)

GRID_HAMMER_RUNIC = (
    ".....ooo....oooo",
    "....oYYYo..oAxxo",
    "...oYCAaYooCAAYo",
    "..oYCAxABYtYAYo.",
    "..oYCAAaBYGRYo..",
    "...oYCBBBGGRBYo.",
    "....oYBBtGRBBYo.",
    ".....sHwtGRBBBYo",
    "....sHws.oYABBYo",
    "...sHws..oYCAAYo",
    "..sHws....oYCYo.",
    ".sHws......oYYo.",
    "sHws........oo..",
    "tYtt............",
    "tARt............",
    "ttt.............",
)


def draw_pixel_weapon(
    grid: Sequence[str],
    blade: Ramp,
    trim: Ramp,
    shaft: Ramp,
    accent: Ramp,
    edge: Optional[Ramp] = None,
) -> Image.Image:
    return render_grid_16(grid, weapon_palette(blade, trim, shaft, accent, edge))


# ==============================================================================
# SOPHISTICATED BACKPACKS COMPOSITOR (FROM CreateSophBackpacks.zip!)
# ==============================================================================

BACKPACK_TIER_TINTS: Dict[str, Tuple[RGBA, RGBA, RGBA]] = {
    # tier: (cloth_tint, border_tint, extra_buckle_highlight)
    "leather": (hx("#ad6b39"), hx("#5c3216"), hx("#d9a441")),
    "iron": (hx("#aeb8c2"), hx("#4e5966"), hx("#e3ecf5")),
    "gold": (hx("#d9a226"), hx("#73470d"), hx("#fff1a8")),
    "diamond": (hx("#33c2cc"), hx("#165963"), hx("#b0fbff")),
    "netherite": (hx("#665866"), hx("#2e242e"), hx("#e8943c")),
}


def _tint_gray(img: Image.Image, tint: RGBA) -> Image.Image:
    """Multiply grayscale Sophisticated Backpacks cloth/border textures by tier tint."""
    out = img.convert("RGBA").copy()
    px = out.load()
    tr, tg, tb = tint[0] / 255.0, tint[1] / 255.0, tint[2] / 255.0
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a == 0:
                px[x, y] = (0, 0, 0, 0)
            else:
                # Boost slightly so dark cloth stays rich & readable
                px[x, y] = (
                    clamp8(r * tr * 1.18),
                    clamp8(g * tg * 1.18),
                    clamp8(b * tb * 1.18),
                    255,
                )
    return out


def _read_zip_rgba(zf: zipfile.ZipFile, member: str) -> Image.Image:
    import io
    return Image.open(io.BytesIO(zf.read(member))).convert("RGBA")


def build_backpack_item_icon(tier: str, zf: zipfile.ZipFile) -> Image.Image:
    """Composite authentic 16×16 Sophisticated Backpacks brass-and-clips icon → 4× NEAREST 64×64."""
    cloth_tint, border_tint, buckle = BACKPACK_TIER_TINTS[tier]
    cloth_src = _read_zip_rgba(zf, "assets/sophisticatedbackpacks/textures/block/backpack_cloth.png")
    border_src = _read_zip_rgba(zf, "assets/sophisticatedbackpacks/textures/block/backpack_border.png")
    clips_src = _read_zip_rgba(zf, f"assets/sophisticatedbackpacks/textures/block/{tier}_clips.png")

    cloth_t = _tint_gray(cloth_src, cloth_tint)
    border_t = _tint_gray(border_src, border_tint)

    icon = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    # Top handle from real tier clips uv [10,4.5,13,5.5] -> [20,9,26,11]
    handle = clips_src.crop((20, 9, 26, 11))
    icon.alpha_composite(handle, (5, 1))
    # Fill top handle arch center with border/buckle so it reads unmistakably
    ipx = icon.load()
    for hx_i in (5, 10):
        ipx[hx_i, 2] = border_tint
    for hx_i in range(6, 10):
        ipx[hx_i, 1] = border_tint

    # Side pouches from cloth + border
    side_l = cloth_t.crop((23, 0, 24, 4))
    icon.alpha_composite(side_l, (1, 9))
    icon.alpha_composite(side_l, (14, 9))
    ipx[1, 8] = border_tint
    ipx[14, 8] = border_tint
    ipx[1, 13] = border_tint
    ipx[14, 13] = border_tint

    # Main backpack body upper flap (10×5) & lower body (10×7) from exact blockbench UV!
    upper_cloth = cloth_t.crop((9, 0, 19, 5))
    lower_cloth = cloth_t.crop((9, 5, 19, 12))
    upper_border = border_t.crop((9, 0, 19, 5))
    lower_border = border_t.crop((9, 5, 19, 12))

    icon.alpha_composite(upper_cloth, (3, 3))
    icon.alpha_composite(lower_cloth, (3, 8))
    icon.alpha_composite(upper_border, (3, 3))
    icon.alpha_composite(lower_border, (3, 8))

    # Rounded top shoulders from cloth edges
    icon.alpha_composite(cloth_t.crop((9, 1, 10, 5)), (2, 4))
    icon.alpha_composite(cloth_t.crop((18, 1, 19, 5)), (13, 4))
    icon.alpha_composite(cloth_t.crop((9, 5, 10, 11)), (2, 8))
    icon.alpha_composite(cloth_t.crop((18, 5, 19, 11)), (13, 8))

    # Front lower pouch (7×4) + tier clips overlay!
    fp_cloth = cloth_t.crop((19, 4, 26, 8))
    fp_clips = clips_src.crop((19, 4, 26, 8))
    icon.alpha_composite(fp_cloth, (4, 9))
    icon.alpha_composite(fp_clips, (4, 9))

    # Front upper flap pouch (6×3) + tier clips overlay!
    tf_cloth = cloth_t.crop((24, 0, 30, 3))
    tf_clips = clips_src.crop((24, 0, 30, 3))
    icon.alpha_composite(tf_cloth, (5, 4))
    icon.alpha_composite(tf_clips, (5, 4))

    # Crisp brass/tier vertical straps & buckle rivets for iconic RPG silhouette
    for sx in (5, 10):
        for sy in range(3, 8):
            ipx[sx, sy] = border_tint
        ipx[sx, 7] = buckle
        ipx[sx, 6] = shade(buckle, 0.72)

    # Dark 1-texel outline around the entire backpack silhouette
    out_c = shade(border_tint, 0.35)
    src = [[ipx[x, y] for x in range(16)] for y in range(16)]
    for y in range(16):
        for x in range(16):
            if src[y][x][3] > 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < 16 and 0 <= ny < 16 and src[ny][nx][3] > 0:
                    ipx[x, y] = out_c
                    break

    return clean_alpha(icon.resize((64, 64), Image.Resampling.NEAREST))


def build_backpack_upgrade_icon(upgrade_name: str, zf: zipfile.ZipFile) -> Image.Image:
    """Extract authentic 16×16 upgrade icon from CreateSophBackpacks.zip → 4× NEAREST 64×64."""
    im = _read_zip_rgba(zf, f"assets/sophisticatedbackpacks/textures/item/{upgrade_name}.png")
    return clean_alpha(im.resize((64, 64), Image.Resampling.NEAREST))


def _fill_box_uv(
    atlas: Image.Image,
    u0: int,
    v0: int,
    w: int,
    h: int,
    d: int,
    face_tex: Image.Image,
    trim_c: RGBA,
    clip_c: Optional[RGBA] = None,
    *,
    is_front_pouch: bool = False,
    is_flap: bool = False,
    is_strap: bool = False,
) -> None:
    """Paint standard Minecraft cuboid box UV `(u0,v0)` with tiled Sophisticated Backpacks cloth."""
    apx = atlas.load()
    fpx = face_tex.load()
    fw, fh = face_tex.size

    def sample(x: int, y: int) -> RGBA:
        return fpx[x % fw, y % fh]

    def paint_rect(rx: int, ry: int, rw: int, rh: int, darken: float = 1.0, border: bool = True):
        for dy in range(rh):
            for dx in range(rw):
                if rx + dx >= 64 or ry + dy >= 64:
                    continue
                if border and (dx == 0 or dy == 0 or dx == rw - 1 or dy == rh - 1) and not is_strap:
                    apx[rx + dx, ry + dy] = shade(trim_c, darken * 0.95)
                else:
                    apx[rx + dx, ry + dy] = shade(sample(dx, dy), darken)

    # Top (u0+d, v0, w, d) & Bottom (u0+d+w, v0, w, d)
    paint_rect(u0 + d, v0, w, d, darken=1.08)
    paint_rect(u0 + d + w, v0, w, d, darken=0.72)
    # Right (u0, v0+d, d, h), Front (u0+d, v0+d, w, h), Left (u0+d+w, v0+d, d, h), Back (u0+2d+w, v0+d, w, h)
    paint_rect(u0, v0 + d, d, h, darken=0.88)
    paint_rect(u0 + d, v0 + d, w, h, darken=1.0)
    paint_rect(u0 + d + w, v0 + d, d, h, darken=0.92)
    paint_rect(u0 + 2 * d + w, v0 + d, w, h, darken=0.82)

    if clip_c is not None and (is_flap or is_front_pouch):
        fx, fy = u0 + d, v0 + d
        if is_flap and w >= 6 and h >= 2:
            # Two metallic vertical buckle clasps on flap front
            for cx in (fx + 1, fx + w - 2):
                apx[cx, fy + h - 1] = clip_c
                apx[cx, fy + h - 2] = shade(clip_c, 0.8)
        if is_front_pouch and w >= 4 and h >= 3:
            # Zipper / tier clasp strip across front pouch
            for cx in range(fx + 1, fx + w - 1):
                apx[cx, fy + 1] = clip_c
            apx[fx + w // 2, fy + 2] = shade(clip_c, 1.15)


def build_backpack_entity_texture(tier: str, zf: zipfile.ZipFile) -> Image.Image:
    """Build 64×64 worn 3D backpack texture matching #79 MC box UV contract."""
    cloth_tint, border_tint, buckle = BACKPACK_TIER_TINTS[tier]
    cloth_src = _read_zip_rgba(zf, "assets/sophisticatedbackpacks/textures/block/backpack_cloth.png")
    clips_src = _read_zip_rgba(zf, f"assets/sophisticatedbackpacks/textures/block/{tier}_clips.png")

    # Grab clean seamless fabric patch from cloth center uv [9,5,19,12]
    cloth_patch = _tint_gray(cloth_src.crop((10, 6, 18, 11)), cloth_tint)
    border_patch = _tint_gray(cloth_src.crop((10, 6, 18, 11)), border_tint)

    # Extract brightest representative tier clip color from real *_clips.png
    clip_colors = []
    cpx = clips_src.load()
    for y in range(clips_src.height):
        for x in range(clips_src.width):
            r, g, b, a = cpx[x, y]
            if a > 200:
                clip_colors.append((r, g, b, 255))
    clip_colors.sort(key=lum)
    clip_c = clip_colors[int(len(clip_colors) * 0.78)] if clip_colors else buckle

    atlas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    # Exact UV contract posted in #79:
    # main_body 8×10×4 @ (0, 0)
    _fill_box_uv(atlas, 0, 0, 8, 10, 4, cloth_patch, border_tint, clip_c)
    # top_flap 8×3×4 @ (24, 0)
    _fill_box_uv(atlas, 24, 0, 8, 3, 4, cloth_patch, border_tint, clip_c, is_flap=True)
    # front_pouch 6×5×2 @ (0, 16)
    _fill_box_uv(atlas, 0, 16, 6, 5, 2, cloth_patch, border_tint, clip_c, is_front_pouch=True)
    # side_pocket 2×6×3 @ (24, 16)
    _fill_box_uv(atlas, 24, 16, 2, 6, 3, cloth_patch, border_tint, clip_c)
    # strap 2×10×1 @ (0, 28)
    _fill_box_uv(atlas, 0, 28, 2, 10, 1, border_patch, shade(border_tint, 0.7), is_strap=True)
    # Put shiny tier buckle midway on strap front
    apx = atlas.load()
    apx[1, 33] = buckle
    apx[2, 33] = buckle
    return clean_alpha(atlas)


def build_all_backpack_textures(write_files: bool = True) -> Tuple[Dict[str, Image.Image], Dict[str, Image.Image]]:
    """Build 8 backpack item icons (64×64) + 5 entity textures (64×64) from CreateSophBackpacks.zip."""
    assert SOPH_BACKPACKS_ZIP.exists(), f"Missing CreateSophBackpacks.zip at {SOPH_BACKPACKS_ZIP}"
    item_imgs: Dict[str, Image.Image] = {}
    entity_imgs: Dict[str, Image.Image] = {}
    with zipfile.ZipFile(SOPH_BACKPACKS_ZIP) as zf:
        for tier in BACKPACK_TIERS:
            im = build_backpack_item_icon(tier, zf)
            em = build_backpack_entity_texture(tier, zf)
            item_imgs[f"backpack_{tier}"] = im
            entity_imgs[tier] = em
        for upg in BACKPACK_UPGRADES:
            item_imgs[f"backpack_{upg}"] = build_backpack_upgrade_icon(upg, zf)
    if write_files:
        ITEM_DIR.mkdir(parents=True, exist_ok=True)
        BACKPACK_ENTITY_DIR.mkdir(parents=True, exist_ok=True)
        for name, im in item_imgs.items():
            assert im.size == (64, 64) and im.mode == "RGBA"
            im.save(ITEM_DIR / f"{name}.png", "PNG")
        for tier, em in entity_imgs.items():
            assert em.size == (64, 64) and em.mode == "RGBA"
            em.save(BACKPACK_ENTITY_DIR / f"{tier}.png", "PNG")
    return item_imgs, entity_imgs


# ==============================================================================
# WEAPON GENERATORS (ALL 24 MELEE + 18 HANDHELD = 42 ITEMS AT 64×64 HD)
# ==============================================================================

def draw_sword(
    blade: Ramp,
    guard: Ramp,
    grip: Ramp,
    gem: Ramp,
    *,
    width: float = 4.6,
    greatsword: bool = False,
    serrated: bool = False,
    dagger: bool = False,
    curved: bool = False,
    rune_color: Optional[RGBA] = None,
    glow_edge: Optional[RGBA] = None,
    winged_guard: bool = False,
    tier: int = 1,
    cx: float = 31.5,
    cy: float = 32.5,
) -> Image.Image:
    cv = HDCanvas(64, 64)
    u_pom = -26.0 if greatsword else (-21.0 if dagger else -24.5)
    u_guard = -11.0 if greatsword else (-9.5 if dagger else -12.0)
    u_tip = 29.0 if greatsword else (21.5 if dagger else 28.0)
    hw = width * (1.35 if greatsword else (0.85 if dagger else 1.0))

    # Optional subtle aura behind high-tier / elemental blades
    if glow_edge is not None and tier >= 2:
        for i in range(6):
            u = u_guard + 6 + i * ((u_tip - u_guard - 8) / 5.5)
            gx, gy = diag_pt(u, 0, cx, cy)
            cv.glow_halo(gx, gy, 7.5 if greatsword else 5.5, glow_edge, 70 if tier == 3 else 45)

    # 1. Grip (leather wrapped diagonal handle)
    def grip_fill(u: float, v: float, x: int, y: int) -> RGBA:
        band = int((u + 40) * 0.72) % 2 == 0
        side = 0.55 + (v / 3.2) * 0.35
        if band:
            return sample_ramp(grip, max(0.15, min(0.95, side + 0.12)))
        return sample_ramp(grip, max(0.05, min(0.7, side - 0.18)))

    g_hw = 2.6 if greatsword else 2.1
    draw_diag_poly(
        cv,
        [(u_pom + 2, -g_hw), (u_guard, -g_hw), (u_guard, g_hw), (u_pom + 2, g_hw)],
        grip_fill, cx, cy,
    )

    # 2. Pommel
    px, py = diag_pt(u_pom + 1.0, 0, cx, cy)
    p_rad = 4.2 if greatsword else (3.3 if dagger else 3.8)
    cv.disc(px, py, p_rad, p_rad, guard[1])
    cv.disc(px - 0.5, py - 0.5, p_rad - 0.9, p_rad - 0.9, guard[3])
    cv.disc(px - 1.0, py - 1.0, p_rad * 0.48, p_rad * 0.48, gem[4] if tier >= 2 else guard[4])
    cv.p(int(px), int(py), gem[3])

    # 3. Blade polygon (exact 45° diagonal!)
    if curved:
        pts = [
            (u_guard, -hw * 0.85),
            (u_guard + 12, -hw * 1.15),
            (u_guard + 24, -hw * 0.45),
            (u_tip, 1.8),
            (u_guard + 22, hw * 0.95),
            (u_guard + 10, hw * 0.9),
            (u_guard, hw * 0.78),
        ]
    elif greatsword:
        pts = [
            (u_guard, -hw * 0.92),
            (u_guard + 7, -hw * 1.22),
            (u_guard + 10, -hw * 0.92),
            (u_guard + 24, -hw * 1.02),
            (u_tip - 8, -hw * 0.82),
            (u_tip, 0.0),
            (u_tip - 8, hw * 0.82),
            (u_guard + 24, hw * 1.02),
            (u_guard + 10, hw * 0.92),
            (u_guard + 7, hw * 1.22),
            (u_guard, hw * 0.92),
        ]
    elif dagger:
        pts = [
            (u_guard, -hw),
            (u_guard + 9, -hw * 1.08),
            (u_tip - 9, -hw * 0.65),
            (u_tip, 0.0),
            (u_tip - 9, hw * 0.65),
            (u_guard + 9, hw * 1.08),
            (u_guard, hw),
        ]
    else:
        pts = [
            (u_guard, -hw),
            (u_guard + 10, -hw * 0.96),
            (u_tip - 10, -hw * 0.76),
            (u_tip, 0.0),
            (u_tip - 10, hw * 0.76),
            (u_guard + 10, hw * 0.96),
            (u_guard, hw),
        ]

    def blade_fill(u: float, v: float, x: int, y: int) -> RGBA:
        # Normalized position along blade (0=guard, 1=tip)
        t_u = max(0.0, min(1.0, (u - u_guard) / max(1.0, u_tip - u_guard)))
        # Half-width envelope roughly
        eff_hw = max(0.8, hw * (1.0 - max(0.0, t_u - 0.72) / 0.30))
        nv = v / eff_hw  # +1 = sunlit upper-left bevel, -1 = shaded lower-right bevel

        # Serration notch pattern on lower edge
        if serrated and t_u > 0.12 and t_u < 0.82 and nv < -0.58:
            if int(u * 0.48) % 2 == 0:
                return (0, 0, 0, 0)

        # Central fuller groove
        if abs(v) < (1.05 if greatsword else 0.78) and 0.08 < t_u < 0.76:
            if rune_color is not None and (int(u * 0.4) % 3 != 1 or tier >= 3):
                return mix(rune_color, (255, 255, 255, 255), 0.35 if t_u > 0.35 else 0.12)
            return blade[1]

        # Multi-stop bevel lighting (upper-left edge catches crisp specular white!)
        if nv > 0.72:
            return blade[4]
        elif nv > 0.18:
            return mix(blade[2], blade[4], 0.38 + 0.35 * t_u)
        elif nv > -0.22:
            return blade[3] if abs(nv) < 0.1 else blade[2]
        elif nv > -0.68:
            return mix(blade[1], blade[2], 0.35 + 0.25 * (1.0 - t_u))
        else:
            return glow_edge if (glow_edge is not None and t_u > 0.25 and tier >= 3) else blade[1]

    draw_diag_poly(cv, pts, blade_fill, cx, cy)

    # Diagonal sheen glint streak
    for i in range(4):
        sx, sy = diag_pt(u_guard + 12 + i * 5, 1.8 if greatsword else 1.2, cx, cy)
        cv.p(int(sx), int(sy), blade[4])
        if greatsword:
            cv.p(int(sx), int(sy) - 1, (255, 255, 255, 255))

    # Glowing runes dotted along fuller
    if rune_color is not None and tier >= 2:
        for i in range(4 if greatsword else 3):
            rx, ry = diag_pt(u_guard + 6 + i * 7.2, 0, cx, cy)
            cv.p(int(round(rx)), int(round(ry)), mix(rune_color, (255, 255, 255, 255), 0.5))

    # 4. Crossguard (flared, winged, or sleek dagger guard)
    g_span = 14.0 if greatsword else (8.2 if dagger else 11.4)
    if winged_guard:
        g_pts = [
            (u_guard - 2.2, -g_span * 1.15),
            (u_guard + 3.2, -g_span * 0.92),
            (u_guard + 2.5, -2.8),
            (u_guard + 2.5, 2.8),
            (u_guard + 3.2, g_span * 0.92),
            (u_guard - 2.2, g_span * 1.15),
            (u_guard - 3.6, g_span * 0.55),
            (u_guard - 2.8, 0.0),
            (u_guard - 3.6, -g_span * 0.55),
        ]
    else:
        g_pts = [
            (u_guard - 1.8, -g_span),
            (u_guard + 2.6, -g_span * 0.9),
            (u_guard + 2.2, -2.4),
            (u_guard + 2.2, 2.4),
            (u_guard + 2.6, g_span * 0.9),
            (u_guard - 1.8, g_span),
            (u_guard - 2.8, 0.0),
        ]

    def guard_fill(u: float, v: float, x: int, y: int) -> RGBA:
        t = 0.55 + (v / max(1.0, g_span)) * 0.35 + ((u - u_guard) / 6.0) * 0.25
        return sample_ramp(guard, max(0.18, min(0.98, t)))

    draw_diag_poly(cv, g_pts, guard_fill, cx, cy)

    # Guard center jewel
    jx, jy = diag_pt(u_guard + 0.3, 0, cx, cy)
    cv.disc(jx, jy, 2.6 if greatsword else 2.0, 2.6 if greatsword else 2.0, gem[2])
    cv.p(int(jx), int(jy), gem[4])
    cv.p(int(jx) - 1, int(jy) - 1, (255, 255, 255, 255))

    # Crisp tip sparkle for T3 / legendary
    if tier >= 3:
        tx, ty = diag_pt(u_tip - 1.0, 0.0, cx, cy)
        add_sparkle(cv, int(round(tx)), int(round(ty)), gem[4], 2)

    return cv.finalize(mix(blade[0], guard[0], 0.4), keep_glow=(glow_edge is not None and tier >= 2))


def draw_axe(blade: Ramp, trim: Ramp, shaft: Ramp, gem: Ramp, tier: int = 3) -> Image.Image:
    cv = HDCanvas(64, 64)
    # Diagonal shaft bottom-left → top-right
    draw_diag_poly(cv, [(-27, -2.2), (24, -2.0), (24, 2.0), (-27, 2.2)],
                   lambda u, v, x, y: sample_ramp(shaft, 0.52 + v / 5.0))
    # Pommel cap & gold shaft bands
    for bu in (-26.5, -18.0, 4.0, 23.0):
        draw_diag_poly(cv, [(bu - 1.3, -2.7), (bu + 1.3, -2.7), (bu + 1.3, 2.7), (bu - 1.3, 2.7)],
                       lambda u, v, x, y: sample_ramp(trim, 0.55 + v / 5.5))
    # Top spear spike
    draw_diag_poly(cv, [(22, -2.4), (31, 0), (22, 2.4)],
                   lambda u, v, x, y: blade[4] if v > 0 else blade[2])
    # Double-bearded heavy crescent axe heads
    for sign in (1.0, -1.0):
        head = [
            (8.0, sign * 1.8),
            (18.0, sign * 1.8),
            (23.5, sign * 11.0),
            (19.0, sign * 16.5),
            (12.0, sign * 17.8),
            (4.5, sign * 15.0),
            (2.0, sign * 10.5),
            (8.0, sign * 6.0),
        ]
        def _axe_fill(u, v, x, y, s=sign):
            av = abs(v)
            if av > 13.8:
                return blade[4] if s > 0 else blade[3]
            if av > 11.2:
                return gem[3] if tier >= 2 and 9 < u < 16 else blade[3]
            if abs(u - 12.8) < 1.5 and 6 < av < 11:
                return gem[4]
            return sample_ramp(blade, 0.48 + (0.25 if s > 0 else -0.08) + (u - 12) / 35.0)
        draw_diag_poly(cv, head, _axe_fill)
    # Center socket gem
    jx, jy = diag_pt(13.0, 0)
    cv.disc(jx, jy, 3.0, 3.0, trim[2])
    cv.disc(jx - 0.5, jy - 0.5, 1.8, 1.8, gem[4])
    return cv.finalize(blade[0])


def draw_hammer(head_r: Ramp, trim: Ramp, shaft: Ramp, gem: Ramp, *, forge: bool = False, tier: int = 2) -> Image.Image:
    cv = HDCanvas(64, 64)
    # Diagonal shaft
    draw_diag_poly(cv, [(-27, -2.3), (22, -2.1), (22, 2.1), (-27, 2.3)],
                   lambda u, v, x, y: sample_ramp(shaft, 0.52 + v / 5.0))
    for bu in (-26.0, -14.0, 4.0):
        draw_diag_poly(cv, [(bu - 1.5, -2.9), (bu + 1.5, -2.9), (bu + 1.5, 2.9), (bu - 1.5, 2.9)],
                       lambda u, v, x, y: sample_ramp(trim, 0.58 + v / 5.5))
    # Massive beveled rectangular hammerhead
    hw_u = 7.2 if forge else 8.2
    hw_v = 13.5 if forge else 14.8
    draw_diag_poly(cv, [(15 - hw_u, -hw_v), (15 + hw_u, -hw_v), (15 + hw_u, hw_v), (15 - hw_u, hw_v)],
                   lambda u, v, x, y: (
                       trim[4] if (abs(abs(v) - hw_v) < 2.2 or abs(abs(u - 15) - hw_u) < 1.8)
                       else (gem[4] if (abs(u - 15) < 2.0 and abs(v) < 3.5)
                             else (gem[3] if (forge and abs(v) > 5.0 and abs(v) < 8.5 and abs(u - 15) < 1.2)
                                   else sample_ramp(head_r, 0.45 + v / (hw_v * 2.4) + (u - 15) / 28.0)))
                   ))
    # Side anvil chamfer strikes
    for s in (-1.0, 1.0):
        draw_diag_poly(cv, [(10.5, s * hw_v), (19.5, s * hw_v), (17.8, s * (hw_v + 2.6)), (12.2, s * (hw_v + 2.6))],
                       lambda u, v, x, y: sample_ramp(trim, 0.65 if v > 0 else 0.35))
    # Top finial
    draw_diag_poly(cv, [(15 + hw_u - 1, -2.6), (15 + hw_u + 5.5, 0), (15 + hw_u - 1, 2.6)],
                   lambda u, v, x, y: gem[4] if forge else trim[4])
    if forge:
        tx, ty = diag_pt(15, 0)
        add_sparkle(cv, int(tx), int(ty), gem[4], 2)
    return cv.finalize(head_r[0])


def draw_lance(blade: Ramp, trim: Ramp, shaft: Ramp, gem: Ramp, glow: RGBA) -> Image.Image:
    cv = HDCanvas(64, 64)
    # Subtle astral glow around spear tip
    tx, ty = diag_pt(16, 0)
    cv.glow_halo(tx, ty, 12.0, glow, 70)
    # Long slender shaft
    draw_diag_poly(cv, [(-30, -1.7), (4, -1.7), (4, 1.7), (-30, 1.7)],
                   lambda u, v, x, y: sample_ramp(shaft, 0.55 + v / 4.0))
    # Rear counterweight spike
    draw_diag_poly(cv, [(-29, -2.5), (-34, 0), (-29, 2.5)],
                   lambda u, v, x, y: trim[4] if v > 0 else trim[2])
    # Spiral winged handguard
    for s in (-1.0, 1.0):
        wing = [(0.5, s * 1.5), (5.0, s * 3.0), (1.0, s * 12.0), (-5.0, s * 14.5), (-3.0, s * 8.0)]
        draw_diag_poly(cv, wing, lambda u, v, x, y, sg=s: sample_ramp(trim, 0.65 if sg > 0 else 0.42))
    # Long diamond crystalline lance blade
    draw_diag_poly(cv, [(2.0, -4.6), (11.0, -5.2), (29.5, 0.0), (11.0, 5.2), (2.0, 4.6)],
                   lambda u, v, x, y: (
                       (255, 255, 255, 255) if abs(v) < 0.9 and u > 5
                       else (blade[4] if v > 2.2 else (gem[4] if abs(v) < 2.0 else sample_ramp(blade, 0.45 + v / 9.0)))
                   ))
    jx, jy = diag_pt(3.0, 0)
    cv.disc(jx, jy, 3.0, 3.0, trim[3])
    cv.disc(jx - 0.5, jy - 0.5, 1.8, 1.8, gem[4])
    tx2, ty2 = diag_pt(28.0, 0)
    add_sparkle(cv, int(tx2), int(ty2), glow, 3)
    return cv.finalize(blade[0], keep_glow=True)


def draw_staff(shaft: Ramp, trim: Ramp, orb: Ramp, *, dark: bool = False, wand: bool = False, tier: int = 2) -> Image.Image:
    cv = HDCanvas(64, 64)
    ox, oy = diag_pt(19.0 if not wand else 20.0, 0.0)
    # Aura behind head orb
    cv.glow_halo(ox, oy, (12.0 if tier == 3 else 8.5) if not wand else 6.5, orb[3], 95 if tier >= 2 else 65)

    u_start = -24.0 if wand else -29.0
    u_end = 15.0 if wand else 13.0
    sw = 1.6 if wand else (2.2 if tier == 1 else 2.5)
    # Twisted organic shaft
    for i in range(44):
        t = i / 43.0
        u = u_start + (u_end - u_start) * t
        wob = math.sin(t * math.pi * (3 if dark else 2)) * (1.2 if not wand else 0.5)
        cx, cy = diag_pt(u, wob)
        cv.disc(cx, cy, sw, sw, sample_ramp(shaft, 0.45 + 0.3 * math.sin(t * 9)))
        if i % 9 == 4 and not wand:
            cv.disc(cx, cy, sw + 0.7, sw + 0.7, trim[3])

    if wand:
        # Elegant gold tip collar & glowing star crystal
        cx, cy = diag_pt(16.0, 0)
        cv.disc(cx, cy, 3.0, 3.0, trim[3])
        cv.disc(ox, oy, 3.5, 3.5, orb[2])
        cv.disc(ox - 0.8, oy - 0.8, 2.0, 2.0, orb[4])
        add_sparkle(cv, int(ox), int(oy), orb[4], 3)
        return cv.finalize(shaft[0], keep_glow=True)

    # Ornate finial prongs cradling orb
    for s in (-1.0, 1.0):
        prong = (
            [(10, s * 2.0), (14, s * 6.5), (22, s * 9.0), (27, s * 5.0), (22, s * 5.8), (15, s * 3.8)]
            if dark else
            [(10, s * 2.0), (15, s * 7.8), (23, s * 7.2), (28, s * 2.5), (21, s * 4.2), (16, s * 3.0)]
        )
        draw_diag_poly(cv, prong, lambda u, v, x, y, sg=s: sample_ramp(trim, 0.65 if sg > 0 else 0.38))

    if tier >= 3:
        # Outer celestial halo ring around orb!
        for deg in range(0, 360, 15):
            rad = math.radians(deg)
            rx = ox + math.cos(rad) * 10.2
            ry = oy + math.sin(rad) * 10.2
            cv.p(int(round(rx)), int(round(ry)), trim[4] if deg % 30 == 0 else orb[3])

    # Faceted glowing core crystal/orb
    r_orb = 5.4 if tier == 3 else (4.6 if tier == 2 else 3.8)
    cv.disc(ox, oy, r_orb, r_orb, orb[1])
    cv.disc(ox - 0.6, oy - 0.6, r_orb * 0.8, r_orb * 0.8, orb[2])
    cv.disc(ox - 1.1, oy - 1.1, r_orb * 0.56, r_orb * 0.56, orb[3])
    cv.disc(ox - 1.6, oy - 1.6, r_orb * 0.3, r_orb * 0.3, (255, 255, 255, 255))
    add_sparkle(cv, int(ox), int(oy), orb[4], 3 if tier >= 2 else 2)
    return cv.finalize(shaft[0], keep_glow=True)


def draw_bow(limb: Ramp, trim: Ramp, string_c: RGBA, gem: Ramp, tier: int = 2) -> Image.Image:
    cv = HDCanvas(64, 64)
    # Taut bowstring (vertical-ish perpendicular across diagonal arc!)
    p_top = diag_pt(-4.0, 23.0)
    p_bot = diag_pt(-4.0, -23.0)
    cv.line(p_top[0], p_top[1], p_bot[0], p_bot[1], string_c, 1.3)

    # Sweeping recurve limbs along diagonal arc
    for i in range(60):
        t = (i / 59.0) * 2.0 - 1.0  # -1..+1
        v = t * 23.5
        u = 14.0 * (1.0 - t * t) - 4.0 + (2.5 * (t * t - 0.5) if abs(t) > 0.72 else 0.0)
        x, y = diag_pt(u, v)
        rad = 2.7 if abs(t) < 0.2 else (2.1 if abs(t) < 0.8 else 1.7)
        c = sample_ramp(trim, 0.7) if abs(t) < 0.16 or abs(t) > 0.84 else sample_ramp(limb, 0.55 - 0.22 * t)
        cv.disc(x, y, rad, rad, c)
    # Glowing tips
    for pt in (p_top, p_bot):
        cv.disc(pt[0], pt[1], 2.2, 2.2, gem[4] if tier >= 2 else trim[3])
    # Nocked glowing arrow pointing strictly top-right!
    a0 = diag_pt(-14.0, 0.0)
    a1 = diag_pt(23.0, 0.0)
    cv.line(a0[0], a0[1], a1[0], a1[1], BRONZE[3], 1.6)
    draw_diag_poly(cv, [(20.0, -3.5), (29.0, 0.0), (20.0, 3.5)],
                   lambda u, v, x, y: gem[4] if v > 0 else gem[2])
    # Fletching feathers
    for s in (-1.0, 1.0):
        draw_diag_poly(cv, [(-15.0, s * 0.5), (-9.0, s * 0.8), (-11.0, s * 3.8), (-17.0, s * 3.5)],
                       lambda u, v, x, y: gem[3] if tier >= 2 else (240, 240, 248, 255))
    return cv.finalize(limb[0])


def draw_lute(frame: Ramp, trim: Ramp, strings: RGBA, gem: Ramp, tier: int = 2) -> Image.Image:
    cv = HDCanvas(64, 64)
    # Tilted ornate harp / lyre-lute silhouette!
    draw_diag_poly(cv, [(-22, -9), (-12, -13), (4, -12), (16, -6), (22, -11), (19, -15), (3, -17), (-15, -16), (-25, -8),
                        (-25, 8), (-15, 16), (3, 17), (19, 15), (22, 11), (16, 6), (4, 12), (-12, 13), (-22, 9)],
                   lambda u, v, x, y: sample_ramp(frame, 0.52 + v / 28.0 + u / 60.0))
    # Crossbar yoke
    draw_diag_poly(cv, [(15, -12), (20, -12), (20, 12), (15, 12)],
                   lambda u, v, x, y: sample_ramp(trim, 0.62 + v / 24.0))
    # Soundbox base
    draw_diag_poly(cv, [(-24, -10), (-12, -12), (-12, 12), (-24, 10)],
                   lambda u, v, x, y: sample_ramp(frame, 0.45 + v / 24.0))
    # Soundhole rosette
    sx, sy = diag_pt(-17.5, 0)
    cv.disc(sx, sy, 3.8, 3.8, frame[0])
    cv.disc(sx, sy, 2.8, 2.8, gem[3] if tier >= 2 else trim[2])
    # Golden strings
    for sv in (-6.0, -3.0, 0.0, 3.0, 6.0):
        p0 = diag_pt(-13.0, sv)
        p1 = diag_pt(16.0, sv)
        cv.line(p0[0], p0[1], p1[0], p1[1], strings, 1.0)
    # Floating musical sparkle
    tx, ty = diag_pt(23, 0)
    add_sparkle(cv, int(tx), int(ty), gem[4], 2 if tier >= 2 else 1)
    return cv.finalize(frame[0])


# ==============================================================================
# ARMOR ITEM ICON GENERATORS (ALL 111 ITEMS FROM ArmorSpec AT 64×64 HD!)
# ==============================================================================

def draw_armor_helmet(s: armor_defs.ArmorSpec) -> Image.Image:
    cv = HDCanvas(64, 64)
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    acc2 = s.accent2 if s.accent2 else A[4]

    # Wings / Horns / Halo / Hood behind or around main dome
    if s.head_style in ("winged",):
        for side in (-1, 1):
            pts = [(32 + side * 14, 24), (32 + side * 26, 8), (32 + side * 27, 17),
                   (32 + side * 23, 21), (32 + side * 25, 26), (32 + side * 19, 32), (32 + side * 14, 34)]
            cv.poly(pts, lambda x, y, sd=side: A[4] if y < 16 else sample_ramp(P, 0.65 + sd * (x - 32) / 55.0))
    elif s.head_style in ("horned", "abyssal"):
        for side in (-1, 1):
            pts = [(32 + side * 12, 20), (32 + side * 22, 10), (32 + side * 26, 6),
                   (32 + side * 25, 16), (32 + side * 18, 25), (32 + side * 13, 26)]
            cv.poly(pts, lambda x, y: A[4] if y < 12 else sample_ramp(T if s.head_style == "horned" else P, 0.6))
    elif s.head_style == "halo":
        for deg in range(0, 360, 8):
            rad = math.radians(deg)
            rx = 32 + math.cos(rad) * 20
            ry = 14 + math.sin(rad) * 6
            cv.disc(rx, ry, 1.4, 1.4, T[4] if deg % 24 else A[4])

    # Main sculpted helmet silhouette (dome + cheek guards)
    dome = [
        (16, 22), (20, 13), (27, 10), (37, 10), (44, 13), (48, 22),
        (49, 43), (45, 51), (38, 53), (36, 42), (32, 40), (28, 42),
        (26, 53), (19, 51), (15, 43),
    ]
    def _helm_fill(x: int, y: int) -> RGBA:
        # Sunlit left-top metallic curvature
        nx = (x - 32) / 17.0
        ny = (y - 28) / 22.0
        shade_t = 0.56 - 0.30 * nx - 0.25 * ny
        if abs(x - 32) <= 2 and y < 40:
            return sample_ramp(T, 0.68 - ny * 0.2)
        if y < 16 or (y > 46 and abs(x - 32) > 8):
            return sample_ramp(T, max(0.25, min(0.95, shade_t + 0.1)))
        base_r = C if s.head_style in ("hood", "beret") else P
        return sample_ramp(base_r, max(0.16, min(0.96, shade_t)))

    cv.poly(dome, _helm_fill)

    # Dark inner face recess + glowing visor / eyes!
    face = [(21, 31), (43, 31), (42, 43), (36, 47), (28, 47), (22, 43)]
    cv.poly(face, lambda x, y: C[0] if y < 38 else C[1])
    # Brow bar
    cv.poly([(18, 29), (46, 29), (45, 34), (19, 34)], lambda x, y: sample_ramp(T, 0.72 - (x - 32) / 48.0))
    if s.visor_glow or s.tier >= 2:
        cv.poly([(23, 36), (30, 36), (29, 39), (24, 39)], lambda x, y: A[4] if x < 27 else acc2)
        cv.poly([(34, 36), (41, 36), (40, 39), (35, 39)], lambda x, y: acc2 if x < 37 else A[4])
    else:
        cv.poly([(23, 36), (41, 36), (40, 39), (24, 39)], lambda x, y: (14, 14, 20, 255))

    # Crown / Circlet / Beret Feather extras
    if s.head_style == "crown":
        for px, py in ((20, 12), (26, 6), (32, 3), (38, 6), (44, 12)):
            cv.poly([(px - 3, 16), (px, py), (px + 3, 16)], lambda x, y: T[4] if y < 11 else T[2])
        cv.disc(32, 14, 2.8, 2.8, A[4])
    elif s.head_style == "circlet":
        cv.disc(32, 22, 3.0, 3.6, A[4])
        cv.p(32, 22, (255, 255, 255, 255))
    elif s.head_style == "beret":
        cv.poly([(38, 18), (52, 6), (55, 11), (43, 21)], lambda x, y: A[4] if y < 12 else acc2)
    elif s.head_style == "abyssal":
        cv.disc(32, 21, 3.2, 2.0, A[4])
        cv.p(32, 21, (18, 10, 30, 255))

    # Top-left metallic shine highlight
    cv.line(22, 16, 26, 25, (255, 255, 255, 220), 1.4)
    return cv.finalize(P[0])


def draw_armor_chestplate(s: armor_defs.ArmorSpec) -> Image.Image:
    cv = HDCanvas(64, 64)
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    acc2 = s.accent2 if s.accent2 else A[4]

    # Back cape / feathered wings / bat wings!
    if s.back_style == "wings":
        for side in (-1, 1):
            wing = [
                (32 + side * 12, 16), (32 + side * 30, 6), (32 + side * 31, 17),
                (32 + side * 27, 25), (32 + side * 29, 34), (32 + side * 22, 42),
                (32 + side * 20, 50), (32 + side * 12, 40),
            ]
            cv.poly(wing, lambda x, y, sd=side: (
                (255, 255, 255, 255) if y < 16 and abs(x - 32) > 22
                else (A[4] if (x + y) % 5 == 0 else sample_ramp(P, 0.72 - y / 95.0))
            ))
    elif s.back_style == "bat_wings":
        for side in (-1, 1):
            bw = [(32 + side * 12, 18), (32 + side * 30, 10), (32 + side * 28, 30),
                  (32 + side * 22, 26), (32 + side * 19, 39), (32 + side * 13, 35)]
            cv.poly(bw, lambda x, y: sample_ramp(C, 0.35 + (32 - abs(x - 32)) / 65.0))
            cv.line(32 + side * 12, 18, 32 + side * 30, 10, T[3], 1.6)
    elif s.back_style == "cape":
        cv.poly([(14, 16), (50, 16), (54, 56), (32, 52), (10, 56)],
                lambda x, y: sample_ramp(C, 0.42 - (x - 32) / 90.0))

    # Torso cuirass
    torso = [(18, 12), (24, 10), (28, 16), (36, 16), (40, 10), (46, 12),
             (48, 30), (44, 53), (38, 56), (26, 56), (20, 53), (16, 30)]
    base_r = C if s.archetype in ("robe", "shadow") else P
    def _body_fill(x: int, y: int) -> RGBA:
        nx = (x - 32) / 16.0
        ny = (y - 34) / 24.0
        t = 0.56 - 0.28 * nx - 0.22 * ny
        # Belt
        if 42 <= y <= 46:
            return sample_ramp(T, 0.65 - 0.25 * nx)
        # Bottom trim
        if y >= 52:
            return sample_ramp(T, 0.55)
        # Vertical center stole/rib
        if abs(x - 32) <= 2 and y > 18:
            return sample_ramp(T, 0.68 - 0.2 * ny)
        return sample_ramp(base_r, max(0.15, min(0.95, t)))

    cv.poly(torso, _body_fill)

    # Bold pauldrons (shoulders)
    for side in (-1, 1):
        px0 = 32 + side * 17
        cv.disc(px0, 20, 9.0, 9.0, P[1])
        cv.disc(px0 - side * 1.0, 18.5, 7.6, 7.2, P[3] if side < 0 else P[2])
        cv.disc(px0 - side * 1.5, 17.0, 4.0, 3.6, T[4] if s.tier >= 2 else P[4])
        # Arm sleeves
        cv.poly([(px0 - 5, 25), (px0 + 5, 25), (px0 + 6, 40), (px0 - 4, 40)],
                lambda x, y: sample_ramp(base_r, 0.5 - (x - 32) / 80.0))

    # Ornate belt buckle
    cv.poly([(28, 41), (36, 41), (36, 47), (28, 47)], lambda x, y: T[4] if x < 32 else T[2])
    cv.disc(32, 44, 2.0, 2.0, A[4])

    # Chest core emblem / glowing rune
    cv.poly([(32, 22), (37, 29), (32, 36), (27, 29)], lambda x, y: A[4] if y < 29 else acc2)
    cv.p(32, 27, (255, 255, 255, 255))
    cv.line(22, 20, 26, 30, (255, 255, 255, 190), 1.3)
    return cv.finalize(P[0])


def draw_armor_leggings(s: armor_defs.ArmorSpec) -> Image.Image:
    cv = HDCanvas(64, 64)
    P, T, A, C = s.primary, s.trim, s.accent, s.cloth
    base_r = C if s.archetype in ("robe", "shadow") else P

    # Waistband + greave legs
    shape = [
        (16, 11), (48, 11), (50, 25), (49, 53), (36, 54), (34, 29),
        (32, 26), (30, 29), (28, 54), (15, 53), (14, 25),
    ]
    def _leg_fill(x: int, y: int) -> RGBA:
        nx = (x - 32) / 18.0
        ny = (y - 32) / 22.0
        if y <= 17:
            return sample_ramp(T, 0.65 - 0.25 * nx)
        if y >= 50:
            return sample_ramp(T, 0.58)
        if 34 <= y <= 39:
            return sample_ramp(T if s.tier >= 2 else P, 0.62 - 0.2 * nx)
        return sample_ramp(base_r, max(0.16, min(0.95, 0.56 - 0.28 * nx - 0.16 * ny)))

    cv.poly(shape, _leg_fill)
    # Center buckle + knee runes
    cv.poly([(28, 10), (36, 10), (36, 18), (28, 18)], lambda x, y: T[4] if x < 32 else T[2])
    cv.disc(32, 14, 2.0, 2.0, A[4])
    if s.tier >= 2:
        for kx in (22, 42):
            cv.poly([(kx, 32), (kx + 3, 36), (kx, 40), (kx - 3, 36)], lambda x, y: A[4] if y < 36 else A[2])
    cv.line(19, 20, 19, 46, (255, 255, 255, 175), 1.3)
    return cv.finalize(P[0])


def draw_armor_boots(s: armor_defs.ArmorSpec) -> Image.Image:
    cv = HDCanvas(64, 64)
    P, T, A = s.primary, s.trim, s.accent
    for side in (-1, 1):
        cx = 32 + side * 14
        boot = [
            (cx - 8, 22), (cx + 8, 22), (cx + 9, 42),
            (cx + (13 if side > 0 else 8), 49),
            (cx + (13 if side > 0 else 8), 54),
            (cx - (8 if side > 0 else 13), 54),
            (cx - (8 if side > 0 else 13), 49),
            (cx - 9, 42),
        ]
        def _bf(x: int, y: int, c_x=cx, sd=side) -> RGBA:
            if y <= 27:
                return sample_ramp(T, 0.7 - (x - c_x) / 22.0)
            if y >= 50:
                return P[0]
            if s.tier >= 2 and 34 <= y <= 37 and abs(x - c_x) <= 2:
                return A[4]
            return sample_ramp(P, 0.56 - (x - c_x) / 24.0 - (y - 38) / 45.0)
        cv.poly(boot, _bf)
        cv.line(cx - 5, 29, cx - 5, 45, (255, 255, 255, 180), 1.2)
    return cv.finalize(P[0])


# ==============================================================================
# MATERIALS / INGOTS / ORES / GEMS / RUNES / RELICS (64×64 HD)
# ==============================================================================

def draw_ingot(r: Ramp, rune: Optional[RGBA] = None) -> Image.Image:
    cv = HDCanvas(64, 64)
    # 3D isometric beveled ingot
    top = [(14, 34), (36, 16), (52, 22), (30, 40)]
    front = [(14, 34), (30, 40), (30, 50), (14, 44)]
    side = [(30, 40), (52, 22), (52, 32), (30, 50)]
    cv.poly(top, lambda x, y: r[4] if (x + y) < 58 else sample_ramp(r, 0.72 + (x - 32) / 120.0))
    cv.poly(front, lambda x, y: sample_ramp(r, 0.50 - (y - 34) / 50.0))
    cv.poly(side, lambda x, y: sample_ramp(r, 0.28 + (x - 30) / 120.0))
    # Specular ridge along top front edge
    cv.line(15, 34, 30, 40, (255, 255, 255, 235), 1.5)
    cv.line(30, 40, 51, 22, r[4], 1.3)
    if rune is not None:
        cv.poly([(33, 24), (38, 28), (33, 32), (28, 28)], lambda x, y: rune)
        cv.p(33, 28, (255, 255, 255, 255))
    return cv.finalize(r[0])


def draw_raw_ore(r: Ramp, stone: Ramp = STEEL, nugget: bool = False) -> Image.Image:
    cv = HDCanvas(64, 64)
    if nugget:
        pts = [(22, 26), (34, 18), (44, 26), (42, 42), (30, 48), (18, 38)]
        cv.poly(pts, lambda x, y: sample_ramp(r, 0.65 - (x - 32) / 40.0 - (y - 32) / 40.0))
        add_sparkle(cv, 28, 26, r[4], 3)
        return cv.finalize(r[0])
    # Rough rock cluster with protruding metallic crystals
    rock = [(14, 32), (20, 18), (38, 15), (50, 26), (52, 42), (40, 52), (20, 50), (11, 42)]
    cv.poly(rock, lambda x, y: sample_ramp(stone, 0.42 - (x - 32) / 55.0 - (y - 32) / 55.0))
    veins = [
        [(18, 24), (27, 17), (31, 26), (22, 31)],
        [(33, 22), (46, 22), (44, 34), (32, 32)],
        [(20, 38), (34, 36), (32, 48), (18, 45)],
        [(38, 39), (49, 36), (45, 48), (35, 46)],
    ]
    for v in veins:
        cv.poly(v, lambda x, y: sample_ramp(r, 0.72 - (x - 32) / 60.0 - (y - 32) / 60.0))
    add_sparkle(cv, 26, 22, r[4], 2)
    add_sparkle(cv, 41, 26, (255, 255, 255, 255), 2)
    return cv.finalize(stone[0])


def draw_gem(r: Ramp, shard: bool = False) -> Image.Image:
    cv = HDCanvas(64, 64)
    cv.glow_halo(32, 32, 18, r[3], 70)
    if shard:
        pts = [(32, 8), (44, 24), (42, 46), (32, 56), (20, 44), (18, 26)]
        cv.poly(pts, lambda x, y: sample_ramp(r, 0.75 - (x - 28) / 38.0 - (y - 26) / 60.0))
        cv.poly([(32, 8), (32, 56), (18, 26)], lambda x, y: sample_ramp(r, 0.85 - (y - 16) / 80.0))
        add_sparkle(cv, 27, 20, (255, 255, 255, 255), 3)
        return cv.finalize(r[0], keep_glow=True)
    # Multi-faceted hexagonal amber/crystal gem
    outer = [(32, 9), (49, 20), (49, 44), (32, 55), (15, 44), (15, 20)]
    cv.poly(outer, lambda x, y: sample_ramp(r, 0.56 - (x - 32) / 48.0 - (y - 32) / 48.0))
    table = [(32, 17), (41, 24), (41, 40), (32, 47), (23, 40), (23, 24)]
    cv.poly(table, lambda x, y: sample_ramp(r, 0.80 - (x - 30) / 55.0 - (y - 30) / 70.0))
    cv.line(23, 24, 32, 17, (255, 255, 255, 245), 1.6)
    add_sparkle(cv, 27, 23, (255, 255, 255, 255), 3)
    return cv.finalize(r[0], keep_glow=True)


def draw_aether_essence() -> Image.Image:
    cv = HDCanvas(64, 64)
    cv.glow_halo(32, 32, 22, CYAN_RUNE[3], 105)
    # Sweeping angel wings around glowing cyan soul-orb
    for side in (-1, 1):
        w = [(32 + side * 8, 30), (32 + side * 26, 14), (32 + side * 27, 24),
             (32 + side * 23, 30), (32 + side * 24, 38), (32 + side * 14, 42)]
        cv.poly(w, lambda x, y: sample_ramp(GOLD if abs(x - 32) < 16 else PLATINUM, 0.78 - y / 90.0))
    cv.disc(32, 32, 12.5, 12.5, CYAN_RUNE[1])
    cv.disc(30.5, 30.5, 10.2, 10.2, CYAN_RUNE[2])
    cv.disc(29.5, 29.0, 7.2, 7.2, CYAN_RUNE[3])
    cv.disc(28.5, 27.5, 3.8, 3.8, (255, 255, 255, 255))
    add_sparkle(cv, 32, 16, GOLD[4], 3)
    return cv.finalize(CYAN_RUNE[0], keep_glow=True)


def draw_rune_stone(glow: Ramp, kind: str) -> Image.Image:
    cv = HDCanvas(64, 64)
    # Beveled carved basalt rune tablet
    tablet = [(17, 13), (32, 8), (47, 13), (51, 32), (48, 51), (32, 56), (16, 51), (13, 32)]
    cv.poly(tablet, lambda x, y: sample_ramp(STEEL, 0.44 - (x - 32) / 60.0 - (y - 32) / 60.0))
    inner = [(21, 17), (32, 13), (43, 17), (46, 32), (43, 47), (32, 51), (21, 47), (18, 32)]
    cv.poly(inner, lambda x, y: sample_ramp(OBSIDIAN, 0.36 - (y - 32) / 90.0))
    cv.glow_halo(32, 32, 16, glow[3], 90)
    if kind == "flame":
        cv.poly([(32, 17), (41, 31), (39, 43), (32, 47), (25, 43), (23, 31)], lambda x, y: glow[3] if y > 26 else glow[4])
        cv.poly([(32, 26), (37, 36), (32, 44), (27, 36)], lambda x, y: (255, 255, 235, 255))
    elif kind == "power":
        cv.line(32, 18, 32, 46, glow[4], 3.2)
        cv.line(22, 34, 42, 34, glow[4], 3.0)
        cv.poly([(32, 17), (39, 27), (25, 27)], lambda x, y: glow[4])
    elif kind == "speed":
        cv.poly([(37, 16), (22, 33), (33, 33), (27, 48), (43, 29), (32, 29)], lambda x, y: glow[4] if y < 32 else glow[3])
    else:  # vitality
        cv.disc(26.5, 28, 6.2, 6.2, glow[4])
        cv.disc(37.5, 28, 6.2, 6.2, glow[4])
        cv.poly([(20.5, 30), (43.5, 30), (32, 46)], lambda x, y: glow[3] if y > 35 else glow[4])
    return cv.finalize(OBSIDIAN[0], keep_glow=True)


def draw_book_guide() -> Image.Image:
    cv = HDCanvas(64, 64)
    # Gilded page block visible on right/bottom
    cv.poly([(16, 13), (48, 10), (52, 48), (20, 54)], lambda x, y: PARCHMENT[4] if x > 45 or y > 48 else OBSIDIAN[2])
    # Rich purple leather cover
    cv.poly([(12, 15), (44, 10), (49, 46), (17, 52)], lambda x, y: sample_ramp(AMETHYST, 0.36 - (x - 30) / 80.0 - (y - 30) / 90.0))
    # Brass corner clasps & spine
    cv.poly([(12, 15), (19, 14), (24, 51), (17, 52)], lambda x, y: sample_ramp(GOLD, 0.45 + (y - 32) / 90.0))
    for cx, cy in ((41, 13), (46, 44)):
        cv.disc(cx, cy, 4.0, 4.0, GOLD[3])
    # Glowing arcane crest star
    cv.glow_halo(33, 31, 11, CYAN_RUNE[3], 95)
    add_sparkle(cv, 33, 31, CYAN_RUNE[4], 6)
    cv.disc(33, 31, 3.0, 3.0, GOLD[4])
    return cv.finalize(OBSIDIAN[0], keep_glow=True)


def draw_map_scroll() -> Image.Image:
    cv = HDCanvas(64, 64)
    cv.poly([(12, 14), (50, 10), (52, 50), (14, 54)], lambda x, y: sample_ramp(PARCHMENT, 0.65 - (x - 32) / 85.0))
    # Green continent & azure sea
    cv.disc(28, 28, 10, 8, EMERALD[2])
    cv.disc(38, 36, 8, 6, EMERALD[3])
    cv.disc(24, 41, 6, 5, CYAN_RUNE[2])
    # Red X treasure mark
    cv.line(35, 22, 43, 30, CRIMSON[3], 2.2)
    cv.line(43, 22, 35, 30, CRIMSON[3], 2.2)
    # Dashed trail
    for t in range(4):
        cv.disc(22 + t * 4, 38 - t * 3, 1.3, 1.3, CRIMSON[1])
    # Rolled edges
    cv.poly([(9, 12), (16, 12), (16, 55), (9, 55)], lambda x, y: sample_ramp(PARCHMENT, 0.5))
    cv.poly([(49, 8), (56, 8), (56, 52), (49, 52)], lambda x, y: sample_ramp(PARCHMENT, 0.5))
    return cv.finalize(PARCHMENT[0])


def draw_class_scroll() -> Image.Image:
    cv = HDCanvas(64, 64)
    cv.poly([(16, 14), (48, 10), (50, 50), (18, 54)], lambda x, y: sample_ramp(PARCHMENT, 0.72 - (y - 32) / 100.0))
    for rx in (12, 48):
        cv.poly([(rx - 2, 10), (rx + 4, 10), (rx + 4, 54), (rx - 2, 54)], lambda x, y: sample_ramp(GOLD, 0.6))
    # Crimson ribbon + wax seal + purple glyph
    cv.line(17, 34, 49, 30, CRIMSON[2], 3.0)
    cv.disc(33, 32, 7.0, 7.0, AMETHYST[2])
    cv.disc(32, 31, 4.5, 4.5, AMETHYST[4])
    add_sparkle(cv, 32, 31, GOLD[4], 4)
    return cv.finalize(PARCHMENT[0])


def draw_dimensional_compass() -> Image.Image:
    cv = HDCanvas(64, 64)
    cv.glow_halo(32, 32, 23, CYAN_RUNE[3], 85)
    # 4 cardinal brass spikes
    for ang in (0, 90, 180, 270):
        rad = math.radians(ang)
        tip = (32 + math.cos(rad) * 28, 32 + math.sin(rad) * 28)
        l = (32 + math.cos(rad + 0.4) * 18, 32 + math.sin(rad + 0.4) * 18)
        r = (32 + math.cos(rad - 0.4) * 18, 32 + math.sin(rad - 0.4) * 18)
        cv.poly([tip, l, r], lambda x, y: GOLD[4] if y < 32 else GOLD[2])
    # Outer ornate gold bezel
    cv.disc(32, 32, 20, 20, GOLD[1])
    cv.disc(32, 32, 18, 18, GOLD[3])
    # Portal vortex dial face
    cv.disc(32, 32, 14.5, 14.5, OBSIDIAN[1])
    cv.disc(32, 32, 11.5, 11.5, AMETHYST[2])
    cv.disc(32, 32, 8.2, 8.2, CYAN_RUNE[3])
    # Compass needle
    cv.poly([(32, 19), (35, 32), (32, 32), (29, 32)], lambda x, y: CRIMSON[4])
    cv.poly([(32, 45), (35, 32), (29, 32)], lambda x, y: PLATINUM[4])
    cv.disc(32, 32, 2.5, 2.5, GOLD[4])
    return cv.finalize(OBSIDIAN[0], keep_glow=True)


def draw_orb(r: Ramp, ring: Ramp) -> Image.Image:
    cv = HDCanvas(64, 64)
    cv.glow_halo(32, 32, 22, r[3], 95)
    # Tilted orbital gold rings
    for deg in range(0, 360, 4):
        rad = math.radians(deg)
        ox = 32 + math.cos(rad) * 23 * 0.85 - math.sin(rad) * 9 * 0.5
        oy = 32 + math.cos(rad) * 23 * 0.45 + math.sin(rad) * 9 * 0.9
        cv.disc(ox, oy, 1.8, 1.8, ring[4] if math.sin(rad) > 0 else ring[2])
    cv.disc(32, 32, 14.5, 14.5, r[1])
    cv.disc(30.5, 30.5, 12.2, 12.2, r[2])
    cv.disc(29.0, 29.0, 8.8, 8.8, r[3])
    cv.disc(27.0, 27.0, 4.5, 4.5, (255, 255, 255, 255))
    add_sparkle(cv, 32, 32, GOLD[4], 3)
    return cv.finalize(OBSIDIAN[0], keep_glow=True)


def draw_rift_crystal() -> Image.Image:
    cv = HDCanvas(64, 64)
    cv.glow_halo(32, 32, 22, AMETHYST[3], 100)
    # Tall central spire + two angled flanking shards
    spires = [
        [(13, 30), (22, 18), (28, 48), (18, 52)],
        [(51, 30), (42, 18), (36, 48), (46, 52)],
        [(32, 6), (43, 24), (40, 52), (32, 58), (24, 52), (21, 24)],
    ]
    for i, sp in enumerate(spires):
        pal = CYAN_RUNE if i == 0 else (AMETHYST if i == 2 else AMETHYST)
        cv.poly(sp, lambda x, y, p=pal: sample_ramp(p, 0.78 - (x - 28) / 42.0 - (y - 26) / 72.0))
    add_sparkle(cv, 30, 18, (255, 255, 255, 255), 4)
    return cv.finalize(OBSIDIAN[0], keep_glow=True)


def draw_eclipse_sigil() -> Image.Image:
    cv = HDCanvas(64, 64)
    cv.glow_halo(32, 32, 24, AMETHYST[3], 105)
    # Golden corona spikes
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        cv.line(32, 32, 32 + math.cos(rad) * 26, 32 + math.sin(rad) * 26, GOLD[4], 2.2)
    cv.disc(32, 32, 17, 17, GOLD[3])
    cv.disc(32, 32, 14, 14, AMETHYST[3])
    # Dark eclipsed center offset for crisp crescent!
    cv.disc(36, 29, 12, 12, OBSIDIAN[0])
    add_sparkle(cv, 22, 38, (255, 255, 255, 255), 3)
    return cv.finalize(OBSIDIAN[0], keep_glow=True)


def draw_amulet(gem: Ramp, kind: str = "ability") -> Image.Image:
    cv = HDCanvas(64, 64)
    # Continuous gold braided chain loop seamlessly meeting the medallion bezel
    for deg in range(180, 361, 3):
        rad = math.radians(deg)
        cx = 32 + math.cos(rad) * 14
        cy = 23 + math.sin(rad) * 13
        cv.disc(cx, cy, 1.9, 1.9, GOLD[4] if (deg // 6) % 2 == 0 else GOLD[2])
    cv.line(18, 23, 25, 34, GOLD[3], 2.6)
    cv.line(46, 23, 39, 34, GOLD[3], 2.6)
    cv.glow_halo(32, 41, 16, gem[3], 95)
    if kind == "companion":
        # Winged golden heart locket
        for side in (-1, 1):
            cv.poly([(32 + side * 8, 38), (32 + side * 22, 28), (32 + side * 20, 42)], lambda x, y: GOLD[4])
        cv.disc(27.5, 37, 6.2, 6.2, gem[3])
        cv.disc(36.5, 37, 6.2, 6.2, gem[3])
        cv.poly([(22, 39), (42, 39), (32, 52)], lambda x, y: gem[2])
    else:
        # Medallion bezel + faceted center jewel
        cv.disc(32, 40, 14.0, 14.0, GOLD[1])
        cv.disc(32, 40, 12.2, 12.2, GOLD[3])
        cv.poly([(32, 29), (41, 40), (32, 51), (23, 40)], lambda x, y: sample_ramp(gem, 0.78 - (x - 30) / 36.0))
    add_sparkle(cv, 29, 36, (255, 255, 255, 255), 3)
    return cv.finalize(GOLD[0], keep_glow=True)


def draw_totem(body: Ramp, eye: Ramp, trim: Ramp) -> Image.Image:
    cv = HDCanvas(64, 64)
    # Outstretched feathered arms
    cv.poly([(8, 26), (56, 26), (52, 36), (12, 36)], lambda x, y: sample_ramp(trim, 0.68 - (x - 32) / 60.0))
    # Carved central column
    cv.poly([(21, 12), (43, 12), (41, 54), (23, 54)], lambda x, y: sample_ramp(body, 0.56 - (x - 32) / 48.0 - (y - 32) / 90.0))
    # Crest crown
    cv.poly([(19, 10), (32, 5), (45, 10), (43, 16), (21, 16)], lambda x, y: sample_ramp(trim, 0.7))
    # Glowing eyes
    cv.glow_halo(32, 22, 12, eye[3], 80)
    cv.disc(27, 22, 3.0, 2.4, eye[4])
    cv.disc(37, 22, 3.0, 2.4, eye[4])
    # Chest glyph bands
    cv.line(25, 38, 39, 38, trim[4], 2.0)
    cv.line(26, 45, 38, 45, eye[3], 2.0)
    return cv.finalize(body[0], keep_glow=True)


def draw_quick_cast(slot: int) -> Image.Image:
    cv = HDCanvas(64, 64)
    bg = ramp("#06182c", "#0f3359", "#185994", "#2fa0e8", "#a8eeff") if slot == 1 else ramp("#1e0830", "#45156b", "#7526b3", "#c454ff", "#f5d4ff")
    accent = CYAN_RUNE if slot == 1 else IGNIS
    cv.glow_halo(32, 32, 24, accent[3], 85)
    cv.disc(32, 32, 24, 24, GOLD[1])
    cv.disc(32, 32, 22, 22, GOLD[3])
    cv.disc(32, 32, 18.5, 18.5, bg[1])
    cv.disc(31, 31, 16.0, 16.0, bg[2])
    # Crisp glowing lightning / twin-spark rune
    if slot == 1:
        cv.poly([(36, 15), (21, 34), (32, 34), (27, 49), (44, 29), (33, 29)], lambda x, y: accent[4] if y < 32 else GOLD[4])
    else:
        add_sparkle(cv, 26, 26, accent[4], 8)
        add_sparkle(cv, 38, 38, GOLD[4], 7)
        cv.disc(32, 32, 4.5, 4.5, (255, 255, 255, 255))
    return cv.finalize(bg[0], keep_glow=True)


# ==============================================================================
# BUILD ALL 182 ITEM TEXTURES
# ==============================================================================

def build_item_texture(item_id: str, spec_lookup: Dict[str, Tuple[armor_defs.ArmorSpec, str]]) -> Image.Image:
    # 1. All 111 Armor Pieces
    if item_id in spec_lookup:
        s, slot = spec_lookup[item_id]
        if slot == "helmet":
            return draw_armor_helmet(s)
        elif slot == "chestplate":
            return draw_armor_chestplate(s)
        elif slot == "leggings":
            return draw_armor_leggings(s)
        elif slot == "boots":
            return draw_armor_boots(s)

    # 2. Standalone Melee Weapons (16) — ALL full-size 16×16 true pixel-art → 4× NEAREST 64×64!
    if item_id == "aco_sword":
        return draw_pixel_weapon(GRID_SWORD_CLASSIC, STEEL, BRONZE, LEATHER, AMBER)
    if item_id == "mithril_sword":
        return draw_pixel_weapon(GRID_SWORD_WINGED, PLATINUM, GOLD, DARK_WOOD, CYAN_RUNE)
    if item_id == "adamantita_sword":
        return draw_pixel_weapon(GRID_SWORD_GREATSWORD, ADAMANTITA_ORE_R, OBSIDIAN, DARK_WOOD, AMETHYST, AMETHYST)
    if item_id == "ignis_greatsword":
        return draw_pixel_weapon(GRID_SWORD_IGNIS, ramp("#240c0a", "#4a1b16", "#7a2c22", "#b8432a", "#ff8c42"),
                                 IGNIS, DARK_WOOD, IGNIS, IGNIS)
    if item_id == "celestial_blade":
        return draw_pixel_weapon(GRID_SWORD_CELESTIAL, PLATINUM, GOLD, CYAN_RUNE, CYAN_RUNE, CYAN_RUNE)
    if item_id == "aether_lance":
        return draw_pixel_weapon(GRID_LANCE_AETHER, CYAN_RUNE, GOLD, BRONZE, PLATINUM, CYAN_RUNE)
    if item_id == "runeblade":
        return draw_pixel_weapon(GRID_SWORD_RUNEBLADE, OBSIDIAN, GOLD, DARK_WOOD, AMETHYST, CYAN_RUNE)
    if item_id == "lamina_do_abismo":
        return draw_pixel_weapon(GRID_SWORD_ABYSS_CURVED, OBSIDIAN, SILVER, OBSIDIAN, CYAN_RUNE, AMETHYST)
    if item_id == "machado_do_guerreiro":
        return draw_pixel_weapon(GRID_AXE_CRESCENT, PLATINUM, GOLD, WOOD, CYAN_RUNE, CYAN_RUNE)
    if item_id == "aco_axe":
        return draw_pixel_weapon(GRID_AXE_BROAD, STEEL, BRONZE, WOOD, AMBER, AMBER)
    if item_id == "mithril_axe":
        return draw_pixel_weapon(GRID_AXE_WINGED, SILVER, GOLD, DARK_WOOD, CYAN_RUNE, CYAN_RUNE)
    if item_id == "adamantita_axe":
        return draw_pixel_weapon(GRID_AXE_LABRYS, OBSIDIAN, ADAMANTITA_ORE_R, DARK_WOOD, AMETHYST, AMETHYST)
    if item_id == "ignis_battleaxe":
        return draw_pixel_weapon(GRID_AXE_IGNIS, ramp("#240c0a", "#4a1a14", "#8a291a", "#c9421e", "#ff9e38"),
                                 GOLD, DARK_WOOD, IGNIS, IGNIS)
    if item_id == "martelo_do_paladino":
        return draw_pixel_weapon(GRID_HAMMER_ROYAL, SILVER, GOLD, WOOD, AMBER, AMBER)
    if item_id == "adaga_do_assassino":
        return draw_pixel_weapon(GRID_DAGGER_CURVED, STEEL, OBSIDIAN, LEATHER, CYAN_RUNE, CYAN_RUNE)
    if item_id == "punhal_carmesim":
        return draw_pixel_weapon(GRID_DAGGER_SERRATED, CRIMSON, GOLD, DARK_WOOD, CRIMSON, CRIMSON)

    # 3. Standalone Arcane / Ranged / Forge Handhelds (6)
    if item_id == "mage_staff":
        return draw_staff(WOOD, GOLD, CYAN_RUNE, dark=False, tier=2)
    if item_id == "cajado_sombrio":
        return draw_staff(DARK_WOOD, OBSIDIAN, AMETHYST, dark=True, tier=3)
    if item_id == "varinha_simples":
        return draw_staff(WOOD, GOLD, ADAMANTITA_ORE_R, wand=True, tier=1)
    if item_id == "twilight_bow":
        return draw_bow(DARK_WOOD, SILVER, PLATINUM[4], AMETHYST, tier=3)
    if item_id == "lira_do_bardo":
        return draw_lute(GOLD, AMBER, PLATINUM[4], CYAN_RUNE, tier=3)
    if item_id == "runic_hammer":
        return draw_pixel_weapon(GRID_HAMMER_RUNIC, PLATINUM, GOLD, WOOD, CYAN_RUNE, CYAN_RUNE)

    # 4. All 24 Class Weapons (8 classes × 3 tiers, progressive luxury T1 → T2 → T3!)
    if item_id.endswith("_arma"):
        parts = item_id.split("_")
        cls, t_str = parts[0], parts[1]
        tier = int(t_str)
        s = armor_defs.build_specs()
        s_map = {sp.set_id: sp for sp in s}
        sp = s_map[f"{cls}_{tier}"]
        if cls == "guerreiro":
            # PERMANENT FIX: Guerreiro uses unmistakable Battle-Axes (NEVER swords)!
            if tier == 1:
                return draw_pixel_weapon(GRID_AXE_BEARDED, STEEL, BRONZE, WOOD, AMBER, BRONZE)
            if tier == 2:
                return draw_pixel_weapon(GRID_AXE_BERSERKER, STEEL, BRONZE, DARK_WOOD, CRIMSON, CRIMSON)
            return draw_pixel_weapon(GRID_AXE_LABRYS, OBSIDIAN, GOLD, DARK_WOOD, CRIMSON, GOLD)
        if cls == "paladino":
            # PERMANENT FIX: Paladino uses unmistakable Warhammers (NEVER swords)!
            if tier == 1:
                return draw_pixel_weapon(GRID_HAMMER_HEAVY, STEEL, BRONZE, WOOD, AMBER, AMBER)
            if tier == 2:
                return draw_pixel_weapon(GRID_HAMMER_HEAVY, SILVER, GOLD, WOOD, CYAN_RUNE, CYAN_RUNE)
            return draw_pixel_weapon(GRID_HAMMER_ROYAL, PLATINUM, GOLD, DARK_WOOD, CYAN_RUNE, GOLD)
        if cls == "assassino":
            dag_grid = GRID_DAGGER_SLEEK if tier == 1 else (GRID_DAGGER_CURVED if tier == 2 else GRID_DAGGER_SERRATED)
            return draw_pixel_weapon(dag_grid, sp.primary if tier == 3 else STEEL, sp.trim, OBSIDIAN, sp.accent, sp.accent)
        if cls == "vampiro":
            dag_grid = GRID_DAGGER_SLEEK if tier == 1 else (GRID_DAGGER_CURVED if tier == 2 else GRID_DAGGER_SERRATED)
            return draw_pixel_weapon(dag_grid, CRIMSON if tier >= 2 else sp.primary, GOLD if tier == 3 else sp.trim,
                                     DARK_WOOD, sp.accent, CRIMSON)
        if cls == "mago":
            return draw_staff(WOOD if tier == 1 else (DARK_WOOD if tier == 2 else GOLD), sp.trim, sp.accent, dark=False, tier=tier)
        if cls == "bruxo":
            return draw_staff(DARK_WOOD if tier < 3 else OBSIDIAN, sp.trim, sp.accent, dark=True, tier=tier)
        if cls == "arqueiro":
            return draw_bow(WOOD if tier == 1 else sp.primary, sp.trim, PLATINUM[4], sp.accent, tier=tier)
        if cls == "bardo":
            return draw_lute(sp.primary if tier >= 2 else BRONZE, sp.trim, PLATINUM[4], sp.accent, tier=tier)

    # 5. Ores / Ingots / Raw / Gems (11)
    if item_id == "aco_ingot": return draw_ingot(BRONZE)
    if item_id == "mithril_ingot": return draw_ingot(PLATINUM, CYAN_RUNE[4])
    if item_id == "adamantita_ingot": return draw_ingot(ADAMANTITA_ORE_R, AMETHYST[4])
    if item_id == "ignis_ingot": return draw_ingot(IGNIS, (255, 245, 195, 255))
    if item_id == "raw_aco": return draw_raw_ore(BRONZE, STEEL)
    if item_id == "raw_mithril": return draw_raw_ore(CYAN_RUNE, STEEL)
    if item_id == "raw_adamantita": return draw_raw_ore(ADAMANTITA_ORE_R, OBSIDIAN)
    if item_id == "mithril_nugget": return draw_raw_ore(PLATINUM, STEEL, nugget=True)
    if item_id == "ambar": return draw_gem(AMBER)
    if item_id == "ignis_shard": return draw_gem(IGNIS, shard=True)
    if item_id == "aether_essence": return draw_aether_essence()

    # 6. Runes (4)
    if item_id == "rune_flame": return draw_rune_stone(IGNIS, "flame")
    if item_id == "rune_power": return draw_rune_stone(CRIMSON, "power")
    if item_id == "rune_speed": return draw_rune_stone(CYAN_RUNE, "speed")
    if item_id == "rune_vitality": return draw_rune_stone(EMERALD, "vitality")

    # 7. Relics / Tomes / Scrolls / Compasses / Amulets / Totems / Emblems (14)
    if item_id == "aetheria_guide": return draw_book_guide()
    if item_id == "aetheria_map": return draw_map_scroll()
    if item_id == "class_scroll": return draw_class_scroll()
    if item_id == "dimensional_compass": return draw_dimensional_compass()
    if item_id == "animator_orb": return draw_orb(AMETHYST, GOLD)
    if item_id == "rift_crystal": return draw_rift_crystal()
    if item_id == "eclipse_sigil": return draw_eclipse_sigil()
    if item_id == "ability_amulet": return draw_amulet(AMETHYST, "ability")
    if item_id == "companion_charm": return draw_amulet(GOLD, "companion")
    if item_id == "performance_charm": return draw_amulet(CYAN_RUNE, "ability")
    if item_id == "ancestral_totem": return draw_totem(BRONZE, EMERALD, GOLD)
    if item_id == "umbral_totem": return draw_totem(OBSIDIAN, AMETHYST, GOLD)
    if item_id == "quick_cast_1": return draw_quick_cast(1)
    if item_id == "quick_cast_2": return draw_quick_cast(2)

    raise ValueError(f"Unhandled item texture ID: {item_id}")


# ==============================================================================
# 256×128 (4× HD) WORN 3D ARMOR UPGRADER (EXACT VANILLA HUMANOID UV LAYOUT)
# ==============================================================================

def _is_armor_face(x: int, y: int) -> bool:
    """Return True if (x,y) in 64×32 vanilla armor UV lies inside any standard part box."""
    # head (0..31, 0..15), hat (32..63, 0..15)
    # leg (0..15, 16..31), body (16..39, 16..31), arm (40..55, 16..31)
    return (0 <= x < 64 and 0 <= y < 16) or (0 <= x < 56 and 16 <= y < 32)


def upgrade_armor_to_hd(src_img: Image.Image, spec: armor_defs.ArmorSpec, is_leggings: bool) -> Image.Image:
    """Upgrade a 64×32 humanoid/leggings UV texture to crisp 256×128 RGBA (4× HD).

    Preserves 100% of existing UV coordinates, silhouettes (wings, horns, crowns, hoods,
    halos, capes, quivers, bat wings, visors), and distinct palettes while adding genuine
    4× sub-pixel detail:
      - Edge-aware bevel highlights & contact shadows on every panel & trim boundary
      - Corner chamfer rounding on curved overlays (wings, horns, hoods)
      - Archetype micro-textures (brushed plate sheen, rivets, chainmail joints, twill cloth,
        leather stitching, feathered wing barbs, filigree borders)
      - Soft sub-pixel luminous glow around glowing accent rune pixels!
    """
    src = src_img.convert("RGBA")
    assert src.size == (64, 32), f"Expected 64x32 armor source for {spec.set_id}, got {src.size}"
    spx = src.load()

    dst = Image.new("RGBA", (256, 128), (0, 0, 0, 0))
    dpx = dst.load()

    acc_base = spec.accent[2]
    acc_hi = spec.accent[4]

    def is_glow_pixel(c: RGBA) -> bool:
        if c[3] == 0:
            return False
        return dist_rgb(c, acc_base) < 62 or dist_rgb(c, spec.accent[3]) < 52 or (
            spec.accent2 is not None and dist_rgb(c, spec.accent2) < 48
        )

    for y in range(32):
        for x in range(64):
            c = spx[x, y]
            if c[3] == 0:
                continue

            # Neighbors in 64×32 grid for bevel & material edge detection
            n_up = spx[x, y - 1] if y > 0 else (0, 0, 0, 0)
            n_dn = spx[x, y + 1] if y < 31 else (0, 0, 0, 0)
            n_lf = spx[x - 1, y] if x > 0 else (0, 0, 0, 0)
            n_rt = spx[x + 1, y] if x < 63 else (0, 0, 0, 0)

            cl = lum(c)
            top_edge = n_up[3] == 0 or dist_rgb(c, n_up) > 38
            bot_edge = n_dn[3] == 0 or dist_rgb(c, n_dn) > 38
            lft_edge = n_lf[3] == 0 or dist_rgb(c, n_lf) > 38
            rgt_edge = n_rt[3] == 0 or dist_rgb(c, n_rt) > 38

            glow_here = is_glow_pixel(c) and cl > 110
            near_glow = (
                is_glow_pixel(n_up) or is_glow_pixel(n_dn) or is_glow_pixel(n_lf) or is_glow_pixel(n_rt)
            )

            # Decide micro-texture style by region & archetype
            in_hat_overlay = x >= 32 and y < 16
            in_joint_band = is_leggings or (25 <= y <= 27 and 16 <= x < 40) or (26 <= y <= 28 and 40 <= x < 56)
            is_plate = spec.archetype in ("plate", "mithril", "volcanic", "winged", "runic", "abyssal")
            is_cloth = spec.archetype in ("robe", "shadow", "ranger", "bard", "vampire")

            for sy in range(4):
                for sx in range(4):
                    hx_i = x * 4 + sx
                    hy_i = y * 4 + sy

                    # Gentle 1px corner chamfering on floating transparent outer overlay corners
                    if in_hat_overlay:
                        if sx == 0 and sy == 0 and n_up[3] == 0 and n_lf[3] == 0:
                            continue
                        if sx == 3 and sy == 0 and n_up[3] == 0 and n_rt[3] == 0:
                            continue
                        if sx == 0 and sy == 3 and n_dn[3] == 0 and n_lf[3] == 0:
                            continue
                        if sx == 3 and sy == 3 and n_dn[3] == 0 and n_rt[3] == 0:
                            continue

                    out = c

                    if glow_here:
                        # Crisp luminous rune core: brighten center 2×2 sub-pixels!
                        if 1 <= sx <= 2 and 1 <= sy <= 2:
                            out = mix(c, (255, 255, 255, 255), 0.34)
                        elif sy == 0 or sx == 0:
                            out = mix(c, acc_hi, 0.22)
                        else:
                            out = shade(c, 0.90)
                    else:
                        # 1. Surface micro-detail
                        if is_plate:
                            # Brushed metallic sheen + diagonal glint + crisp panel seams
                            brushed = 1.0 + (0.045 if (hy_i % 2 == 0) else -0.025)
                            diag_glint = 0.055 if ((hx_i + hy_i) % 11 in (0, 1)) else 0.0
                            out = shade(out, brushed + diag_glint)
                            # Microscopic chainmail weave on joints/leggings inner shadows
                            if in_joint_band and cl < 115:
                                ring = (hx_i + hy_i) % 2 == 0 and ((hx_i % 4 == 0) or (hy_i % 4 == 0))
                                out = shade(out, 1.16 if ring else 0.88)
                            # Tiny metallic corner rivets on flat armor trim edges
                            if spec.tier >= 2 and sy == 1 and sx == 1 and (x + y) % 3 == 0 and 20 <= y <= 31 and cl > 65:
                                if (top_edge and lft_edge) or (bot_edge and rgt_edge):
                                    out = mix(out, (255, 255, 255, 255), 0.25)
                        elif is_cloth:
                            # Diagonal twill fabric / feather barbs / leather grain
                            twill = 1.0 + (0.055 if ((hx_i - hy_i) % 4 == 0) else -0.025)
                            out = shade(out, twill)
                            if (spec.archetype == "ranger" or spec.back_style == "wings") and ((hx_i + hy_i) % 6 == 0):
                                out = shade(out, 1.07)

                        # 2. Sub-pixel glowing rune bounce into adjacent opaque pixels
                        if near_glow and not glow_here:
                            if (sx == 0 and is_glow_pixel(n_lf)) or (sx == 3 and is_glow_pixel(n_rt)) or \
                               (sy == 0 and is_glow_pixel(n_up)) or (sy == 3 and is_glow_pixel(n_dn)):
                                out = mix(out, acc_base, 0.22)

                        # 3. Edge-aware bevel highlights (top/left) & deep contact shadows (bottom/right)
                        if top_edge and sy == 0:
                            out = mix(out, (255, 255, 255, 255), 0.16 if n_up[3] == 0 else 0.10)
                        if lft_edge and sx == 0:
                            out = mix(out, (255, 255, 255, 255), 0.12 if n_lf[3] == 0 else 0.07)
                        if bot_edge and sy == 3:
                            out = shade(out, 0.72 if n_dn[3] == 0 else 0.80)
                        if rgt_edge and sx == 3:
                            out = shade(out, 0.76 if n_rt[3] == 0 else 0.84)

                    dpx[hx_i, hy_i] = (out[0], out[1], out[2], 255)

    return clean_alpha(dst)


# ==============================================================================
# 32×32 HD BLOCK TEXTURES (UPGRADE 6 LEGACY 16×16 → ALL 14 BLOCKS 32×32!)
# ==============================================================================

def _tileable_stone(size: int, base: Ramp, seed: int) -> Image.Image:
    rng = random.Random(seed)
    img = Image.new("RGBA", (size, size), base[2])
    px = img.load()
    # Multi-scale tileable stone strata & pebble grain
    grid = [[rng.uniform(-1.0, 1.0) for _ in range(size)] for _ in range(size)]
    for y in range(size):
        strata = math.sin(y * (2.0 * math.pi / size) * 3.0) * 0.18
        for x in range(size):
            n = (
                grid[y][x] * 0.35
                + grid[y][(x + 1) % size] * 0.16
                + grid[(y + 1) % size][x] * 0.16
                + grid[y][(x - 1) % size] * 0.16
                + grid[(y - 1) % size][x] * 0.16
                + strata
            )
            t = max(0.08, min(0.76, 0.42 + n * 0.32))
            px[x, y] = sample_ramp(base, t)
    # Subtle recessed mortar cracks
    for _ in range(7):
        sx, sy = rng.randrange(size), rng.randrange(size)
        for step in range(rng.randint(3, 6)):
            px[(sx + step) % size, sy] = base[1]
            if step % 2 == 1:
                px[(sx + step) % size, (sy + 1) % size] = sample_ramp(base, 0.62)
    return img


def _draw_ore_block(stone: Ramp, vein: Ramp, seed: int, glow: bool = False) -> Image.Image:
    img = _tileable_stone(32, stone, seed)
    px = img.load()
    rng = random.Random(seed * 31 + 7)
    # Organic varied multi-scale ore clusters (distinct layout per mineral!)
    clusters = []
    anchors = [(7, 7), (22, 6), (15, 17), (26, 23), (5, 23), (19, 27)]
    rng.shuffle(anchors)
    for idx, (ax, ay) in enumerate(anchors[: 5 + (seed % 2)]):
        ox = (ax + rng.randint(-2, 2)) % 32
        oy = (ay + rng.randint(-2, 2)) % 32
        pts = set()
        rx, ry = rng.randint(2, 3), rng.randint(1, 3)
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if abs(dx) / max(1, rx) + abs(dy) / max(1, ry) <= 1.25 + rng.uniform(-0.25, 0.25):
                    pts.add((ox + dx, oy + dy))
        if len(pts) >= 5:
            clusters.append(pts)
    for pset in clusters:
        # Deep recessed stone pocket around each ore cluster
        for x, y in pset:
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = (x + ox) % 32, (y + oy) % 32
                if (nx, ny) not in pset:
                    px[nx, ny] = mix(stone[0], stone[1], 0.5) if not glow else mix(stone[1], vein[1], 0.28)
        # Beveled crystal facet pixels
        for x, y in pset:
            wx, wy = x % 32, y % 32
            up = (x, y - 1) in pset
            lf = (x - 1, y) in pset
            dn = (x, y + 1) in pset
            rt = (x + 1, y) in pset
            if not up and not lf:
                px[wx, wy] = (255, 255, 255, 255)
            elif not up or not lf:
                px[wx, wy] = vein[4]
            elif not dn or not rt:
                px[wx, wy] = vein[1]
            else:
                px[wx, wy] = vein[2] if (x + y) % 2 == 0 else vein[3]
    return clean_alpha(img)


def build_block_mithril() -> Image.Image:
    """Luxurious gleaming silver-platinum architectural block with cyan rune border."""
    img = Image.new("RGBA", (32, 32), PLATINUM[2])
    px = img.load()
    for y in range(32):
        for x in range(32):
            # Brushed sheen diagonally across block face
            t = 0.52 + 0.16 * math.sin((x + y) * 0.14) + (0.04 if y % 2 == 0 else -0.02)
            # Outer beveled frame
            if x == 0 or y == 0:
                px[x, y] = PLATINUM[4]
            elif x == 31 or y == 31:
                px[x, y] = PLATINUM[0]
            elif x == 1 or y == 1:
                px[x, y] = PLATINUM[3]
            elif x == 30 or y == 30:
                px[x, y] = PLATINUM[1]
            # Glowing recessed cyan rune channel
            elif x in (3, 28) and 3 <= y <= 28 or y in (3, 28) and 3 <= x <= 28:
                px[x, y] = CYAN_RUNE[4] if (x + y) % 4 == 0 else CYAN_RUNE[3]
            elif x in (4, 27) and 4 <= y <= 27 or y in (4, 27) and 4 <= x <= 27:
                px[x, y] = PLATINUM[0]
            # Center diamond crest inlay
            elif abs(x - 15.5) + abs(y - 15.5) <= 6.2:
                d = abs(x - 15.5) + abs(y - 15.5)
                px[x, y] = (255, 255, 255, 255) if d < 2.2 else (CYAN_RUNE[4] if d < 4.5 else GOLD[3])
            else:
                px[x, y] = sample_ramp(PLATINUM, max(0.25, min(0.95, t)))
    # Corner rivets
    for rx, ry in ((2, 2), (29, 2), (2, 29), (29, 29)):
        px[rx, ry] = GOLD[4]
    return clean_alpha(img)


def build_block_runestone() -> Image.Image:
    """Ancient carved obsidian-violet temple runestone with glowing cyan arcane circle."""
    img = _tileable_stone(32, OBSIDIAN, 404)
    px = img.load()
    for y in range(32):
        for x in range(32):
            if x in (0, 31) or y in (0, 31):
                px[x, y] = OBSIDIAN[0]
            elif x == 1 or y == 1:
                px[x, y] = OBSIDIAN[3]
            elif x == 30 or y == 30:
                px[x, y] = OBSIDIAN[1]
            # Carved inner rune ring
            dx = x - 15.5
            dy = y - 15.5
            r = math.hypot(dx, dy)
            md = abs(dx) + abs(dy)
            if 9.2 <= r <= 10.6:
                px[x, y] = CYAN_RUNE[4] if r < 9.9 else CYAN_RUNE[3]
            elif 7.2 <= md <= 8.3:
                px[x, y] = AMETHYST[4] if md < 7.8 else AMETHYST[3]
            elif md < 2.5:
                px[x, y] = (255, 255, 255, 255)
            elif (abs(dx) < 0.7 and 4 <= r <= 10) or (abs(dy) < 0.7 and 4 <= r <= 10):
                px[x, y] = CYAN_RUNE[3]
            elif 10.6 < r <= 12.2:
                px[x, y] = mix(px[x, y], CYAN_RUNE[2], 0.28)
    for rx, ry in ((3, 3), (28, 3), (3, 28), (28, 28)):
        px[rx, ry] = CYAN_RUNE[3]
        px[rx, ry + (1 if ry < 16 else -1)] = OBSIDIAN[0]
    return clean_alpha(img)


LEGACY_16_BLOCKS = {
    "ambar_ore": lambda: _draw_ore_block(ramp("#1c1c1e", "#4f4f54", "#7a7a80", "#9e9ea6", "#c4c4cc"), AMBER, 101, glow=True),
    "aco_ore": lambda: _draw_ore_block(ramp("#1c1c1e", "#4f4f54", "#7a7a80", "#9e9ea6", "#c4c4cc"), BRONZE, 102),
    "mithril_ore": lambda: _draw_ore_block(ramp("#1a2029", "#465263", "#707f94", "#98a7bd", "#c2cee0"), CYAN_RUNE, 103, glow=True),
    "adamantita_ore": lambda: _draw_ore_block(ramp("#100f17", "#2e2d3b", "#4b4a5e", "#6b6982", "#8e8ca8"), ADAMANTITA_ORE_R, 104, glow=True),
    "mithril_block": build_block_mithril,
    "runestone_block": build_block_runestone,
}


# ==============================================================================
# SHOWCASE PREVIEW RENDERER (FRONT+BACK ARMORS + 64×64 ITEMS + 32×32 BLOCKS)
# ==============================================================================

def _crop_part(tex: Image.Image, x: int, y: int, w: int, h: int, scale: int = 4) -> Image.Image:
    return tex.crop((x * scale, y * scale, (x + w) * scale, (y + h) * scale))


def _render_worn_preview(h_img: Image.Image, l_img: Image.Image, back: bool = False, scale: int = 4) -> Image.Image:
    """Assemble crisp front or back worn armor preview directly from 256×128 UV textures."""
    # Canvas 16×32 vanilla units = 64×128 px @ scale=4
    out = Image.new("RGBA", (20 * scale, 34 * scale), (0, 0, 0, 0))

    def paste_at(src: Image.Image, sx: int, sy: int, sw: int, sh: int, dx: int, dy: int, flip_x: bool = False):
        part = _crop_part(src, sx, sy, sw, sh, scale)
        if flip_x:
            part = part.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        out.alpha_composite(part, (dx * scale, dy * scale))

    if not back:
        # Head + Hat
        paste_at(h_img, 8, 8, 8, 8, 6, 1)
        paste_at(h_img, 40, 8, 8, 8, 6, 1)
        # Body (legs layer first, then chest overlay)
        paste_at(l_img, 20, 20, 8, 12, 6, 9)
        paste_at(h_img, 20, 20, 8, 12, 6, 9)
        # Arms
        paste_at(h_img, 44, 20, 4, 12, 2, 9)
        paste_at(h_img, 44, 20, 4, 12, 14, 9, flip_x=True)
        # Legs + Boots
        paste_at(l_img, 4, 20, 4, 12, 6, 21)
        paste_at(l_img, 4, 20, 4, 12, 10, 21, flip_x=True)
        paste_at(h_img, 4, 20, 4, 12, 6, 21)
        paste_at(h_img, 4, 20, 4, 12, 10, 21, flip_x=True)
    else:
        paste_at(h_img, 24, 8, 8, 8, 6, 1)
        paste_at(h_img, 56, 8, 8, 8, 6, 1)
        paste_at(l_img, 32, 20, 8, 12, 6, 9)
        paste_at(h_img, 32, 20, 8, 12, 6, 9)
        paste_at(h_img, 52, 20, 4, 12, 2, 9)
        paste_at(h_img, 52, 20, 4, 12, 14, 9, flip_x=True)
        paste_at(l_img, 12, 20, 4, 12, 6, 21)
        paste_at(l_img, 12, 20, 4, 12, 10, 21, flip_x=True)
        paste_at(h_img, 12, 20, 4, 12, 6, 21)
        paste_at(h_img, 12, 20, 4, 12, 10, 21, flip_x=True)
    return out


def render_showcase(out_path: Path) -> Path:
    W, H = 1920, 1180
    bg = Image.new("RGBA", (W, H), hx("#0d0b14"))
    dr = ImageDraw.Draw(bg)

    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
        font_lbl = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except Exception:
        font_title = font_sub = font_lbl = ImageFont.load_default()

    # Header banner
    dr.rectangle([0, 0, W, 86], fill=hx("#161124"))
    dr.line([(0, 86), (W, 86)], fill=hx("#d49820"), width=3)
    dr.text((34, 20), "AETHERIA RPG v4.3 — ULTRA-HD EQUIPMENT, ARMORS & BLOCKS SHOWCASE", fill=hx("#fae06c"), font=font_title)
    dr.text((34, 56), "182 Itens 64×64 HD (45° Handheld)   •   31 Armaduras 3D 256×128 (62 PNGs 4× HD)   •   14 Blocos 32×32 HD   •   Sodium 0.6.13 Mipmap-Clean", fill=hx("#9ef2ff"), font=font_sub)

    # Row 1: 12 Featured 64×64 Melee Weapons
    dr.text((34, 104), "ARMAS CORPO A CORPO 64×64 HD (Diagonal Clássica 45° — minecraft:item/handheld)", fill=hx("#e8d7b0"), font=font_sub)
    melee = [
        "aco_sword", "mithril_sword", "adamantita_sword", "ignis_greatsword",
        "celestial_blade", "aether_lance", "runeblade", "lamina_do_abismo",
        "machado_do_guerreiro", "martelo_do_paladino", "adaga_do_assassino", "punhal_carmesim",
    ]
    for i, wid in enumerate(melee):
        x0 = 34 + i * 154
        y0 = 134
        dr.rounded_rectangle([x0, y0, x0 + 142, y0 + 146], radius=10, fill=hx("#171321"), outline=hx("#3f335c"), width=2)
        im = Image.open(ITEM_DIR / f"{wid}.png").resize((112, 112), Image.Resampling.NEAREST)
        bg.alpha_composite(im, (x0 + 15, y0 + 8))
        short = wid.replace("_do_", " ").replace("_", " ")[:18]
        dr.text((x0 + 8, y0 + 124), short, fill=hx("#cfc8e0"), font=font_lbl)

    # Row 2: Class Weapons + Staves + Bows + Lute + Runic Hammer + Relics
    dr.text((34, 298), "CAJADOS, ARCOS, LIRA, MARTELO RÚNICO & ESCALADA T1 → T3", fill=hx("#e8d7b0"), font=font_sub)
    row2 = [
        "guerreiro_1_arma", "guerreiro_2_arma", "guerreiro_3_arma",
        "mago_1_arma", "mago_3_arma", "bruxo_3_arma",
        "arqueiro_3_arma", "bardo_3_arma", "lira_do_bardo",
        "twilight_bow", "cajado_sombrio", "runic_hammer",
    ]
    for i, wid in enumerate(row2):
        x0 = 34 + i * 154
        y0 = 328
        dr.rounded_rectangle([x0, y0, x0 + 142, y0 + 146], radius=10, fill=hx("#171321"), outline=hx("#3f335c"), width=2)
        im = Image.open(ITEM_DIR / f"{wid}.png").resize((112, 112), Image.Resampling.NEAREST)
        bg.alpha_composite(im, (x0 + 15, y0 + 8))
        short = wid.replace("_arma", "").replace("_", " ")[:18]
        dr.text((x0 + 8, y0 + 124), short, fill=hx("#cfc8e0"), font=font_lbl)

    # Row 3: 10 Worn 3D Armors (256×128 front preview + crisp icon!)
    dr.text((34, 492), "ARMADURAS 3D VESTIDAS 256×128 (4× HD — UV Vanilla Exato: Frente & Costas)", fill=hx("#e8d7b0"), font=font_sub)
    show_armors = [
        ("mithril", "mithril_chestplate"),
        ("aco", "aco_chestplate"),
        ("adamantita", "adamantita_chestplate"),
        ("runica", "runica_chestplate"),
        ("aether_wings", "aether_wings_chestplate"),
        ("abismo", "elmo_do_abismo"),
        ("guerreiro_3", "guerreiro_3_peitoral"),
        ("paladino_3", "paladino_3_peitoral"),
        ("mago_3", "mago_3_peitoral"),
        ("vampiro_3", "vampiro_3_peitoral"),
        ("assassino_3", "assassino_3_peitoral"),
        ("arqueiro_3", "arqueiro_3_peitoral"),
    ]
    for i, (sid, icon_id) in enumerate(show_armors):
        x0 = 34 + i * 154
        y0 = 522
        dr.rounded_rectangle([x0, y0, x0 + 142, y0 + 278], radius=10, fill=hx("#171321"), outline=hx("#4d3e70"), width=2)
        hi = Image.open(HUMANOID_DIR / f"{sid}.png")
        li = Image.open(LEGGINGS_DIR / f"{sid}.png")
        front = _render_worn_preview(hi, li, back=False, scale=4)
        front_s = front.resize((120, 204), Image.Resampling.NEAREST)
        bg.alpha_composite(front_s, (x0 + 11, y0 + 12))
        ico = Image.open(ITEM_DIR / f"{icon_id}.png").resize((46, 46), Image.Resampling.NEAREST)
        bg.alpha_composite(ico, (x0 + 90, y0 + 206))
        dr.text((x0 + 8, y0 + 252), sid.replace("_", " ").title(), fill=hx("#9ef2ff") if sid == "mithril" else hx("#fae06c"), font=font_lbl)

    # Row 4: ALL 14 Blocks (32×32 HD) + Featured Relics/Runes/Ingots
    dr.text((34, 822), "TODOS OS 14 BLOCOS 32×32 HD (★ = Recém-atualizados de 16×16 → 32×32)", fill=hx("#e8d7b0"), font=font_sub)
    blocks = sorted(f[:-4] for f in os.listdir(BLOCK_DIR) if f.endswith(".png"))
    for i, bid in enumerate(blocks):
        x0 = 34 + i * 132
        y0 = 852
        is_new = bid in LEGACY_16_BLOCKS
        dr.rounded_rectangle([x0, y0, x0 + 122, y0 + 126], radius=8, fill=hx("#171321"), outline=hx("#fae06c") if is_new else hx("#3f335c"), width=2)
        im = Image.open(BLOCK_DIR / f"{bid}.png").resize((84, 84), Image.Resampling.NEAREST)
        bg.alpha_composite(im, (x0 + 19, y0 + 10))
        lbl = ("★" if is_new else "") + bid.replace("_block", "").replace("_", " ")[:15]
        dr.text((x0 + 6, y0 + 100), lbl, fill=hx("#fae06c") if is_new else hx("#cfc8e0"), font=font_lbl)

    # Row 5: Ingots, Runes, Relics, Quick-Cast Emblems (64×64 HD)
    dr.text((34, 996), "MINÉRIOS, BARRAS, RUNAS, RELÍQUIAS & EMBLEMAS QUICK-CAST 64×64 HD", fill=hx("#e8d7b0"), font=font_sub)
    relics = [
        "ambar", "aco_ingot", "mithril_ingot", "adamantita_ingot", "ignis_ingot",
        "aether_essence", "rune_flame", "rune_power", "rune_speed", "rune_vitality",
        "dimensional_compass", "aetheria_guide", "animator_orb", "rift_crystal",
        "eclipse_sigil", "ability_amulet", "ancestral_totem", "quick_cast_1", "quick_cast_2",
    ]
    for i, rid in enumerate(relics):
        x0 = 34 + i * 97
        y0 = 1026
        dr.rounded_rectangle([x0, y0, x0 + 90, y0 + 114], radius=8, fill=hx("#171321"), outline=hx("#3f335c"), width=2)
        im = Image.open(ITEM_DIR / f"{rid}.png").resize((72, 72), Image.Resampling.NEAREST)
        bg.alpha_composite(im, (x0 + 9, y0 + 8))
        short = rid.replace("rune_", "r:").replace("quick_cast_", "qc").replace("dimensional_", "dim ").replace("aetheria_", "").replace("adamantita_", "adam.").replace("mithril_", "mith.").replace("ancestral_", "anc.").replace("ability_", "ab.").replace("eclipse_", "ecl.").replace("aether_", "aeth.").replace("soul_magma_", "soul ").replace("_", " ")[:12]
        dr.text((x0 + 6, y0 + 86), short, fill=hx("#cfc8e0"), font=font_lbl)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bg.save(out_path, "PNG")
    return out_path


# ==============================================================================
# MAIN EXPORTED ENTRYPOINT
# ==============================================================================

def render_showcase_v44(out_path: Path) -> Path:
    """Focused v4.4 showcase: 7 swords, 8 daggers + lance, 8 battle-axes, 5 hammers, 8 backpack items."""
    W, H = 1920, 1220
    bg = Image.new("RGBA", (W, H), hx("#0d0b14"))
    dr = ImageDraw.Draw(bg)

    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 19)
        font_lbl = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except Exception:
        font_title = font_sub = font_lbl = ImageFont.load_default()

    dr.rectangle([0, 0, W, 88], fill=hx("#161124"))
    dr.line([(0, 88), (W, 88)], fill=hx("#d49820"), width=3)
    dr.text((34, 18), "AETHERIA RPG v4.4 — FULL-SIZE SWORDS, 8 BATTLE-AXES, 5 HAMMERS & SOPHISTICATED BACKPACKS", fill=hx("#fae06c"), font=font_title)
    dr.text((34, 54), "16×16 Chunky Pixel-Art Grid → 4× NEAREST 64×64   •   Corner-to-Corner Vanilla Size (0,63)→(63,0)   •   CreateSophBackpacks.zip   •   Mipmap-Clean", fill=hx("#9ef2ff"), font=font_sub)

    def draw_row(title: str, ids: Sequence[str], y_title: int, card_w: int = 180, icon_s: int = 128, accent_hex: str = "#4f3f75") -> None:
        dr.text((34, y_title), title, fill=hx("#e8d7b0"), font=font_sub)
        n = len(ids)
        gap = max(10, min(20, (W - 68 - n * card_w) // max(1, n - 1))) if n > 1 else 0
        for i, wid in enumerate(ids):
            x0 = 34 + i * (card_w + gap)
            y0 = y_title + 32
            dr.rounded_rectangle([x0, y0, x0 + card_w, y0 + icon_s + 52], radius=10, fill=hx("#171321"), outline=hx(accent_hex), width=2)
            # Subtle inner checkerboard so full corner-to-corner size is unmistakably visible!
            im = Image.open(ITEM_DIR / f"{wid}.png").resize((icon_s, icon_s), Image.Resampling.NEAREST)
            ix = x0 + (card_w - icon_s) // 2
            iy = y0 + 10
            dr.rectangle([ix, iy, ix + icon_s, iy + icon_s], fill=hx("#241e33"), outline=hx("#3a3052"), width=1)
            bg.alpha_composite(im, (ix, iy))
            bbox = Image.open(ITEM_DIR / f"{wid}.png").getbbox()
            short = wid.replace("_do_", " ").replace("_arma", "").replace("backpack_", "bp ").replace("_", " ")[:22]
            dr.text((x0 + 8, y0 + icon_s + 16), short, fill=hx("#fae06c"), font=font_lbl)
            if bbox:
                dr.text((x0 + 8, y0 + icon_s + 33), f"bbox {bbox[0]},{bbox[1]}→{bbox[2]-1},{bbox[3]-1}", fill=hx("#9ef2ff"), font=font_lbl)

    draw_row("ESPADAS FULL-SIZE 16×16→64×64 (7) + LANÇA ASTRAL (1)", [*ALL_SWORD_IDS, "aether_lance"], 110, card_w=215, icon_s=136, accent_hex="#33b5e5")
    draw_row("ADAGAS FULL-SIZE 16×16→64×64 (8 — Assassino & Vampiro)", ALL_DAGGER_IDS, 342, card_w=215, icon_s=136, accent_hex="#a445eb")
    draw_row("8 MACHADOS DE BATALHA VERDADEIROS (Head/Shaft Ratio ≥ 2.1×)", ALL_AXE_IDS, 574, card_w=215, icon_s=136, accent_hex="#ff7043")
    draw_row("5 MARTELOS DE GUERRA FULL-SIZE (Paladino + Rúnico)", ALL_HAMMER_IDS, 806, card_w=220, icon_s=128, accent_hex="#ffd54f")
    # Also draw 5 entity backpack previews right beside the 5 hammers!
    dr.text((1240, 806), "5 TEXTURAS 3D ENTITY/BACKPACK (64×64)", fill=hx("#e8d7b0"), font=font_sub)
    for i, tier in enumerate(BACKPACK_TIERS):
        x0 = 1240 + i * 130
        y0 = 838
        dr.rounded_rectangle([x0, y0, x0 + 120, y0 + 180], radius=10, fill=hx("#171321"), outline=hx("#64b5f6"), width=2)
        em = Image.open(BACKPACK_ENTITY_DIR / f"{tier}.png").resize((104, 104), Image.Resampling.NEAREST)
        dr.rectangle([x0 + 8, y0 + 14, x0 + 112, y0 + 118], fill=hx("#241e33"), outline=hx("#3a3052"), width=1)
        bg.alpha_composite(em, (x0 + 8, y0 + 14))
        dr.text((x0 + 10, y0 + 130), tier.title(), fill=hx("#fae06c"), font=font_lbl)
        dr.text((x0 + 10, y0 + 148), "entity 64×64", fill=hx("#9ef2ff"), font=font_lbl)

    bp_ids = [*(f"backpack_{t}" for t in BACKPACK_TIERS), *(f"backpack_{u}" for u in BACKPACK_UPGRADES)]
    draw_row("8 ÍCONES SOPHISTICATED BACKPACKS (CreateSophBackpacks.zip → 4× NEAREST 64×64)", bp_ids, 1022, card_w=215, icon_s=112, accent_hex="#66bb6a")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bg.save(out_path, "PNG")
    return out_path


def _measure_weapon_metrics(img: Image.Image) -> Dict[str, object]:
    """Compute exact opaque bbox + upper-right head vs lower-left handle perpendicular width ratio.

    Measures per-u-slice perpendicular width (median across the straight handle shaft
    vs max across the axe head) so diagonal window tilt never inflates shaft thickness.
    """
    px = img.load()
    w, h = img.size
    xs, ys = [], []
    handle_slices: Dict[int, List[int]] = {}
    head_slices: Dict[int, List[int]] = {}
    for y in range(h):
        for x in range(w):
            if px[x, y][3] > 0:
                xs.append(x)
                ys.append(y)
                u = x + (h - 1 - y)  # 0 at bottom-left, 126 at top-right
                v = x + y            # perpendicular coordinate
                if 20 <= u <= 46:
                    handle_slices.setdefault(u, []).append(v)
                elif 70 <= u <= 116:
                    head_slices.setdefault(u, []).append(v)
    bbox = (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 0, 0)
    h_ws = sorted(max(vs) - min(vs) + 1 for vs in handle_slices.values()) if handle_slices else [0]
    d_ws = [max(vs) - min(vs) + 1 for vs in head_slices.values()] if head_slices else [0]
    handle_w = h_ws[len(h_ws) // 2]
    head_w = max(d_ws)
    ratio = (head_w / handle_w) if handle_w > 0 else 0.0
    return {
        "bbox": bbox,
        "handle_w": handle_w,
        "head_w": head_w,
        "ratio": ratio,
    }


def _check_mipmap_clean(path: Path, expected_size: Tuple[int, int], label: str) -> int:
    files = sorted(f for f in os.listdir(path) if f.endswith(".png"))
    bleed = 0
    for f in files:
        im = Image.open(path / f)
        assert im.size == expected_size, f"{label}/{f}: expected {expected_size}, got {im.size}"
        assert im.mode == "RGBA", f"{label}/{f}: expected RGBA, got {im.mode}"
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a == 0 and (r or g or b):
                    bleed += 1
    assert bleed == 0, f"{label}: found {bleed} stray RGB bleed pixels on alpha=0!"
    return len(files)


def gerar_equipamentos_hd(
    showcase_path: Optional[Path] = DEFAULT_SHOWCASE,
    include_armors_blocks: bool = False,
) -> Dict[str, int]:
    """Generate ALL item textures (194 × 64×64) + 5 backpack entity textures (64×64).

    When include_armors_blocks=True, also rebuilds all 62 worn armor PNGs (256×128)
    and 14 block PNGs (32×32).
    """
    specs = armor_defs.build_specs()
    spec_lookup: Dict[str, Tuple[armor_defs.ArmorSpec, str]] = {}
    for s in specs:
        for slot, stem in s.item_map.items():
            spec_lookup[stem] = (s, slot)

    hum_count = 0
    leg_count = 0
    block_count = 0

    if include_armors_blocks:
        for s in specs:
            h_path = HUMANOID_DIR / f"{s.set_id}.png"
            l_path = LEGGINGS_DIR / f"{s.set_id}.png"
            h_existing = Image.open(h_path).convert("RGBA")
            l_existing = Image.open(l_path).convert("RGBA")
            h_src = armor_defs.generate_humanoid_png(s) if h_existing.size == (256, 128) else h_existing
            l_src = armor_defs.generate_leggings_png(s) if l_existing.size == (256, 128) else l_existing
            upgrade_armor_to_hd(h_src, s, is_leggings=False).save(h_path, "PNG")
            upgrade_armor_to_hd(l_src, s, is_leggings=True).save(l_path, "PNG")
            hum_count += 1
            leg_count += 1

    # 1. Build & save all 8 backpack item icons + 5 worn entity textures from zip
    bp_items, bp_entities = build_all_backpack_textures(write_files=True)

    # 2. Generate ALL item textures (existing + 4 new axes) at native 64×64 RGBA HD
    existing_ids = {f[:-4] for f in os.listdir(ITEM_DIR) if f.endswith(".png")}
    target_ids = sorted((existing_ids | set(EXTRA_ITEM_IDS)) - set(bp_items.keys()))
    item_count = 0
    for item_id in target_ids:
        img = build_item_texture(item_id, spec_lookup)
        assert img.size == (64, 64) and img.mode == "RGBA", f"Bad item output for {item_id}: {img.size} {img.mode}"
        img.save(ITEM_DIR / f"{item_id}.png", "PNG")
        item_count += 1
    item_count += len(bp_items)

    if include_armors_blocks:
        for f in sorted(f for f in os.listdir(BLOCK_DIR) if f.endswith(".png")):
            bid = f[:-4]
            bp = BLOCK_DIR / f
            bimg = LEGACY_16_BLOCKS[bid]() if bid in LEGACY_16_BLOCKS else clean_alpha(Image.open(bp))
            assert bimg.size == (32, 32) and bimg.mode == "RGBA", f"Bad block output for {bid}: {bimg.size} {bimg.mode}"
            bimg.save(bp, "PNG")
            block_count += 1

    if showcase_path is not None:
        render_showcase_v44(showcase_path)

    return {
        "items_64": item_count,
        "backpack_entity_64": len(bp_entities),
        "humanoid_256": hum_count,
        "leggings_256": leg_count,
        "blocks_32": block_count,
    }


def _verify_all(check_armors_blocks: bool = False) -> None:
    n_items = _check_mipmap_clean(ITEM_DIR, (64, 64), "textures/item")
    assert n_items == 194, f"textures/item: expected 194 PNGs, got {n_items}"
    print(f"OK textures/item: {n_items}/194 PNGs 64x64 RGBA | bleed=0")

    n_bp = _check_mipmap_clean(BACKPACK_ENTITY_DIR, (64, 64), "textures/entity/backpack")
    assert n_bp == 5, f"textures/entity/backpack: expected 5 PNGs, got {n_bp}"
    print(f"OK textures/entity/backpack: {n_bp}/5 PNGs 64x64 RGBA | bleed=0")

    # Built-in Anti-Regression Assertions: FULL VANILLA SIZE on ALL 29 melee weapons!
    for wid in ALL_FULL_SIZE_MELEE_IDS:
        im = Image.open(ITEM_DIR / f"{wid}.png").convert("RGBA")
        m = _measure_weapon_metrics(im)
        x0, y0, x1, y1 = m["bbox"]
        assert x0 <= 4 and y0 <= 4 and x1 >= 59 and y1 >= 59, (
            f"SIZE REGRESSION {wid}: bbox=({x0},{y0},{x1},{y1}) fails full-size check (<=4,<=4,>=59,>=59)"
        )
    print(f"OK full-size bbox check: {len(ALL_FULL_SIZE_MELEE_IDS)}/{len(ALL_FULL_SIZE_MELEE_IDS)} swords/daggers/lance/axes/hammers")

    # Built-in Anti-Regression Assertions: GEOMETRIC AXE-HEAD SILHOUETTE CHECK!
    print("Axe head/shaft silhouette ratios:")
    for aid in ALL_AXE_IDS:
        im = Image.open(ITEM_DIR / f"{aid}.png").convert("RGBA")
        m = _measure_weapon_metrics(im)
        ratio = float(m["ratio"])
        x0, y0, x1, y1 = m["bbox"]
        print(f"  {aid:22s} bbox=({x0:2d},{y0:2d},{x1:2d},{y1:2d}) handle={m['handle_w']:2d}px head={m['head_w']:2d}px ratio={ratio:.2f}x")
        assert ratio >= 2.1, f"AXE SILHOUETTE REGRESSION {aid}: ratio={ratio:.2f}x < 2.1x"

    if check_armors_blocks:
        n_hum = _check_mipmap_clean(HUMANOID_DIR, (256, 128), "textures/entity/equipment/humanoid")
        assert n_hum == 31
        n_leg = _check_mipmap_clean(LEGGINGS_DIR, (256, 128), "textures/entity/equipment/humanoid_leggings")
        assert n_leg == 31
        n_blk = _check_mipmap_clean(BLOCK_DIR, (32, 32), "textures/block")
        assert n_blk == 14
        print(f"OK armors/blocks: hum={n_hum}, leg={n_leg}, blk={n_blk} | bleed=0")


if __name__ == "__main__":
    counts = gerar_equipamentos_hd(DEFAULT_SHOWCASE, include_armors_blocks=False)
    print(f"Generated: {counts}")
    _verify_all(check_armors_blocks=False)
    print(f"Showcase: {DEFAULT_SHOWCASE}")
