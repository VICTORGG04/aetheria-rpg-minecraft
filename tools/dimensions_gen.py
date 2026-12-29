#!/usr/bin/env python3
"""Gerador de Dimensões, Blocos 32x32, Itens, Entidades 3D, Worldgen, Spawn Rules e Script de Reinos para Aetheria RPG v4.0.

Compatível com Minecraft Bedrock 1.21.90+ / @minecraft/server 2.0.0 estável
(ZERO Beta APIs, ZERO BP/dimensions/*.json experimentais, 100% BlockVolume + dim.fillBlocks).

Exporta:
  - DIMENSOES (metadados dos 4 reinos)
  - gerar_dimensoes(BP: Path, RP: Path, ROOT: Path)
  - DIMENSIONS_JS (trecho ES Module pronto para inserção em BP/scripts/main.js)
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw


# --------------------------------------------------------------------------- metadados exportados
DIMENSOES = {
    "overworld": {
        "id": "overworld",
        "name": "Reino de Aetheria",
        "subtitle": "Overworld",
        "color": "§a",
        "min_level": 1,
    },
    "nether": {
        "id": "nether",
        "name": "Umbra Pyra",
        "subtitle": "Submundo de Cinzas & Magma Azul",
        "color": "§c",
        "min_level": 5,
    },
    "aether": {
        "id": "aether",
        "name": "Éter Celeste",
        "subtitle": "Arquipélago Flutuante",
        "color": "§b",
        "min_level": 8,
    },
    "void": {
        "id": "void",
        "name": "Abismo Estelar",
        "subtitle": "Cidadela do Eclipse",
        "color": "§5",
        "min_level": 12,
    },
}


# --------------------------------------------------------------------------- helpers
def _h(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def _sh(c: tuple[int, int, int], f: float) -> tuple[int, int, int]:
    return tuple(max(0, min(255, int(v * f + (10 if f > 1 else 0)))) for v in c)


def _pal(l: str, m: str, d: str) -> dict[str, tuple[int, int, int]]:
    return {"l": _h(l), "m": _h(m), "d": _h(d)}


def _wjson(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _rjson(path: Path, default: dict) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8-sig"))
        except Exception:
            pass
    return default


def _save_img(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def _append_lang(path: Path, entries: list[tuple[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    lines = text.splitlines()
    existing = set()
    for ln in lines:
        if "=" in ln:
            existing.add(ln.split("=", 1)[0].strip())
    added = []
    for k, v in entries:
        if k not in existing:
            added.append(f"{k}={v}")
            existing.add(k)
    if added:
        out = (text.rstrip("\n") + "\n" if text.strip() else "") + "\n".join(added) + "\n"
        path.write_text(out, encoding="utf-8")


def _loot_table(entries: list[tuple[str, int, int | dict | None]]) -> dict:
    out_entries = []
    for name, weight, count in entries:
        e: dict = {"type": "item", "name": name, "weight": weight}
        if count is not None:
            e["functions"] = [{"function": "set_count", "count": count}]
        out_entries.append(e)
    return {"pools": [{"rolls": 1, "entries": out_entries}]}


def _shaped_recipe(
    identifier: str,
    pattern: list[str],
    key: dict[str, str],
    result_item: str,
    count: int = 1,
    unlock: list[str] | None = None,
) -> dict:
    if unlock is None:
        first_items = [v for v in key.values() if v != "minecraft:stick"] or list(key.values())
        unlock = [first_items[0]]
    return {
        "format_version": "1.21.40",
        "minecraft:recipe_shaped": {
            "description": {"identifier": f"aetheria:{identifier}"},
            "tags": ["crafting_table"],
            "pattern": pattern,
            "key": {k: {"item": v} for k, v in key.items()},
            "unlock": [{"item": u} for u in unlock],
            "result": {"item": result_item, "count": count},
        },
    }


# ------------------------------------------------------------------- pixel art 32x32 (8 blocos)
def _noise_block32(base_hex: str, seed: int, amp: float = 0.13) -> Image.Image:
    rnd = random.Random(seed)
    base = _h(base_hex)
    im = Image.new("RGBA", (32, 32))
    for x in range(32):
        for y in range(32):
            im.putpixel((x, y), _sh(base, 1.0 + rnd.uniform(-amp, amp)) + (255,))
    return im


def _tex_pyra_obsidian() -> Image.Image:
    im = _noise_block32("16101c", 201, 0.16)
    d = ImageDraw.Draw(im)
    rnd = random.Random(202)
    # Facetas vulcânicas escuras com veios de cinza e brilho azul-brasa sutil
    for _ in range(18):
        x0, y0 = rnd.randrange(28), rnd.randrange(28)
        w, h = rnd.randrange(3, 8), rnd.randrange(3, 8)
        d.rectangle([x0, y0, min(31, x0 + w), min(31, y0 + h)], fill=_h("1f1629"))
    d.rectangle([0, 0, 31, 31], outline=_h("0c0710"))
    # Fissuras vulcânicas
    cracks = [
        [(3, 2), (7, 6), (11, 9), (15, 14), (19, 17)],
        [(27, 4), (23, 9), (20, 14), (17, 21), (13, 28)],
        [(2, 22), (8, 20), (14, 23), (22, 26), (29, 24)],
    ]
    for path in cracks:
        d.line(path, fill=_h("08050b"), width=2)
        d.line([(x, y) for x, y in path[1:-1]], fill=_h("3b2747"), width=1)
    # Fagulhas sutis de magma azul e brasa nas interseções
    for x, y, col in ((11, 9, "1cc6e8"), (20, 14, "3ef5ff"), (14, 23, "ff6a2b"), (7, 6, "289eb8")):
        d.point((x, y), fill=_h(col))
        d.point((x + 1, y), fill=_h("13384a"))
    return im


def _tex_ash_crust() -> Image.Image:
    im = _noise_block32("46434d", 203, 0.18)
    d = ImageDraw.Draw(im)
    rnd = random.Random(204)
    # Estratos horizontais de cinzas compactadas
    for y in (4, 11, 18, 25):
        d.line([(0, y), (31, y)], fill=_h("322f38"), width=1)
        d.line([(0, y + 1), (31, y + 1)], fill=_h("5c5966"), width=1)
    # Grãos de fuligem e cinza clara
    for _ in range(90):
        x, y = rnd.randrange(32), rnd.randrange(32)
        col = rnd.choice(("29262e", "5f5c69", "736f7d", "3a3640"))
        d.point((x, y), fill=_h(col))
    # Pequenas brasas adormecidas sob a cinza
    for x, y in ((6, 7), (22, 14), (13, 22), (26, 27)):
        d.rectangle([x, y, x + 1, y + 1], fill=_h("9e3419"))
        d.point((x, y), fill=_h("ff8c3b"))
    return im


def _tex_soul_magma_crystal() -> Image.Image:
    im = _noise_block32("102233", 205, 0.14)
    d = ImageDraw.Draw(im)
    # Matriz de basalto escuro com veios intensos de magma azul-ciano
    veins = [
        [(2, 5), (9, 8), (15, 15), (23, 19), (30, 26)],
        [(26, 2), (20, 10), (15, 15), (10, 22), (4, 30)],
        [(16, 1), (16, 9), (15, 15), (16, 24), (17, 30)],
    ]
    for path in veins:
        d.line(path, fill=_h("0d6d8f"), width=5)
        d.line(path, fill=_h("1ee6ff"), width=3)
        d.line(path, fill=_h("b8fdff"), width=1)
    # Cristais facetados de magma azul
    for cx, cy in ((8, 8), (22, 10), (15, 15), (9, 23), (24, 24)):
        d.polygon([(cx, cy - 4), (cx + 3, cy), (cx, cy + 4), (cx - 3, cy)], fill=_h("38f3ff"), outline=_h("0b526e"))
        d.polygon([(cx, cy - 2), (cx + 1, cy), (cx, cy + 2), (cx - 1, cy)], fill=_h("ffffff"))
    d.rectangle([0, 0, 31, 31], outline=_h("0a1826"))
    return im


def _tex_ignis_ore() -> Image.Image:
    im = _noise_block32("3d1816", 101, 0.16)
    d = ImageDraw.Draw(im)
    p = _pal("fff0a6", "ff6a1a", "9e1b0e")
    # Rocha vulcânica escura com rachaduras e cristais de Ignis incandescentes
    for cx, cy in ((6, 6), (21, 5), (12, 15), (24, 18), (6, 24), (18, 26)):
        d.polygon(
            [(cx, cy - 3), (cx + 4, cy - 1), (cx + 3, cy + 4), (cx - 2, cy + 3), (cx - 3, cy - 1)],
            fill=p["d"],
        )
        d.polygon([(cx, cy - 2), (cx + 3, cy), (cx + 1, cy + 3), (cx - 2, cy + 1)], fill=p["m"])
        d.rectangle([cx - 1, cy - 1, cx, cy], fill=p["l"])
        d.point((cx - 1, cy - 1), fill=_h("ffffff"))
    d.rectangle([0, 0, 31, 31], outline=_h("240b0a"))
    return im


def _tex_aether_ore() -> Image.Image:
    im = _noise_block32("b4cae0", 102, 0.10)
    d = ImageDraw.Draw(im)
    p = _pal("ffffff", "4ef2ff", "1f8fb8")
    for cx, cy in ((6, 5), (22, 6), (14, 14), (25, 19), (7, 23), (18, 26)):
        d.polygon([(cx, cy - 3), (cx + 4, cy), (cx + 1, cy + 4), (cx - 3, cy + 1)], fill=p["d"])
        d.polygon([(cx, cy - 2), (cx + 2, cy), (cx, cy + 2), (cx - 2, cy)], fill=p["m"])
        d.point((cx, cy - 1), fill=p["l"])
    for gx, gy in ((14, 14), (22, 6), (7, 23)):
        d.rectangle([gx, gy, gx + 1, gy + 1], fill=_h("ffe066"))
    d.rectangle([0, 0, 31, 31], outline=_h("7f9cb8"))
    return im


def _tex_aether_stone() -> Image.Image:
    im = _noise_block32("c8dcf0", 103, 0.08)
    d = ImageDraw.Draw(im)
    mortar = _h("84a2c2")
    hi = _h("eef8ff")
    gold = _h("e8cf82")
    for y in (0, 8, 16, 24, 31):
        d.line([(0, y), (31, y)], fill=mortar)
    rows = ((1, 7, (10, 23)), (9, 15, (5, 18, 29)), (17, 23, (12, 25)), (25, 30, (6, 20)))
    for y0, y1, xs in rows:
        d.line([(0, y0), (31, y0)], fill=hi)
        for x in xs:
            d.line([(x, y0), (x, y1)], fill=mortar)
            d.point((x + 1, y0), fill=hi)
    # Detalhes rúnicos dourados discretos
    for x, y in ((15, 12), (4, 20), (26, 4)):
        d.point((x, y), fill=gold)
    return im


def _tex_aether_crystal_block() -> Image.Image:
    im = _noise_block32("45e3ff", 104, 0.08)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 31, 31], outline=_h("147b9e"), width=2)
    d.line([(2, 29), (2, 2), (29, 2)], fill=_h("d9fcff"), width=2)
    d.polygon([(16, 4), (27, 16), (16, 27), (4, 16)], fill=_h("8cf5ff"), outline=_h("1ba0c4"))
    d.polygon([(16, 8), (22, 16), (16, 23), (10, 16)], fill=_h("ccfaff"))
    d.polygon([(16, 11), (19, 16), (16, 20), (13, 16)], fill=_h("ffffff"))
    for x, y in ((6, 6), (25, 6), (6, 25), (25, 25)):
        d.rectangle([x, y, x + 1, y + 1], fill=_h("fff3a8"))
    return im


def _tex_portal_core_block() -> Image.Image:
    im = _noise_block32("190e2b", 105, 0.10)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 31, 31], outline=_h("4c2980"), width=2)
    d.rectangle([2, 2, 29, 29], outline=_h("f4bf32"), width=2)
    d.ellipse([6, 6, 25, 25], fill=_h("6d22d9"), outline=_h("38f3ff"), width=2)
    d.ellipse([10, 10, 21, 21], fill=_h("d946ef"), outline=_h("aef9ff"), width=1)
    d.ellipse([13, 13, 18, 18], fill=_h("ffffff"))
    for x, y in ((4, 4), (26, 4), (4, 26), (26, 26)):
        d.rectangle([x, y, x + 1, y + 1], fill=_h("38f3ff"))
    return im


# ------------------------------------------------------------------- pixel art 16x16 (itens)
def _icon16(draw_fn) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_fn(d)
    src = im.load()
    out = im.copy()
    dst = out.load()
    for x in range(16):
        for y in range(16):
            if src[x, y][3] == 0 and any(
                0 <= x + dx < 16 and 0 <= y + dy < 16 and src[x + dx, y + dy][3] > 0
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
            ):
                dst[x, y] = (24, 18, 30, 255)
    return out


def _item_dimensional_compass(d: ImageDraw.ImageDraw) -> None:
    d.ellipse([2, 2, 13, 13], fill=_h("4a1c80"), outline=_h("f4bf32"))
    d.ellipse([4, 4, 11, 11], fill=_h("7c2ae8"))
    d.polygon([(8, 3), (10, 8), (8, 12), (6, 8)], fill=_h("4ef2ff"))
    d.point((8, 4), fill=_h("ffffff"))
    d.point((8, 11), fill=_h("ff55cc"))
    d.rectangle([7, 7, 8, 8], fill=_h("fff3a8"))


def _item_ignis_shard(d: ImageDraw.ImageDraw) -> None:
    d.polygon([(8, 1), (12, 5), (11, 11), (7, 14), (4, 10), (5, 4)], fill=_h("ff5a1f"))
    d.polygon([(8, 2), (10, 6), (8, 12), (6, 6)], fill=_h("ffb830"))
    d.line([(8, 3), (8, 8)], fill=_h("fff5c2"))


def _item_ignis_ingot(d: ImageDraw.ImageDraw) -> None:
    d.polygon([(1, 9), (8, 4), (14, 6), (14, 9), (7, 13), (1, 11)], fill=_h("e84a18"))
    d.polygon([(2, 9), (8, 5), (13, 6), (7, 10)], fill=_h("ffb830"))
    d.polygon([(7, 11), (14, 7), (14, 9), (7, 13)], fill=_h("8c1d0d"))
    d.line([(5, 7), (9, 6)], fill=_h("fff5c2"))


def _item_ignis_greatsword(d: ImageDraw.ImageDraw) -> None:
    for x in range(5, 15):
        for y in range(1, 11):
            t = x + y
            if t in (14, 15, 16) and -3 <= x - y <= 12:
                col = _h("fff0a6") if t == 14 else _h("ff5a1f") if t == 15 else _h("9c1b0e")
                d.point((x, y), fill=col)
    d.point((14, 1), fill=_h("ffffff"))
    d.line([(3, 7), (8, 12)], fill=_h("f4bf32"))
    d.point((3, 7), fill=_h("fff3a8"))
    d.point((8, 12), fill=_h("a86a12"))
    d.line([(2, 13), (4, 11)], fill=_h("4e311c"))
    d.point((1, 14), fill=_h("ff6a1a"))


def _item_aether_essence(d: ImageDraw.ImageDraw) -> None:
    d.ellipse([3, 3, 12, 12], fill=_h("3ce6ff"), outline=_h("f4bf32"))
    d.polygon([(8, 2), (10, 7), (13, 8), (10, 9), (8, 13), (6, 9), (2, 8), (6, 7)], fill=_h("d9fcff"))
    d.rectangle([7, 7, 8, 8], fill=_h("ffffff"))


def _item_aether_lance(d: ImageDraw.ImageDraw) -> None:
    d.line([(2, 13), (10, 5)], fill=_h("f4bf32"), width=1)
    d.line([(3, 13), (10, 6)], fill=_h("a86a12"), width=1)
    d.polygon([(9, 4), (14, 1), (12, 7), (10, 6)], fill=_h("4ef2ff"))
    d.line([(10, 4), (14, 1)], fill=_h("ffffff"))
    d.point((8, 7), fill=_h("fff3a8"))
    d.point((2, 13), fill=_h("4ef2ff"))


def _item_aether_wings_chestplate(d: ImageDraw.ImageDraw) -> None:
    d.polygon([(1, 2), (4, 4), (4, 9), (1, 11)], fill=_h("b8f9ff"))
    d.polygon([(14, 2), (11, 4), (11, 9), (14, 11)], fill=_h("b8f9ff"))
    d.polygon([(3, 3), (6, 2), (7, 4), (8, 4), (9, 2), (12, 3), (12, 14), (3, 14)], fill=_h("4ef2ff"))
    d.line([(4, 3), (6, 3)], fill=_h("ffffff"))
    d.line([(9, 3), (11, 3)], fill=_h("ffffff"))
    d.line([(3, 13), (12, 13)], fill=_h("1b85ad"))
    d.rectangle([7, 6, 8, 8], fill=_h("f4bf32"))
    d.point((7, 6), fill=_h("fff3a8"))


def _armor_wings_64x32() -> Image.Image:
    p = _pal("e8fdff", "5ce9ff", "1f8ab3")
    g = _h("f4bf32")
    im = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    rnd = random.Random("aether_wings_chestplate")

    def box(u: int, v: int, w: int, hh: int, dp: int, keep=lambda f, x, y: True) -> None:
        faces = {
            "up": (u + dp, v, w, dp, 1.1),
            "down": (u + dp + w, v, w, dp, 0.7),
            "east": (u, v + dp, dp, hh, 0.85),
            "north": (u + dp, v + dp, w, hh, 1.0),
            "west": (u + dp + w, v + dp, dp, hh, 0.85),
            "south": (u + 2 * dp + w, v + dp, w, hh, 0.88),
        }
        for f, (x0, y0, a, b, k) in faces.items():
            for x in range(a):
                for y in range(b):
                    if not keep(f, x, y):
                        continue
                    c = p["m"]
                    if y == 0:
                        c = p["l"]
                    elif y == b - 1 or x in (0, a - 1):
                        c = p["d"]
                    im.putpixel((x0 + x, y0 + y), _sh(c, k * (1.0 + rnd.uniform(-0.04, 0.04))) + (255,))

    box(16, 16, 8, 12, 4)
    box(40, 16, 4, 12, 4, lambda f, x, y: f == "up" or (f != "down" and y < 7))
    for x in (23, 24):
        for y in (22, 23, 24, 25):
            im.putpixel((x, y), g + (255,))
    for y in range(21, 30):
        im.putpixel((33, y), (255, 255, 255, 255))
        im.putpixel((38, y), (255, 255, 255, 255))
    for y in (22, 23, 24):
        im.putpixel((34, y), g + (255,))
        im.putpixel((37, y), g + (255,))
    return im


# ----------------------------------------------------------- 3D entities (packed UV)
def _cube(o, s, col, face=None, rot=None, pivot=None):
    c = {"o": o, "s": s, "col": col, "face": face}
    if rot is not None:
        c["rot"] = rot
    if pivot is not None:
        c["pivot"] = pivot
    return c


def _pack_and_write_model(
    name: str,
    bones: dict,
    RP: Path,
    ROOT: Path,
    cracks_col: tuple[int, int, int] | None = None,
    bounds: tuple[int, int, list[float]] = (5, 6, [0, 2, 0]),
) -> None:
    """Empacota UVs de todos os cubos em atlas RGBA, grava .png, .geo.json e prévia frontal."""
    rects = []
    for _, (_, _, cs) in bones.items():
        for c in cs:
            W, H, D = [max(1, int(round(v))) for v in c["s"]]
            c["uv"] = {}
            for f, (u, v) in {
                "north": (W, H),
                "south": (W, H),
                "east": (D, H),
                "west": (D, H),
                "up": (W, D),
                "down": (W, D),
            }.items():
                rects.append((v, u, c, f))

    TS = 128
    while True:
        x = y = rowh = 0
        ok = True
        for v, u, c, f in sorted(rects, key=lambda r: -r[0]):
            if x + u > TS:
                x = 0
                y += rowh
                rowh = 0
            if y + v > TS:
                ok = False
                break
            c["uv"][f] = {"uv": [x, y], "uv_size": [u, v]}
            x += u
            rowh = max(rowh, v)
        if ok:
            break
        TS *= 2

    tex = Image.new("RGBA", (TS, TS), (0, 0, 0, 0))
    rnd = random.Random(name)
    shade = {"up": 1.18, "north": 1.0, "south": 0.86, "east": 0.92, "west": 0.92, "down": 0.68}
    for v, u, c, f in rects:
        ox, oy = c["uv"][f]["uv"]

        def px(ix, iy, col, ox=ox, oy=oy, u=u, v=v):
            if 0 <= ix < u and 0 <= iy < v:
                tex.putpixel((ox + int(ix), oy + int(iy)), tuple(col[:3]) + (255,))

        for i in range(u):
            for j in range(v):
                k = shade[f] * (1.0 + rnd.uniform(-0.05, 0.05))
                if f not in ("up", "down"):
                    k *= 1.06 - 0.16 * j / max(1, v - 1)
                if i in (0, u - 1) and u > 2:
                    k *= 0.88
                px(i, j, _sh(c["col"], k))
        if cracks_col is not None and c["col"] != cracks_col:
            for _ in range(max(1, u * v // 16)):
                i, j = rnd.randrange(u), rnd.randrange(v)
                px(i, j, cracks_col)
        if f == "north" and c["face"]:
            c["face"](px, u, v)
        elif c["face"] and getattr(c["face"], "_all_sides", False) and f in ("south", "east", "west"):
            c["face"](px, u, v)

    _save_img(tex, RP / f"textures/entity/{name}.png")

    out_bones = []
    for bn, (par, pv, cs) in bones.items():
        b: dict = {"name": bn, "pivot": pv}
        if par:
            b["parent"] = par
        if cs:
            out_cubes = []
            for c in cs:
                cu: dict = {"origin": c["o"], "size": c["s"], "uv": c["uv"]}
                if "rot" in c:
                    cu["rotation"] = c["rot"]
                if "pivot" in c:
                    cu["pivot"] = c["pivot"]
                out_cubes.append(cu)
            b["cubes"] = out_cubes
        out_bones.append(b)

    _wjson(
        RP / f"models/entity/{name}.geo.json",
        {
            "format_version": "1.16.0",
            "minecraft:geometry": [
                {
                    "description": {
                        "identifier": f"geometry.aetheria.{name}",
                        "texture_width": TS,
                        "texture_height": TS,
                        "visible_bounds_width": bounds[0],
                        "visible_bounds_height": bounds[1],
                        "visible_bounds_offset": bounds[2],
                    },
                    "bones": out_bones,
                }
            ],
        },
    )

    # Prévia frontal 160x208 em tools/previas/<short>.png
    cv = Image.new("RGBA", (40, 52), (0, 0, 0, 0))
    cubes = sorted([c for _, _, cs in bones.values() for c in cs], key=lambda c: -c["o"][2])
    for c in cubes:
        r = c["uv"]["north"]
        (a, b), (u, v) = r["uv"], r["uv_size"]
        dx = max(0, min(40 - u, int(round(20 + c["o"][0]))))
        dy = max(0, min(52 - v, int(round(50 - c["o"][1] - v))))
        cv.alpha_composite(tex.crop((a, b, a + u, b + v)), (dx, dy))
    _save_img(cv.resize((160, 208), 0), ROOT / f"tools/previas/{name}.png")


def _build_entity_model(name: str, cfg: dict, RP: Path, ROOT: Path) -> None:
    skin, shirt, pants, boot, hair, eye = [_h(c) for c in cfg["pal"]]
    wa, _, bw, hw, leg, bh, aw = cfg["prop"]
    hy = leg + bh
    hz = hw / 2
    bx = bw / 2

    def face(px, W, H):
        ey = H // 2 - 1
        for x in (1, W - 3):
            px(x, ey, (255, 255, 255) if not cfg.get("glow") else eye)
            px(x + 1, ey, eye)
            px(x, ey - 1, _sh(skin, 0.6))
            px(x + 1, ey - 1, _sh(skin, 0.6))
        for x in range(W // 2 - 1, W // 2 + 1):
            px(x, ey + 3, _sh(skin, 0.45))
        px(W // 2, ey + 1, _sh(skin, 0.82))
        for x in range(W):
            px(x, 0, hair)

    def torso(px, W, H):
        for x in range(W):
            px(x, H - 3, _sh(boot, 1.1))
            px(x, 0, _sh(shirt, 1.25))
        px(W // 2, H - 3, (244, 191, 50))
        px(W // 2 - 1, H - 3, (244, 191, 50))
        g = _h(cfg.get("gem", "f4bf32"))
        for x, y in ((W // 2, 2), (W // 2 - 1, 3), (W // 2, 3), (W // 2, 4)):
            px(x, y, g)

    def legf(px, W, H):
        for x in range(W):
            for y in range(H - 3, H):
                px(x, y, _sh(boot, 1.0 if y > H - 3 else 1.3))

    def armf(px, W, H):
        for x in range(W):
            for y in range(H - 3, H):
                px(x, y, skin)
            px(x, H - 4, _sh(boot, 1.2))

    legf._all_sides = True
    armf._all_sides = True

    bones: dict = {
        "root": (None, [0, 0, 0], []),
        "body": ("root", [0, leg, 0], [_cube([-bx, leg, -2.5], [bw, bh, 5], shirt, torso)]),
        "head": ("body", [0, hy, 0], [_cube([-hz, hy, -hz], [hw, hw, hw], skin, face)]),
        "hat": ("head", [0, hy, 0], []),
        "rightArm": ("body", [-bx, hy - 2, 0], [_cube([-bx - aw, leg, -2], [aw, bh, 4], shirt, armf)]),
        "leftArm": ("body", [bx, hy - 2, 0], [_cube([bx, leg, -2], [aw, bh, 4], shirt, armf)]),
        "rightLeg": ("root", [-wa / 2, leg, 0], [_cube([-wa, 0, -2], [wa, leg, 4], pants, legf)]),
        "leftLeg": ("root", [wa / 2, leg, 0], [_cube([0, 0, -2], [wa, leg, 4], pants, legf)]),
        "rightItem": ("rightArm", [-bx - aw / 2, leg + 1, 0], []),
        "leftItem": ("leftArm", [bx + aw / 2, leg + 1, 0], []),
    }
    hat = bones["hat"][2]
    body = bones["body"][2]
    top = hy + hw
    for e in cfg.get("extra", []):
        if e == "horns":
            hat += [
                _cube([-hz - 1, top - 1, -1], [2, 4, 2], _sh(eye, 0.9)),
                _cube([hz - 1, top - 1, -1], [2, 4, 2], _sh(eye, 0.9)),
            ]
        elif e == "crown":
            g = _h(cfg.get("gem", "f4bf32"))
            hat += [_cube([-hz - 0.3, top - 1, -hz - 0.3], [hw + 0.6, 2, hw + 0.6], g)] + [
                _cube([x, top + 1, z], [1, 3, 1], g) for x in (-hz, hz - 1) for z in (-hz, hz - 1)
            ]
        elif e == "hood":
            hat += [
                _cube([-hz - 0.5, top - 1, -hz - 0.5], [hw + 1, 2, hw + 1], shirt),
                _cube([-hz - 0.5, hy, hz - 0.5], [hw + 1, hw, 1.5], shirt),
                _cube([-hz - 0.5, hy, -hz], [1, hw - 1, hw], shirt),
                _cube([hz - 0.5, hy, -hz], [1, hw - 1, hw], shirt),
            ]
        elif e == "spikes":
            body += [_cube([x, hy - 1, -1], [2, 5, 2], eye) for x in (-bx - 2, bx)] + [
                _cube([-1, leg + 3, 2.5], [2, 6, 2], eye)
            ]
        elif e == "shoulders":
            for a, x in (("rightArm", -bx - aw - 0.8), ("leftArm", bx - 0.8)):
                bones[a][2].append(_cube([x, hy - 4, -3], [aw + 1.6, 5, 6], _sh(shirt, 0.8)))
        elif e == "wings":
            wcol = _h(cfg.get("wing", "d9fcff"))
            body += [
                _cube([-bx - 7, leg + 3, 2.6], [7, bh - 2, 1], wcol),
                _cube([bx, leg + 3, 2.6], [7, bh - 2, 1], wcol),
            ]
        elif e == "robe":
            body += [_cube([-bx - 0.4, leg - leg * 0.65, -2.9], [bw + 0.8, leg * 0.65 + 1, 5.8], shirt)]
        elif e == "cape":
            body += [_cube([-bx, 3, 2.6], [bw, hy - 4, 1], _sh(boot, 1.3))]

    _pack_and_write_model(name, bones, RP, ROOT, cracks_col=eye if cfg.get("cracks") else None)


def _build_magma_crawler_model(RP: Path, ROOT: Path) -> None:
    """Modelo NÃO-HUMANOIDE: aracnídeo vulcânico de 6 pernas articuladas, mandíbulas e abdômen de magma azul."""
    shell = _h("24131c")
    chitin = _h("3a1a28")
    magma = _h("1ee6ff")
    ember = _h("ff6a1a")
    leg_col = _h("1b0e16")

    def spider_face(px, W, H):
        # 4 olhos incandescentes (2 centrais ciano + 2 laterais laranja)
        px(1, 2, ember)
        px(W - 2, 2, ember)
        px(2, 3, magma)
        px(W - 3, 3, magma)
        px(3, 3, (255, 255, 255))
        px(W - 4, 3, (255, 255, 255))

    def abdomen_glow(px, W, H):
        for x in range(2, W - 2):
            for y in range(2, H - 2):
                if (x + y) % 2 == 0:
                    px(x, y, magma)

    abdomen_glow._all_sides = True

    bones: dict = {
        "root": (None, [0, 0, 0], []),
        # Tórax baixo e largo (não-humanoide)
        "body": (
            "root",
            [0, 7, 0],
            [
                _cube([-5, 5, -5], [10, 5, 10], shell),
                _cube([-3.5, 9.5, -3.5], [7, 2, 7], chitin),
            ],
        ),
        # Cabeça frontal com mandíbulas articuladas
        "head": (
            "body",
            [0, 7, -5],
            [
                _cube([-4, 5, -10], [8, 5, 5], chitin, spider_face),
            ],
        ),
        "mandibleL": (
            "head",
            [2.5, 6, -10],
            [_cube([1.5, 4.5, -14], [2, 2.5, 4.5], ember, rot=[0, -14, 0], pivot=[2.5, 6, -10])],
        ),
        "mandibleR": (
            "head",
            [-2.5, 6, -10],
            [_cube([-3.5, 4.5, -14], [2, 2.5, 4.5], ember, rot=[0, 14, 0], pivot=[-2.5, 6, -10])],
        ),
        # Abdômen bulboso com cristais de magma azul brilhante
        "abdomen": (
            "body",
            [0, 8, 5],
            [
                _cube([-6, 5.5, 5], [12, 8, 12], shell, abdomen_glow),
                _cube([-2, 13.5, 7], [4, 3.5, 3], magma),
                _cube([-1.5, 13.5, 12], [3, 4.5, 3], magma),
                _cube([-4.5, 12, 9.5], [2, 3, 2], ember),
                _cube([2.5, 12, 9.5], [2, 3, 2], ember),
            ],
        ),
    }

    # 6 pernas aracnídeas articuladas (3 à esquerda, 3 à direita), cada uma com fêmur + tíbia
    z_offsets = (-3.5, 0.5, 4.5)
    y_angles = (22, 0, -24)
    for idx, (zo, yang) in enumerate(zip(z_offsets, y_angles), start=1):
        bones[f"legL{idx}"] = (
            "body",
            [5, 7, zo],
            [
                _cube([5, 6.5, zo - 1], [7, 2.2, 2.2], chitin, rot=[0, yang, -20], pivot=[5, 7, zo]),
                _cube([10.5, 0.5, zo - 1], [2.2, 7.5, 2.2], leg_col, rot=[0, yang, 16], pivot=[11, 7, zo]),
                _cube([11.5, 0, zo - 0.8], [1.8, 2, 1.8], magma),
            ],
        )
        bones[f"legR{idx}"] = (
            "body",
            [-5, 7, zo],
            [
                _cube([-12, 6.5, zo - 1], [7, 2.2, 2.2], chitin, rot=[0, -yang, 20], pivot=[-5, 7, zo]),
                _cube([-12.7, 0.5, zo - 1], [2.2, 7.5, 2.2], leg_col, rot=[0, -yang, -16], pivot=[-11, 7, zo]),
                _cube([-13.3, 0, zo - 0.8], [1.8, 2, 1.8], magma),
            ],
        )

    _pack_and_write_model(
        "magma_crawler",
        bones,
        RP,
        ROOT,
        cracks_col=magma,
        bounds=(4, 3, [0, 1, 0]),
    )


def _build_soul_reaper_model(RP: Path, ROOT: Path) -> None:
    """Modelo NÃO-HUMANOIDE: espectro flutuante SEM PERNAS com manto esfarrapado e foice espectral gigante."""
    cloak = _h("121826")
    shroud = _h("1c283d")
    bone = _h("c8d8e6")
    soul = _h("38f3ff")
    haft = _h("261c2e")

    def skull_face(px, W, H):
        # Olhos espectrais ciano brilhante + cavidade nasal + dentes
        for x in (1, W - 3):
            px(x, 3, soul)
            px(x + 1, 3, (255, 255, 255))
            px(x, 2, _h("0c111c"))
            px(x + 1, 2, _h("0c111c"))
        px(W // 2 - 1, 5, _h("0c111c"))
        px(W // 2, 5, _h("0c111c"))
        for x in range(2, W - 2, 2):
            px(x, 6, _h("0c111c"))

    def rib_core(px, W, H):
        for y in (2, 4, 6):
            for x in range(2, W - 2):
                px(x, y, bone)
        px(W // 2 - 1, 3, soul)
        px(W // 2, 3, soul)
        px(W // 2 - 1, 5, soul)
        px(W // 2, 5, soul)

    bones: dict = {
        "root": (None, [0, 0, 0], []),
        # Corpo suspenso no ar (y=12..25, ZERO pernas!)
        "body": (
            "root",
            [0, 16, 0],
            [
                _cube([-4.5, 13, -3], [9, 12, 6], cloak, rib_core),
                _cube([-6.5, 22, -3.5], [13, 3.5, 7], shroud),
            ],
        ),
        # Cauda espectral afunilada flutuando acima do chão (sem pernas)
        "shroud": (
            "body",
            [0, 13, 0],
            [
                _cube([-4, 7.5, -2.5], [8, 6, 5], shroud),
                _cube([-2.5, 4, -1.8], [5, 4, 3.6], cloak),
                _cube([-1.2, 2, -1], [2.4, 2.5, 2], soul),
            ],
        ),
        # Crânio encapuzado
        "head": (
            "body",
            [0, 25, 0],
            [
                _cube([-3.5, 25, -3.5], [7, 7, 7], bone, skull_face),
                _cube([-4.5, 31.2, -4.5], [9, 2, 9], cloak),
                _cube([-4.5, 24.5, 3.2], [9, 7.5, 1.8], cloak),
                _cube([-4.5, 24.5, -4], [1.5, 7.5, 8], cloak),
                _cube([3.0, 24.5, -4], [1.5, 7.5, 8], cloak),
            ],
        ),
        # Braço esquerdo espectral com manga longa
        "leftArm": (
            "body",
            [5, 23, 0],
            [
                _cube([5, 13, -2], [3.5, 11, 4], shroud),
                _cube([5.5, 10.5, -1.2], [2.2, 3, 2.4], bone),
            ],
        ),
        # Braço direito empunhando a Foice Espectral Gigante
        "rightArm": (
            "body",
            [-5, 23, 0],
            [
                _cube([-8.5, 13, -2], [3.5, 11, 4], shroud),
                _cube([-7.8, 10.5, -1.2], [2.2, 3, 2.4], bone),
            ],
        ),
        "scythe": (
            "rightArm",
            [-6.8, 12, -1],
            [
                # Cabo longo da foice
                _cube([-7.5, 4, -2.5], [1.5, 26, 1.5], haft),
                # Gema de alma no topo
                _cube([-8, 29.5, -3], [2.5, 2.5, 2.5], soul),
                # Lâmina crescente espectral brilhante
                _cube([-7.2, 28, -12], [1, 3.5, 10], soul),
                _cube([-7.2, 25.5, -15], [1, 3, 4.5], soul),
                _cube([-7.2, 23.5, -17], [1, 2.5, 3], (220, 253, 255)),
            ],
        ),
    }

    _pack_and_write_model(
        "soul_reaper",
        bones,
        RP,
        ROOT,
        cracks_col=None,
        bounds=(5, 6, [0, 2, 0]),
    )


def _entity_bp_json(
    short: str,
    hp: int,
    atk: int,
    speed: float,
    fam: list[str],
    loot: str,
    col_w: float,
    col_h: float,
    fire_immune: bool = False,
    kb_resist: float | None = None,
    boss_name: str | None = None,
    scale: float | None = None,
) -> dict:
    comps: dict = {
        "minecraft:health": {"value": hp, "max": hp},
        "minecraft:movement": {"value": speed},
        "minecraft:collision_box": {"width": col_w, "height": col_h},
        "minecraft:physics": {},
        "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": False},
        "minecraft:navigation.walk": {"can_path_over_water": False, "avoid_water": True, "avoid_sun": False},
        "minecraft:movement.basic": {},
        "minecraft:jump.static": {},
        "minecraft:type_family": {"family": fam},
        "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0},
        "minecraft:underwater_movement": {},
        "minecraft:nameable": {},
        "minecraft:behavior.float": {},
        "minecraft:behavior.random_stroll": {"priority": 4, "speed_multiplier": 0.7},
        "minecraft:behavior.look_at_player": {"priority": 5, "look_distance": 8.0},
        "minecraft:behavior.hurt_by_target": {"priority": 0},
        "minecraft:attack": {"damage": atk},
        "minecraft:behavior.nearest_attackable_target": {
            "priority": 1,
            "within_radius": 28,
            "must_see": False,
            "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 28}],
        },
        "minecraft:behavior.melee_attack": {
            "priority": 2,
            "speed_multiplier": 1.18,
            "track_target": True,
            "reach_multiplier": 1.45,
        },
        "minecraft:loot": {"table": f"loot_tables/entities/{loot}.json"},
    }
    if fire_immune:
        comps["minecraft:fire_immune"] = {}
    if kb_resist is not None:
        comps["minecraft:knockback_resistance"] = {"value": kb_resist}
    if boss_name:
        comps["minecraft:boss"] = {"name": boss_name, "hud_range": 64, "should_darken_sky": False}
    if scale is not None:
        comps["minecraft:scale"] = {"value": scale}
    return {
        "format_version": "1.21.0",
        "minecraft:entity": {
            "description": {
                "identifier": f"aetheria:{short}",
                "is_spawnable": True,
                "is_summonable": True,
                "is_experimental": False,
            },
            "components": comps,
        },
    }


def _nether_spawn_rule(identifier: str, weight: int, min_size: int, max_size: int) -> dict:
    """Spawn rule 1.8.0 para Nether com surface + underground obrigatórios em Bedrock."""
    return {
        "format_version": "1.8.0",
        "minecraft:spawn_rules": {
            "description": {
                "identifier": f"aetheria:{identifier}",
                "population_control": "monster",
            },
            "conditions": [
                {
                    "minecraft:spawns_on_surface": {},
                    "minecraft:spawns_underground": {},
                    "minecraft:weight": {"default": weight},
                    "minecraft:herd": {"min_size": min_size, "max_size": max_size},
                    "minecraft:biome_filter": {
                        "test": "has_biome_tag",
                        "operator": "==",
                        "value": "nether",
                    },
                }
            ],
        },
    }


# --------------------------------------------------------------- gerar_dimensoes
def gerar_dimensoes(BP: Path, RP: Path, ROOT: Path) -> None:
    """Gera os 8 blocos 32x32, 4 features/feature_rules do Nether, 7 itens + receitas,
    6 entidades dimensionais (incluindo 2 não-humanoides), 3 spawn_rules do Nether e traduções."""
    BP = Path(BP)
    RP = Path(RP)
    ROOT = Path(ROOT)

    lang_pt: list[tuple[str, str]] = [
        ("action.interact.aetheria_portal", "🌀 Portal dos Reinos"),
    ]
    lang_en: list[tuple[str, str]] = [
        ("action.interact.aetheria_portal", "🌀 Realm Portal"),
    ]

    # ------------------------- 1. 8 BLOCOS DIMENSIONAIS (32x32) -------------------------
    blocks_spec = [
        ("pyra_obsidian", "Obsidiana de Pyra", "Pyra Obsidian", 2, "aetheria:pyra_obsidian", 6.0, 45, "#1a1118", "stone", _tex_pyra_obsidian),
        ("ash_crust", "Crosta de Cinzas", "Ash Crust", 0, "aetheria:ash_crust", 1.8, 4, "#4a4850", "gravel", _tex_ash_crust),
        ("soul_magma_crystal", "Cristal de Magma Azul", "Soul Magma Crystal", 13, "aetheria:soul_magma_crystal", 3.5, 12, "#1ee6ff", "glass", _tex_soul_magma_crystal),
        ("ignis_ore", "Minério de Ignis Infernal", "Infernal Ignis Ore", 9, "aetheria:ignis_shard", 4.0, 9, "#a32a18", "netherrack", _tex_ignis_ore),
        ("aether_ore", "Minério de Éter Celeste", "Celestial Aether Ore", 7, "aetheria:aether_essence", 4.5, 10, "#66e8ff", "stone", _tex_aether_ore),
        ("aether_stone", "Pedra Etérea", "Aether Stone", 2, "aetheria:aether_stone", 3.0, 8, "#b9cfe3", "stone", _tex_aether_stone),
        ("aether_crystal_block", "Cristal de Éter", "Aether Crystal", 12, "aetheria:aether_crystal_block", 3.5, 10, "#4ef2ff", "glass", _tex_aether_crystal_block),
        ("portal_core_block", "Núcleo de Portal Dimensional", "Dimensional Portal Core", 15, "aetheria:portal_core_block", 6.0, 30, "#7c2ae8", "stone", _tex_portal_core_block),
    ]

    rp_blocks = _rjson(RP / "blocks.json", {"format_version": "1.1.0"})
    rp_blocks["format_version"] = "1.1.0"
    terrain_tex = _rjson(
        RP / "textures/terrain_texture.json",
        {
            "resource_pack_name": "aetheria_rpg",
            "texture_name": "atlas.terrain",
            "padding": 8,
            "num_mip_levels": 4,
            "texture_data": {},
        },
    )
    terrain_tex.setdefault("texture_data", {})

    for short, pt_name, en_name, light, drop, secs, resist, mcolor, snd, tex_fn in blocks_spec:
        _wjson(
            BP / f"blocks/{short}.json",
            {
                "format_version": "1.21.40",
                "minecraft:block": {
                    "description": {
                        "identifier": f"aetheria:{short}",
                        "menu_category": {"category": "construction"},
                    },
                    "components": {
                        "minecraft:geometry": {"identifier": "minecraft:geometry.full_block"},
                        "minecraft:material_instances": {
                            "*": {"texture": short, "render_method": "opaque", "ambient_occlusion": True}
                        },
                        "minecraft:destructible_by_mining": {"seconds_to_destroy": secs},
                        "minecraft:destructible_by_explosion": {"explosion_resistance": resist},
                        "minecraft:loot": f"loot_tables/blocks/{short}.json",
                        "minecraft:light_emission": int(light),
                        "minecraft:map_color": mcolor,
                        "minecraft:display_name": f"tile.aetheria:{short}.name",
                    },
                },
            },
        )
        _wjson(BP / f"loot_tables/blocks/{short}.json", _loot_table([(drop, 1, 1)]))
        _save_img(tex_fn(), RP / f"textures/blocks/{short}.png")
        rp_blocks[f"aetheria:{short}"] = {
            "textures": short,
            "carried_textures": short,
            "sound": snd,
        }
        terrain_tex["texture_data"][short] = {"textures": f"textures/blocks/{short}"}
        lang_pt.append((f"tile.aetheria:{short}.name", pt_name))
        lang_en.append((f"tile.aetheria:{short}.name", en_name))

    _wjson(RP / "blocks.json", rp_blocks)
    _wjson(RP / "textures/terrain_texture.json", terrain_tex)

    # ------------------------- 2. 4 FEATURES + FEATURE_RULES DO NETHER -------------------------
    # Todos usam minecraft:ore_feature com places_block + may_replace (sem replace_rules!)
    # e feature_rules 1.13.0 com distribution na raiz (compatível com correcoes.py).
    nether_features_spec = [
        (
            "ash_crust",
            "aetheria:ash_crust",
            20,
            ["minecraft:netherrack", "minecraft:soul_sand", "minecraft:soul_soil", "minecraft:basalt"],
            16,
            (2, 3),
            [28, 118],
        ),
        (
            "soul_magma_crystal",
            "aetheria:soul_magma_crystal",
            7,
            ["minecraft:netherrack", "minecraft:soul_soil", "minecraft:blackstone", "minecraft:magma"],
            12,
            (1, 2),
            [16, 96],
        ),
        (
            "ignis_ore",
            "aetheria:ignis_ore",
            9,
            ["minecraft:netherrack", "minecraft:blackstone", "minecraft:basalt"],
            14,
            (1, 2),
            [12, 112],
        ),
        (
            "pyra_obsidian",
            "aetheria:pyra_obsidian",
            15,
            ["minecraft:netherrack", "minecraft:blackstone", "minecraft:basalt"],
            10,
            (1, 2),
            [24, 116],
        ),
    ]
    for fid, block_id, count, replace_list, iters, (snum, sden), y_ext in nether_features_spec:
        _wjson(
            BP / f"features/{fid}_feature.json",
            {
                "format_version": "1.16.0",
                "minecraft:ore_feature": {
                    "description": {"identifier": f"aetheria:{fid}_feature"},
                    "count": count,
                    "places_block": block_id,
                    "may_replace": [{"name": b} for b in replace_list],
                },
            },
        )
        _wjson(
            BP / f"feature_rules/{fid}_rule.json",
            {
                "format_version": "1.13.0",
                "minecraft:feature_rules": {
                    "description": {
                        "identifier": f"aetheria:{fid}_rule",
                        "places_feature": f"aetheria:{fid}_feature",
                    },
                    "conditions": {
                        "placement_pass": "underground_pass",
                        "minecraft:biome_filter": [
                            {"test": "has_biome_tag", "operator": "==", "value": "nether"}
                        ],
                    },
                    "distribution": {
                        "iterations": iters,
                        "scatter_chance": {"numerator": snum, "denominator": sden},
                        "coordinate_eval_order": "xzy",
                        "x": {"distribution": "uniform", "extent": [0, 16]},
                        "y": {"distribution": "uniform", "extent": y_ext},
                        "z": {"distribution": "uniform", "extent": [0, 16]},
                    },
                },
            },
        )

    # ------------------------- 3. 7 ITENS DIMENSIONAIS & RECEITAS -------------------------
    items_spec = [
        (
            "dimensional_compass",
            "Orbe dos Reinos",
            "Realm Orb",
            "items",
            {
                "minecraft:max_stack_size": 1,
                "minecraft:interact_button": "action.interact.aetheria_portal",
            },
            _item_dimensional_compass,
        ),
        (
            "ignis_shard",
            "Fragmento de Ignis",
            "Ignis Shard",
            "items",
            {"minecraft:max_stack_size": 64},
            _item_ignis_shard,
        ),
        (
            "ignis_ingot",
            "Barra de Ignis",
            "Ignis Ingot",
            "items",
            {"minecraft:max_stack_size": 64},
            _item_ignis_ingot,
        ),
        (
            "ignis_greatsword",
            "Espada Infernal de Ignis",
            "Infernal Ignis Greatsword",
            "equipment",
            {
                "minecraft:damage": {"value": 19},
                "minecraft:durability": {"max_durability": 3800},
                "minecraft:hand_equipped": True,
                "minecraft:max_stack_size": 1,
                "minecraft:enchantable": {"slot": "sword", "value": 14},
                "minecraft:interact_button": "action.interact.aetheria_cast",
            },
            _item_ignis_greatsword,
        ),
        (
            "aether_essence",
            "Essência de Éter",
            "Aether Essence",
            "items",
            {"minecraft:max_stack_size": 64},
            _item_aether_essence,
        ),
        (
            "aether_lance",
            "Lança Astral de Éter",
            "Astral Aether Lance",
            "equipment",
            {
                "minecraft:damage": {"value": 20},
                "minecraft:durability": {"max_durability": 4200},
                "minecraft:hand_equipped": True,
                "minecraft:max_stack_size": 1,
                "minecraft:enchantable": {"slot": "sword", "value": 14},
                "minecraft:interact_button": "action.interact.aetheria_cast",
            },
            _item_aether_lance,
        ),
        (
            "aether_wings_chestplate",
            "Manto Alado de Éter",
            "Aether Winged Chestplate",
            "equipment",
            {
                "minecraft:wearable": {"slot": "slot.armor.chest", "protection": 12},
                "minecraft:durability": {"max_durability": 3400},
                "minecraft:max_stack_size": 1,
                "minecraft:enchantable": {"slot": "armor_torso", "value": 14},
            },
            _item_aether_wings_chestplate,
        ),
    ]

    item_tex = _rjson(
        RP / "textures/item_texture.json",
        {
            "resource_pack_name": "aetheria_rpg",
            "texture_name": "atlas.items",
            "texture_data": {},
        },
    )
    item_tex.setdefault("texture_data", {})

    for short, pt_name, en_name, cat, extra, draw_fn in items_spec:
        comps = {
            "minecraft:icon": {"textures": {"default": short}},
            "minecraft:display_name": {"value": pt_name},
        }
        comps.update(extra)
        _wjson(
            BP / f"items/{short}.json",
            {
                "format_version": "1.21.40",
                "minecraft:item": {
                    "description": {
                        "identifier": f"aetheria:{short}",
                        "menu_category": {"category": cat},
                    },
                    "components": comps,
                },
            },
        )
        _save_img(_icon16(draw_fn), RP / f"textures/items/{short}.png")
        item_tex["texture_data"][short] = {"textures": f"textures/items/{short}"}
        lang_pt.append((f"item.aetheria:{short}.name", pt_name))
        lang_pt.append((f"item.aetheria:{short}", pt_name))
        lang_en.append((f"item.aetheria:{short}.name", en_name))
        lang_en.append((f"item.aetheria:{short}", en_name))

    _wjson(RP / "textures/item_texture.json", item_tex)

    # Textura 64x32 e attachable do Manto Alado de Éter
    _save_img(_armor_wings_64x32(), RP / "textures/models/armor/aether_wings_chestplate.png")
    _wjson(
        RP / "attachables/aether_wings_chestplate.json",
        {
            "format_version": "1.10.0",
            "minecraft:attachable": {
                "description": {
                    "identifier": "aetheria:aether_wings_chestplate",
                    "materials": {"default": "armor", "enchanted": "armor_enchanted"},
                    "textures": {
                        "default": "textures/models/armor/aether_wings_chestplate",
                        "enchanted": "textures/misc/enchanted_actor_glint",
                    },
                    "geometry": {"default": "geometry.humanoid.armor.chestplate"},
                    "scripts": {"parent_setup": "variable.chest_layer_visible = 0.0;"},
                    "render_controllers": ["controller.render.armor"],
                }
            },
        },
    )

    shaped_recipes = [
        _shaped_recipe(
            "dimensional_compass_recipe",
            ["A A", "MCM", "A A"],
            {
                "A": "minecraft:amethyst_shard",
                "M": "aetheria:mithril_ingot",
                "C": "minecraft:compass",
            },
            "aetheria:dimensional_compass",
            1,
            ["aetheria:mithril_ingot", "minecraft:compass"],
        ),
        _shaped_recipe(
            "ignis_greatsword_recipe",
            [" I ", " I ", " B "],
            {"I": "aetheria:ignis_ingot", "B": "minecraft:blaze_rod"},
            "aetheria:ignis_greatsword",
            1,
            ["aetheria:ignis_ingot"],
        ),
        _shaped_recipe(
            "aether_lance_recipe",
            [" E ", " I ", " S "],
            {
                "E": "aetheria:aether_essence",
                "I": "aetheria:ignis_ingot",
                "S": "minecraft:stick",
            },
            "aetheria:aether_lance",
            1,
            ["aetheria:aether_essence"],
        ),
        _shaped_recipe(
            "aether_wings_chestplate_recipe",
            ["F F", "EME", "MMM"],
            {
                "F": "minecraft:feather",
                "E": "aetheria:aether_essence",
                "M": "aetheria:mithril_ingot",
            },
            "aetheria:aether_wings_chestplate",
            1,
            ["aetheria:aether_essence"],
        ),
        _shaped_recipe(
            "portal_core_block_recipe",
            ["ROR", "OEO", "ROR"],
            {
                "R": "aetheria:runestone_block",
                "O": "minecraft:obsidian",
                "E": "minecraft:ender_pearl",
            },
            "aetheria:portal_core_block",
            1,
            ["aetheria:runestone_block"],
        ),
    ]
    for rec in shaped_recipes:
        rid = rec["minecraft:recipe_shaped"]["description"]["identifier"].split(":")[1]
        _wjson(BP / f"recipes/{rid}.json", rec)

    _wjson(
        BP / "recipes/ignis_ingot_recipe.json",
        {
            "format_version": "1.20.10",
            "minecraft:recipe_furnace": {
                "description": {"identifier": "aetheria:ignis_ingot_recipe"},
                "tags": ["furnace", "blast_furnace"],
                "input": "aetheria:ignis_shard",
                "output": "aetheria:ignis_ingot",
                "unlock": [{"item": "aetheria:ignis_shard"}],
            },
        },
    )

    # ------------------------- 4. ANIMAÇÕES NÃO-HUMANOIDES DO NETHER -------------------------
    _wjson(
        RP / "animations/nether_mobs.animation.json",
        {
            "format_version": "1.10.0",
            "animations": {
                "animation.aetheria.magma_crawler.walk": {
                    "loop": True,
                    "animation_length": 0.6,
                    "bones": {
                        "legL1": {"rotation": {"0.0": [0, 14, -8], "0.3": [0, -14, 10], "0.6": [0, 14, -8]}},
                        "legR2": {"rotation": {"0.0": [0, -14, 8], "0.3": [0, 14, -10], "0.6": [0, -14, 8]}},
                        "legL3": {"rotation": {"0.0": [0, 14, -8], "0.3": [0, -14, 10], "0.6": [0, 14, -8]}},
                        "legR1": {"rotation": {"0.0": [0, 14, -10], "0.3": [0, -14, 8], "0.6": [0, 14, -10]}},
                        "legL2": {"rotation": {"0.0": [0, -14, 10], "0.3": [0, 14, -8], "0.6": [0, -14, 10]}},
                        "legR3": {"rotation": {"0.0": [0, 14, -10], "0.3": [0, -14, 8], "0.6": [0, 14, -10]}},
                        "abdomen": {"rotation": {"0.0": [3, 0, -2], "0.3": [-3, 0, 2], "0.6": [3, 0, -2]}},
                    },
                },
                "animation.aetheria.magma_crawler.attack": {
                    "animation_length": 0.4,
                    "bones": {
                        "head": {"rotation": {"0.0": [0, 0, 0], "0.18": [-18, 0, 0], "0.4": [0, 0, 0]}},
                        "mandibleL": {"rotation": {"0.0": [0, 0, 0], "0.15": [0, -26, 0], "0.3": [0, 18, 0], "0.4": [0, 0, 0]}},
                        "mandibleR": {"rotation": {"0.0": [0, 0, 0], "0.15": [0, 26, 0], "0.3": [0, -18, 0], "0.4": [0, 0, 0]}},
                    },
                },
                "animation.aetheria.soul_reaper.float": {
                    "loop": True,
                    "animation_length": 1.6,
                    "bones": {
                        "body": {
                            "position": {"0.0": [0, 0, 0], "0.8": [0, 2.5, 0], "1.6": [0, 0, 0]},
                            "rotation": {"0.0": [4, 0, -2], "0.8": [-3, 0, 2], "1.6": [4, 0, -2]},
                        },
                        "shroud": {"rotation": {"0.0": [8, 0, 4], "0.8": [-6, 0, -4], "1.6": [8, 0, 4]}},
                        "rightArm": {"rotation": {"0.0": [-18, 0, 4], "0.8": [-10, 0, -4], "1.6": [-18, 0, 4]}},
                        "leftArm": {"rotation": {"0.0": [-12, 0, -6], "0.8": [-22, 0, 6], "1.6": [-12, 0, -6]}},
                    },
                },
                "animation.aetheria.soul_reaper.attack": {
                    "animation_length": 0.5,
                    "bones": {
                        "rightArm": {
                            "rotation": {"0.0": [-18, 0, 0], "0.16": [-115, -20, 18], "0.35": [28, 35, -14], "0.5": [-18, 0, 0]}
                        },
                        "scythe": {"rotation": {"0.0": [0, 0, 0], "0.25": [30, 0, 0], "0.5": [0, 0, 0]}},
                    },
                },
            },
        },
    )

    # ------------------------- 5. 6 ENTIDADES DIMENSIONAIS -------------------------
    humanoid_entities = [
        (
            "cinder_demon",
            "Demônio das Brasas",
            "Cinder Demon",
            _entity_bp_json(
                "cinder_demon", 54, 10, 0.29, ["demon", "monster", "hostile"],
                "aetheria_cinder_demon", 0.8, 2.0, fire_immune=True,
            ),
            _loot_table([("aetheria:ignis_shard", 6, {"min": 1, "max": 2}), ("minecraft:blaze_powder", 4, 1)]),
            {
                "pal": ["591a14", "331010", "240b0b", "1a0707", "210909", "ff9d1c"],
                "prop": (3, 0, 8, 8, 12, 11, 3),
                "extra": ["horns", "spikes"],
                "glow": True,
                "cracks": True,
                "gem": "ff6a1a",
            },
            ("#591a14", "#ff6a1a"),
        ),
        (
            "ignis_overlord",
            "Ignaroth — Senhor das Cinzas",
            "Ignaroth — Lord of Ashes",
            _entity_bp_json(
                "ignis_overlord", 650, 17, 0.26, ["boss", "demon", "monster", "hostile"],
                "aetheria_ignis_overlord", 1.4, 2.6, fire_immune=True, kb_resist=0.9,
                boss_name="Ignaroth — Senhor das Cinzas", scale=1.5,
            ),
            {
                "pools": [
                    {"rolls": 1, "entries": [{"type": "item", "name": "aetheria:ignis_ingot", "weight": 1, "functions": [{"function": "set_count", "count": 3}]}]},
                    {"rolls": 1, "entries": [{"type": "item", "name": "minecraft:diamond", "weight": 1, "functions": [{"function": "set_count", "count": 4}]}]},
                ]
            },
            {
                "pal": ["3a100c", "240908", "180606", "f4bf32", "140404", "ffae19"],
                "prop": (5, 0, 12, 9, 13, 14, 5),
                "extra": ["horns", "crown", "shoulders", "spikes", "cape"],
                "glow": True,
                "cracks": True,
                "gem": "ff5a1f",
            },
            ("#240908", "#ffae19"),
        ),
        (
            "aether_valkyrie",
            "Sentinela Celeste",
            "Celestial Sentinel",
            _entity_bp_json(
                "aether_valkyrie", 68, 12, 0.31, ["aether", "monster", "hostile"],
                "aetheria_aether_valkyrie", 0.75, 2.0,
            ),
            _loot_table([("aetheria:aether_essence", 6, {"min": 1, "max": 2}), ("minecraft:feather", 4, 2)]),
            {
                "pal": ["e8f7ff", "7fd8f7", "c4d8ea", "f4bf32", "fff3a8", "3ce6ff"],
                "prop": (3, 0, 8, 8, 12, 11, 3),
                "extra": ["crown", "shoulders", "wings", "robe"],
                "glow": True,
                "gem": "f4bf32",
                "wing": "e8fdff",
            },
            ("#7fd8f7", "#fff3a8"),
        ),
        (
            "void_wraith",
            "Espectro do Vazio",
            "Void Wraith",
            _entity_bp_json(
                "void_wraith", 78, 14, 0.30, ["void", "monster", "hostile"],
                "aetheria_void_wraith", 0.75, 2.05,
            ),
            _loot_table([("minecraft:ender_pearl", 6, {"min": 1, "max": 2}), ("minecraft:amethyst_shard", 5, 2)]),
            {
                "pal": ["25123d", "170a29", "0e061a", "3b1c63", "090312", "ff4ce6"],
                "prop": (3, 0, 8, 8, 12, 12, 3),
                "extra": ["hood", "spikes", "robe", "cape"],
                "glow": True,
                "gem": "4ef2ff",
            },
            ("#170a29", "#ff4ce6"),
        ),
    ]

    for short, pt_name, en_name, bp_obj, loot_obj, model_cfg, egg in humanoid_entities:
        _wjson(BP / f"entities/{short}.json", bp_obj)
        _wjson(BP / f"loot_tables/entities/aetheria_{short}.json", loot_obj)
        _build_entity_model(short, model_cfg, RP, ROOT)
        _wjson(
            RP / f"entity/{short}.entity.json",
            {
                "format_version": "1.10.0",
                "minecraft:client_entity": {
                    "description": {
                        "identifier": f"aetheria:{short}",
                        "materials": {"default": "entity_alphatest"},
                        "textures": {"default": f"textures/entity/{short}"},
                        "geometry": {"default": f"geometry.aetheria.{short}"},
                        "animations": {
                            "walk": "animation.aetheria.walk",
                            "attack": "animation.aetheria.attack",
                        },
                        "scripts": {
                            "animate": [
                                {"walk": "query.modified_move_speed > 0.02"},
                                {"attack": "variable.attack_time > 0.0"},
                            ]
                        },
                        "render_controllers": ["controller.render.default"],
                        "spawn_egg": {"base_color": egg[0], "overlay_color": egg[1]},
                    }
                },
            },
        )
        lang_pt.append((f"entity.aetheria:{short}.name", pt_name))
        lang_en.append((f"entity.aetheria:{short}.name", en_name))

    # Entidade não-humanoide #1: magma_crawler (aracnídeo 6 patas)
    _wjson(
        BP / "entities/magma_crawler.json",
        _entity_bp_json(
            "magma_crawler", 46, 9, 0.34, ["demon", "arthropod", "monster", "hostile"],
            "aetheria_magma_crawler", 1.25, 0.85, fire_immune=True,
        ),
    )
    _wjson(
        BP / "loot_tables/entities/aetheria_magma_crawler.json",
        _loot_table([
            ("aetheria:ignis_shard", 5, {"min": 1, "max": 2}),
            ("minecraft:magma_cream", 4, 1),
            ("aetheria:soul_magma_crystal", 2, 1),
        ]),
    )
    _build_magma_crawler_model(RP, ROOT)
    _wjson(
        RP / "entity/magma_crawler.entity.json",
        {
            "format_version": "1.10.0",
            "minecraft:client_entity": {
                "description": {
                    "identifier": "aetheria:magma_crawler",
                    "materials": {"default": "entity_alphatest"},
                    "textures": {"default": "textures/entity/magma_crawler"},
                    "geometry": {"default": "geometry.aetheria.magma_crawler"},
                    "animations": {
                        "walk": "animation.aetheria.magma_crawler.walk",
                        "attack": "animation.aetheria.magma_crawler.attack",
                    },
                    "scripts": {
                        "animate": [
                            {"walk": "query.modified_move_speed > 0.02"},
                            {"attack": "variable.attack_time > 0.0"},
                        ]
                    },
                    "render_controllers": ["controller.render.default"],
                    "spawn_egg": {"base_color": "#2b0d14", "overlay_color": "#1ee6ff"},
                }
            },
        },
    )
    lang_pt.append(("entity.aetheria:magma_crawler.name", "Rastejador de Magma"))
    lang_en.append(("entity.aetheria:magma_crawler.name", "Magma Crawler"))

    # Entidade não-humanoide #2: soul_reaper (espectro flutuante sem pernas com foice)
    _wjson(
        BP / "entities/soul_reaper.json",
        _entity_bp_json(
            "soul_reaper", 62, 12, 0.31, ["undead", "demon", "monster", "hostile"],
            "aetheria_soul_reaper", 0.85, 2.1, fire_immune=True, kb_resist=0.35,
        ),
    )
    _wjson(
        BP / "loot_tables/entities/aetheria_soul_reaper.json",
        _loot_table([
            ("aetheria:soul_magma_crystal", 4, 1),
            ("aetheria:ignis_shard", 5, {"min": 1, "max": 2}),
            ("minecraft:bone", 4, {"min": 1, "max": 3}),
        ]),
    )
    _build_soul_reaper_model(RP, ROOT)
    _wjson(
        RP / "entity/soul_reaper.entity.json",
        {
            "format_version": "1.10.0",
            "minecraft:client_entity": {
                "description": {
                    "identifier": "aetheria:soul_reaper",
                    "materials": {"default": "entity_alphatest"},
                    "textures": {"default": "textures/entity/soul_reaper"},
                    "geometry": {"default": "geometry.aetheria.soul_reaper"},
                    "animations": {
                        "float": "animation.aetheria.soul_reaper.float",
                        "attack": "animation.aetheria.soul_reaper.attack",
                    },
                    "scripts": {
                        "animate": [
                            "float",
                            {"attack": "variable.attack_time > 0.0"},
                        ]
                    },
                    "render_controllers": ["controller.render.default"],
                    "spawn_egg": {"base_color": "#0d1b2a", "overlay_color": "#38f3ff"},
                }
            },
        },
    )
    lang_pt.append(("entity.aetheria:soul_reaper.name", "Ceifador de Almas"))
    lang_en.append(("entity.aetheria:soul_reaper.name", "Soul Reaper"))

    # ------------------------- 6. 3 SPAWN RULES NATURAIS DO NETHER -------------------------
    _wjson(BP / "spawn_rules/cinder_demon.json", _nether_spawn_rule("cinder_demon", 45, 1, 2))
    _wjson(BP / "spawn_rules/magma_crawler.json", _nether_spawn_rule("magma_crawler", 55, 1, 3))
    _wjson(BP / "spawn_rules/soul_reaper.json", _nether_spawn_rule("soul_reaper", 35, 1, 2))

    _append_lang(RP / "texts/pt_BR.lang", lang_pt)
    _append_lang(RP / "texts/en_US.lang", lang_en)


# --------------------------------------------------------------- DIMENSIONS_JS
DIMENSIONS_JS = r'''
// ---------- Dimensões & Reinos de Aetheria RPG v4.0 (Bedrock 1.21.90+ / @minecraft/server 2.0.0) ----------
const REALM_META = {
  overworld: { id: "overworld", name: "Reino de Aetheria", color: "§a", minLvl: 1 },
  nether:    { id: "nether",    name: "Umbra Pyra",        color: "§c", minLvl: 5 },
  aether:    { id: "aether",    name: "Éter Celeste",      color: "§b", minLvl: 8 },
  void:      { id: "void",      name: "Abismo Estelar",    color: "§5", minLvl: 12 }
};
const dimPortalCd = new Map();
const _activeBuilds = new Set();

function currentRealm(p) {
  try {
    const dimId = p.dimension?.id ?? "minecraft:overworld";
    if (dimId === "minecraft:nether") return { id: "nether", name: "Umbra Pyra", color: "§c" };
    if (dimId === "minecraft:the_end") return { id: "void", name: "Abismo Estelar", color: "§5" };
    const loc = p.location;
    if (loc && loc.y >= 195 && Math.abs(loc.x - 40000) <= 300 && Math.abs(loc.z - 40000) <= 300) {
      return { id: "aether", name: "Éter Celeste", color: "§b" };
    }
  } catch (e) {}
  return { id: "overworld", name: "Reino de Aetheria", color: "§a" };
}

function _setBlk(dim, x, y, z, typeId) {
  try {
    dim.setBlockType({ x: Math.floor(x), y: Math.floor(y), z: Math.floor(z) }, typeId);
  } catch (e) {
    try { dim.getBlock({ x: Math.floor(x), y: Math.floor(y), z: Math.floor(z) })?.setType(typeId); } catch (e2) {}
  }
}

function _fillVol(dim, x1, y1, z1, x2, y2, z2, typeId) {
  const fx = Math.min(Math.floor(x1), Math.floor(x2)), tx = Math.max(Math.floor(x1), Math.floor(x2));
  const fy = Math.min(Math.floor(y1), Math.floor(y2)), ty = Math.max(Math.floor(y1), Math.floor(y2));
  const fz = Math.min(Math.floor(z1), Math.floor(z2)), tz = Math.max(Math.floor(z1), Math.floor(z2));
  try {
    const vol = new BlockVolume({ x: fx, y: fy, z: fz }, { x: tx, y: ty, z: tz });
    dim.fillBlocks(vol, typeId, { ignoreChunkBoundErrors: true });
    return;
  } catch (e) {
    try {
      const vol = new BlockVolume({ x: fx, y: fy, z: fz }, { x: tx, y: ty, z: tz });
      dim.fillBlocks(vol, typeId);
      return;
    } catch (e2) {}
  }
  // Fallback seguro para pequenos volumes caso o chunk ainda esteja em borda
  if ((tx - fx + 1) * (ty - fy + 1) * (tz - fz + 1) <= 64) {
    for (let x = fx; x <= tx; x++) {
      for (let y = fy; y <= ty; y++) {
        for (let z = fz; z <= tz; z++) _setBlk(dim, x, y, z, typeId);
      }
    }
  }
}

// Executa operações de construção fatiadas por tick (zero lag mobile, zero timeout, sem Cheats)
function _runBuildOps(dim, ops) {
  return new Promise((resolve) => {
    let idx = 0;
    const step = () => {
      let fillBudget = 4;
      let setBudget = 28;
      while (idx < ops.length && fillBudget > 0 && setBudget > 0) {
        const op = ops[idx++];
        if (op[0] === "fill") {
          _fillVol(dim, op[1], op[2], op[3], op[4], op[5], op[6], op[7]);
          fillBudget--;
        } else {
          _setBlk(dim, op[1], op[2], op[3], op[4]);
          setBudget--;
        }
      }
      if (idx < ops.length) system.runTimeout(step, 1);
      else resolve();
    };
    system.runTimeout(step, 1);
  });
}

function _isPassableAir(blk) {
  if (!blk) return false;
  try {
    if (blk.isAir) return true;
    const id = blk.typeId;
    return id === "minecraft:air" || id === "minecraft:cave_air";
  } catch (e) {
    return false;
  }
}

function _isSolidFloor(blk) {
  if (!blk) return false;
  try {
    if (blk.isAir || blk.isLiquid) return false;
    const id = blk.typeId;
    return id !== "minecraft:air" && id !== "minecraft:cave_air" && id !== "minecraft:lava" && id !== "minecraft:flowing_lava" && id !== "minecraft:water" && id !== "minecraft:fire" && id !== "minecraft:soul_fire";
  } catch (e) {
    return false;
  }
}

// Localiza um ponto aberto seguro (2 blocos de ar acima de bloco sólido) para spawns sem sufocar em paredes
function findOpenSpot(dim, x, y, z) {
  const ix = Math.floor(x), iy = Math.floor(y), iz = Math.floor(z);
  const offsets = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8];
  for (const dy of offsets) {
    const cy = iy + dy;
    if (cy < 5 || cy > 310) continue;
    try {
      const below = dim.getBlock({ x: ix, y: cy - 1, z: iz });
      const feet = dim.getBlock({ x: ix, y: cy, z: iz });
      const head = dim.getBlock({ x: ix, y: cy + 1, z: iz });
      if (_isSolidFloor(below) && _isPassableAir(feet) && _isPassableAir(head)) {
        return { x: ix + 0.5, y: cy + 0.1, z: iz + 0.5 };
      }
    } catch (e) {}
  }
  return null;
}

// Escaneia Y=38..90 em busca de caverna aberta natural no Nether; se não houver, retorna Y=66 para escavar catedral abobadada
function _findNetherCavernY(dim, cx, cz) {
  try {
    for (let y = 40; y <= 84; y++) {
      const floor = dim.getBlock({ x: cx, y: y - 1, z: cz });
      if (!_isSolidFloor(floor)) continue;
      let airRun = 0;
      for (let h = 0; h < 7; h++) {
        if (_isPassableAir(dim.getBlock({ x: cx, y: y + h, z: cz }))) airRun++;
        else break;
      }
      if (airRun >= 7) return y;
    }
  } catch (e) {}
  return 66;
}

// 1) UMBRA PYRA — Catedral Abobadada de Obsidiana, Cinzas & Magma Azul (anti-soterramento)
async function _buildNetherCitadel(dim, anchorY) {
  const X = 64, Y = anchorY, Z = 64;
  const ops = [];
  const fill = (x1, y1, z1, x2, y2, z2, id) => ops.push(["fill", x1, y1, z1, x2, y2, z2, id]);
  const set = (x, y, z, id) => ops.push(["set", x, y, z, id]);

  // Passo 1: Escavar câmara abobadada em ar ANTES de construir (garante 0% soterramento)
  fill(X - 9, Y + 1, Z - 9, X + 9, Y + 7, Z + 9, "minecraft:air");
  fill(X - 7, Y + 8, Z - 7, X + 7, Y + 10, Z + 7, "minecraft:air");
  fill(X - 5, Y + 11, Z - 5, X + 5, Y + 12, Z + 5, "minecraft:air");

  // Passo 2: Teto abobadado de Obsidiana de Pyra + costelas de cristal azul
  fill(X - 10, Y + 8, Z - 10, X + 10, Y + 8, Z + 10, "aetheria:pyra_obsidian");
  fill(X - 7, Y + 8, Z - 7, X + 7, Y + 8, Z + 7, "minecraft:air");
  fill(X - 8, Y + 11, Z - 8, X + 8, Y + 11, Z + 8, "aetheria:pyra_obsidian");
  fill(X - 5, Y + 11, Z - 5, X + 5, Y + 11, Z + 5, "minecraft:air");
  fill(X - 6, Y + 13, Z - 6, X + 6, Y + 13, Z + 6, "aetheria:pyra_obsidian");
  fill(X - 1, Y + 13, Z - 1, X + 1, Y + 13, Z + 1, "aetheria:soul_magma_crystal");

  // Passo 3: Fundação dupla sólida + piso mosaico de Cinzas, Obsidiana de Pyra e Magma Azul
  fill(X - 10, Y - 2, Z - 10, X + 10, Y - 1, Z + 10, "aetheria:pyra_obsidian");
  fill(X - 10, Y, Z - 10, X + 10, Y, Z + 10, "aetheria:pyra_obsidian");
  fill(X - 8, Y, Z - 8, X + 8, Y, Z + 8, "aetheria:ash_crust");
  fill(X - 5, Y, Z - 5, X + 5, Y, Z + 5, "minecraft:polished_blackstone");
  // Canais luminosos em cruz de Cristal de Magma Azul no piso
  fill(X - 8, Y, Z, X + 8, Y, Z, "aetheria:soul_magma_crystal");
  fill(X, Y, Z - 8, X, Y, Z + 8, "aetheria:soul_magma_crystal");

  // Passo 4: Paredes externas com 4 corredores abobadados abertos (N/S/L/O) para explorar o Nether
  fill(X - 10, Y + 1, Z - 10, X + 10, Y + 7, Z - 10, "aetheria:pyra_obsidian");
  fill(X - 10, Y + 1, Z + 10, X + 10, Y + 7, Z + 10, "aetheria:pyra_obsidian");
  fill(X - 10, Y + 1, Z - 10, X - 10, Y + 7, Z + 10, "aetheria:pyra_obsidian");
  fill(X + 10, Y + 1, Z - 10, X + 10, Y + 7, Z + 10, "aetheria:pyra_obsidian");
  // Escava os 4 portais/corredores de saída 3x5 até 14 blocos para fora
  fill(X - 1, Y + 1, Z - 15, X + 1, Y + 5, Z - 9, "minecraft:air");
  fill(X - 1, Y, Z - 15, X + 1, Y, Z - 10, "aetheria:ash_crust");
  fill(X - 1, Y + 1, Z + 9, X + 1, Y + 5, Z + 15, "minecraft:air");
  fill(X - 1, Y, Z + 10, X + 1, Y, Z + 15, "aetheria:ash_crust");
  fill(X - 15, Y + 1, Z - 1, X - 9, Y + 5, Z + 1, "minecraft:air");
  fill(X - 15, Y, Z - 1, X - 10, Y, Z + 1, "aetheria:ash_crust");
  fill(X + 9, Y + 1, Z - 1, X + 15, Y + 5, Z + 1, "minecraft:air");
  fill(X + 10, Y, Z - 1, X + 15, Y, Z + 1, "aetheria:ash_crust");

  // Passo 5: 8 Pilares monumentais + arcos superiores
  for (const [dx, dz] of [[-7, -7], [7, -7], [-7, 7], [7, 7]]) {
    fill(X + dx, Y + 1, Z + dz, X + dx, Y + 10, Z + dz, "aetheria:pyra_obsidian");
    set(X + dx, Y + 4, Z + dz, "aetheria:soul_magma_crystal");
    set(X + dx, Y + 8, Z + dz, "aetheria:runestone_block");
  }
  for (const [dx, dz] of [[-4, -4], [4, -4], [-4, 4], [4, 4]]) {
    fill(X + dx, Y + 1, Z + dz, X + dx, Y + 12, Z + dz, "aetheria:runestone_block");
    set(X + dx, Y + 1, Z + dz, "aetheria:pyra_obsidian");
    set(X + dx, Y + 6, Z + dz, "aetheria:soul_magma_crystal");
    set(X + dx, Y + 11, Z + dz, "aetheria:soul_magma_crystal");
  }
  // Arcos conectando pilares internos
  fill(X - 4, Y + 11, Z - 4, X + 4, Y + 11, Z - 4, "aetheria:pyra_obsidian");
  fill(X - 4, Y + 11, Z + 4, X + 4, Y + 11, Z + 4, "aetheria:pyra_obsidian");
  fill(X - 4, Y + 11, Z - 4, X - 4, Y + 11, Z + 4, "aetheria:pyra_obsidian");
  fill(X + 4, Y + 11, Z - 4, X + 4, Y + 11, Z + 4, "aetheria:pyra_obsidian");

  // Passo 6: 4 Braseiros de Fogo de Alma Azul
  for (const [bx, bz] of [[-6, -2], [6, -2], [-6, 2], [6, 2]]) {
    set(X + bx, Y + 1, Z + bz, "minecraft:polished_blackstone_bricks");
    set(X + bx, Y + 2, Z + bz, "minecraft:soul_soil");
    set(X + bx, Y + 3, Z + bz, "minecraft:soul_fire");
  }

  // Passo 7: Altar Central & Plataforma de Pouso Segura
  fill(X - 2, Y + 1, Z - 2, X + 2, Y + 1, Z + 2, "minecraft:polished_blackstone");
  for (const [cx, cz] of [[-2, -2], [2, -2], [-2, 2], [2, 2]]) {
    set(X + cx, Y + 1, Z + cz, "aetheria:soul_magma_crystal");
  }
  set(X, Y + 1, Z, "aetheria:portal_core_block");
  // Garante ar limpo diretamente sobre o altar de pouso
  fill(X - 2, Y + 2, Z - 2, X + 2, Y + 6, Z + 2, "minecraft:air");

  await _runBuildOps(dim, ops);
}

// Helper: gera cone invertido orgânico para ilhas flutuantes do Éter Celeste
function _pushSkyIsland(ops, cx, cy, cz, radius, depth, topBlock, rimBlock) {
  // Limpa espaço aéreo acima da ilha
  ops.push(["fill", cx - radius, cy + 1, cz - radius, cx + radius, cy + 8, cz + radius, "minecraft:air"]);
  // Cone invertido em camadas (de baixo para cima)
  for (let d = depth; d >= 1; d--) {
    const r = Math.max(0, Math.round(radius * (1 - d / (depth + 1.1))));
    const y = cy - d;
    const mat = d === depth ? "aetheria:aether_crystal_block" : "aetheria:aether_stone";
    ops.push(["fill", cx - r, y, cz - r, cx + r, y, cz + r, mat]);
    if (r >= 2) {
      ops.push(["fill", cx - (r - 1), y, cz - r - 1, cx + (r - 1), y, cz + r + 1, "aetheria:aether_stone"]);
      ops.push(["fill", cx - r - 1, y, cz - (r - 1), cx + r + 1, y, cz + (r - 1), "aetheria:aether_stone"]);
    }
  }
  // Topo arredondado orgânico (octógono via dois retângulos cruzados)
  const r2 = Math.max(1, radius - 2);
  ops.push(["fill", cx - radius, cy, cz - r2, cx + radius, cy, cz + r2, rimBlock]);
  ops.push(["fill", cx - r2, cy, cz - radius, cx + r2, cy, cz + radius, rimBlock]);
  ops.push(["fill", cx - (radius - 1), cy, cz - (radius - 1), cx + (radius - 1), cy, cz + (radius - 1), topBlock]);
}

// Helper: ponte arqueada entre ilhas do Éter Celeste
function _pushArchedBridge(ops, x0, z0, x1, z1, baseY) {
  const steps = Math.max(Math.abs(x1 - x0), Math.abs(z1 - z0));
  const alongZ = Math.abs(z1 - z0) >= Math.abs(x1 - x0);
  for (let i = 0; i <= steps; i++) {
    const t = steps === 0 ? 0 : i / steps;
    const arch = Math.round(Math.sin(t * Math.PI) * 2.2);
    const x = Math.round(x0 + (x1 - x0) * t);
    const z = Math.round(z0 + (z1 - z0) * t);
    const y = baseY + arch;
    if (alongZ) {
      ops.push(["fill", x - 1, y, z, x + 1, y, z, "minecraft:quartz_block"]);
      ops.push(["set", x, y, z, "minecraft:cyan_stained_glass"]);
      ops.push(["fill", x - 1, y + 1, z, x + 1, y + 4, z, "minecraft:air"]);
      if (i % 4 === 2) {
        ops.push(["set", x - 1, y + 1, z, "aetheria:aether_crystal_block"]);
        ops.push(["set", x + 1, y + 1, z, "aetheria:aether_crystal_block"]);
      }
    } else {
      ops.push(["fill", x, y, z - 1, x, y, z + 1, "minecraft:quartz_block"]);
      ops.push(["set", x, y, z, "minecraft:cyan_stained_glass"]);
      ops.push(["fill", x, y + 1, z - 1, x, y + 4, z + 1, "minecraft:air"]);
      if (i % 4 === 2) {
        ops.push(["set", x, y + 1, z - 1, "aetheria:aether_crystal_block"]);
        ops.push(["set", x, y + 1, z + 1, "aetheria:aether_crystal_block"]);
      }
    }
  }
}

// 2) ÉTER CELESTE — 4 Ilhas Flutuantes Orgânicas, Pontes Arqueadas, Árvore de Cristal Âmbar e Pilares Luminosos
async function _buildAetherArchipelago(dim) {
  const X = 40000, Y = 238, Z = 40000;
  const ops = [];
  const fill = (x1, y1, z1, x2, y2, z2, id) => ops.push(["fill", x1, y1, z1, x2, y2, z2, id]);
  const set = (x, y, z, id) => ops.push(["set", x, y, z, id]);

  // Ilha 1: Santuário Central (raio 9, cone 8)
  _pushSkyIsland(ops, X, Y, Z, 9, 8, "minecraft:grass_block", "aetheria:aether_stone");
  fill(X - 5, Y, Z - 5, X + 5, Y, Z + 5, "aetheria:aether_stone");
  fill(X - 3, Y, Z - 3, X + 3, Y, Z + 3, "minecraft:quartz_block");
  set(X, Y, Z, "aetheria:portal_core_block");

  // 4 Pilares de Cristal Luminoso na praça central
  for (const [dx, dz] of [[-5, -5], [5, -5], [-5, 5], [5, 5]]) {
    fill(X + dx, Y + 1, Z + dz, X + dx, Y + 4, Z + dz, "minecraft:quartz_block");
    set(X + dx, Y + 5, Z + dz, "aetheria:aether_crystal_block");
    set(X + dx, Y + 6, Z + dz, "minecraft:glowstone");
  }

  // Árvore Gigante de Cristal Âmbar no Santuário Central (X-5, Z+1)
  const tx = X - 6, tz = Z;
  fill(tx, Y + 1, tz, tx + 1, Y + 6, tz + 1, "minecraft:oak_log");
  set(tx, Y + 2, tz, "aetheria:ambar_ore");
  set(tx + 1, Y + 4, tz + 1, "aetheria:ambar_ore");
  // Copa luminosa de âmbar e cristal
  fill(tx - 2, Y + 6, tz - 2, tx + 3, Y + 7, tz + 3, "minecraft:yellow_stained_glass");
  fill(tx - 1, Y + 8, tz - 1, tx + 2, Y + 9, tz + 2, "minecraft:yellow_stained_glass");
  set(tx, Y + 10, tz, "aetheria:aether_crystal_block");
  set(tx + 1, Y + 10, tz + 1, "aetheria:aether_crystal_block");
  for (const [ax, ay, az] of [[-2, 7, 0], [3, 7, 1], [0, 8, -1], [1, 8, 2], [0, 6, 3]]) {
    set(tx + ax, Y + ay, tz + az, "aetheria:ambar_ore");
  }
  set(tx, Y + 7, tz, "minecraft:glowstone");
  set(tx + 1, Y + 8, tz + 1, "minecraft:glowstone");

  // Ilha 2 (Norte): Minas Celestes (raio 6, cone 6) + Ponte Arqueada
  _pushSkyIsland(ops, X, Y + 1, Z - 25, 6, 6, "aetheria:aether_stone", "minecraft:quartz_block");
  _pushArchedBridge(ops, X, Z - 9, X, Z - 19, Y);
  for (const [ox, oy, oz] of [[-3, 1, -23], [-2, 2, -25], [2, 1, -26], [3, 2, -24], [0, 2, -27], [-1, 1, -27]]) {
    set(X + ox, Y + oy, Z + oz, "aetheria:aether_ore");
  }
  fill(X, Y + 2, Z - 25, X, Y + 5, Z - 25, "aetheria:aether_crystal_block");

  // Ilha 3 (Leste): Jardim de Âmbar (raio 6, cone 6) + Ponte Arqueada
  _pushSkyIsland(ops, X + 25, Y + 1, Z, 6, 6, "minecraft:grass_block", "aetheria:aether_stone");
  _pushArchedBridge(ops, X + 9, Z, X + 19, Z, Y);
  for (const [ox, oz] of [[22, -3], [27, -2], [23, 3], [27, 2]]) {
    set(X + ox, Y + 2, Z + oz, "aetheria:ambar_ore");
  }
  fill(X + 25, Y + 2, Z, X + 25, Y + 4, Z, "minecraft:oak_log");
  fill(X + 24, Y + 5, Z - 1, X + 26, Y + 6, Z + 1, "minecraft:yellow_stained_glass");
  set(X + 25, Y + 7, Z, "aetheria:aether_crystal_block");

  // Ilha 4 (Sul): Coliseu das Sentinelas (raio 8, cone 7) + Ponte Arqueada
  _pushSkyIsland(ops, X, Y, Z + 27, 8, 7, "aetheria:aether_stone", "minecraft:quartz_block");
  _pushArchedBridge(ops, X, Z + 9, X, Z + 19, Y);
  fill(X - 5, Y, Z + 22, X + 5, Y, Z + 32, "minecraft:quartz_block");
  fill(X - 3, Y, Z + 24, X + 3, Y, Z + 30, "aetheria:aether_stone");
  for (const [dx, dz] of [[-6, 21], [6, 21], [-6, 33], [6, 33], [-7, 27], [7, 27]]) {
    fill(X + dx, Y + 1, Z + dz, X + dx, Y + 5, Z + dz, "minecraft:quartz_block");
    set(X + dx, Y + 6, Z + dz, "aetheria:aether_crystal_block");
  }

  await _runBuildOps(dim, ops);
}

// 3) ABISMO ESTELAR — Cidadela do Vazio em Forma de Estrela (4 Bastiões + Arena Central)
async function _buildVoidCitadel(dim) {
  const X = 12000, Y = 100, Z = 12000;
  const ops = [];
  const fill = (x1, y1, z1, x2, y2, z2, id) => ops.push(["fill", x1, y1, z1, x2, y2, z2, id]);
  const set = (x, y, z, id) => ops.push(["set", x, y, z, id]);

  // Limpa espaço aéreo sobre toda a cidadela
  fill(X - 11, Y + 1, Z - 11, X + 11, Y + 10, Z + 11, "minecraft:air");

  // Quilha inferior escalonada de obsidiana & obsidiana chorona
  fill(X - 4, Y - 3, Z - 4, X + 4, Y - 3, Z + 4, "minecraft:obsidian");
  fill(X - 7, Y - 2, Z - 7, X + 7, Y - 2, Z + 7, "minecraft:crying_obsidian");
  fill(X - 9, Y - 1, Z - 9, X + 9, Y - 1, Z + 9, "minecraft:obsidian");

  // Arena Central octogonal (raio 10)
  fill(X - 10, Y, Z - 7, X + 10, Y, Z + 7, "minecraft:obsidian");
  fill(X - 7, Y, Z - 10, X + 7, Y, Z + 10, "minecraft:obsidian");
  fill(X - 8, Y, Z - 8, X + 8, Y, Z + 8, "minecraft:end_bricks");
  fill(X - 5, Y, Z - 5, X + 5, Y, Z + 5, "minecraft:purpur_block");
  fill(X - 3, Y, Z - 3, X + 3, Y, Z + 3, "minecraft:end_bricks");
  // Runa estelar de obsidiana chorona e ametista no piso
  fill(X - 8, Y, Z, X + 8, Y, Z, "minecraft:crying_obsidian");
  fill(X, Y, Z - 8, X, Y, Z + 8, "minecraft:crying_obsidian");
  for (const [ax, az] of [[-4, -4], [4, -4], [-4, 4], [4, 4]]) {
    set(X + ax, Y, Z + az, "minecraft:amethyst_block");
  }
  set(X, Y, Z, "aetheria:portal_core_block");

  // 4 Monólitos Internos com lanternas de alma e ametista
  for (const [dx, dz] of [[-6, -6], [6, -6], [-6, 6], [6, 6]]) {
    fill(X + dx, Y + 1, Z + dz, X + dx, Y + 6, Z + dz, "aetheria:runestone_block");
    set(X + dx, Y + 1, Z + dz, "minecraft:obsidian");
    set(X + dx, Y + 4, Z + dz, "minecraft:amethyst_block");
    set(X + dx, Y + 7, Z + dz, "minecraft:crying_obsidian");
    set(X + dx, Y + 8, Z + dz, "minecraft:soul_lantern");
  }

  // 4 Bastiões Estelares Externos (Norte, Sul, Leste, Oeste) + braços da estrela
  const arms = [
    [0, -1],
    [0, 1],
    [1, 0],
    [-1, 0],
  ];
  for (const [dx, dz] of arms) {
    // Braço de ligação (distância 10..14)
    if (dz !== 0) {
      const zA = Z + dz * 10, zB = Z + dz * 14;
      fill(X - 2, Y - 1, zA, X + 2, Y, zB, "minecraft:obsidian");
      fill(X - 1, Y, zA, X + 1, Y, zB, "minecraft:purpur_block");
      fill(X, Y, zA, X, Y, zB, "minecraft:crying_obsidian");
      fill(X - 2, Y + 1, zA, X + 2, Y + 6, zB, "minecraft:air");
    } else {
      const xA = X + dx * 10, xB = X + dx * 14;
      fill(xA, Y - 1, Z - 2, xB, Y, Z + 2, "minecraft:obsidian");
      fill(xA, Y, Z - 1, xB, Y, Z + 1, "minecraft:purpur_block");
      fill(xA, Y, Z, xB, Y, Z, "minecraft:crying_obsidian");
      fill(xA, Y + 1, Z - 2, xB, Y + 6, Z + 2, "minecraft:air");
    }
    // Bastião em ponta de estrela (centro a 17 blocos)
    const bx = X + dx * 17, bz = Z + dz * 17;
    fill(bx - 4, Y + 1, bz - 4, bx + 4, Y + 9, bz + 4, "minecraft:air");
    fill(bx - 3, Y - 1, bz - 3, bx + 3, Y, bz + 3, "minecraft:obsidian");
    fill(bx - 2, Y, bz - 2, bx + 2, Y, bz + 2, "minecraft:end_bricks");
    set(bx + dx * 4, Y, bz + dz * 4, "minecraft:crying_obsidian");
    set(bx + dx * 4, Y + 1, bz + dz * 4, "minecraft:amethyst_block");
    // Torreão do bastião
    fill(bx, Y + 1, bz, bx, Y + 5, bz, "minecraft:purpur_block");
    set(bx, Y + 6, bz, "minecraft:amethyst_block");
    set(bx, Y + 7, bz, "minecraft:soul_lantern");
    for (const [cx, cz] of [[-3, -3], [3, -3], [-3, 3], [3, 3]]) {
      set(bx + cx, Y + 1, bz + cz, "minecraft:crying_obsidian");
      set(bx + cx, Y + 2, bz + cz, "minecraft:soul_lantern");
    }
  }

  await _runBuildOps(dim, ops);
}

function travelToRealm(p, realmId) {
  const meta = REALM_META[realmId];
  if (!meta) return;
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
  if (lvl < meta.minLvl) {
    bar(p, `§c🔒 ${meta.name} exige Nível ${meta.minLvl}+ (você está no Nv.${lvl}).`);
    msg(p, `§cVocê precisa de Nível ${meta.minLvl}+ para viajar ao ${meta.color}${meta.name}§c.`);
    return;
  }

  let targetDim, dest, probeLoc;
  try {
    if (realmId === "overworld") {
      targetDim = world.getDimension("overworld");
      let sp = null;
      try { sp = p.getSpawnPoint(); } catch (e) {}
      const sx = sp?.x ?? 0, sz = sp?.z ?? 0;
      dest = { x: sx + 0.5, y: surfaceY(targetDim, sx, sz), z: sz + 0.5 };
      probeLoc = null;
    } else if (realmId === "nether") {
      targetDim = world.getDimension("nether");
      const savedY = world.getDynamicProperty("aetheria_nether_anchor_y");
      const ny = typeof savedY === "number" ? savedY : 66;
      dest = { x: 64.5, y: ny + 2.2, z: 64.5 };
      probeLoc = { x: 64, y: ny + 1, z: 64 };
    } else if (realmId === "aether") {
      targetDim = world.getDimension("overworld");
      dest = { x: 40000.5, y: 239.5, z: 40000.5 };
      probeLoc = { x: 40000, y: 238, z: 40000 };
    } else if (realmId === "void") {
      targetDim = world.getDimension("the_end");
      dest = { x: 12000.5, y: 101.2, z: 12000.5 };
      probeLoc = { x: 12000, y: 100, z: 12000 };
    }
  } catch (e) {
    msg(p, "§cNão foi possível acessar a dimensão solicitada.");
    return;
  }

  // Pré-buffs de segurança ANTES do teleporte dimensional
  try {
    p.addEffect("slow_falling", 260, { amplifier: 0, showParticles: false });
    p.addEffect("resistance", 220, { amplifier: 4, showParticles: false });
    p.addEffect("fire_resistance", 260, { amplifier: 0, showParticles: false });
  } catch (e) {}

  try {
    particles(p.dimension, p.location, "minecraft:endrod", 12);
    p.teleport(dest, { dimension: targetDim });
    sound(targetDim, dest, "mob.endermen.portal");
    const sub = realmId === "nether" ? "§7Submundo de Cinzas & Magma Azul" : "§7Travessia dimensional concluída!";
    title(p, `${meta.color}✦ ${meta.name.toUpperCase()}`, sub);
  } catch (e) {
    msg(p, "§cFalha ao teleportar para o reino.");
    return;
  }

  if (probeLoc) {
    let attempts = 0;
    const propKey = "aetheria_sanctuary_v4_" + realmId;
    const handle = system.runInterval(async () => {
      attempts++;
      let probe = null;
      try { probe = targetDim.getBlock(probeLoc); } catch (e) {}
      if (!probe) {
        if (attempts >= 25) system.clearRun(handle);
        return;
      }
      system.clearRun(handle);
      if (probe.typeId !== "aetheria:portal_core_block" || world.getDynamicProperty(propKey) !== true) {
        if (_activeBuilds.has(realmId)) return;
        _activeBuilds.add(realmId);
        title(p, "§b✦ PREPARANDO O REINO...", "§7Construindo estrutura via BlockVolume...");
        bar(p, "§b✦ Gerando o santuário do reino...");
        let finalDest = dest;
        try {
          if (realmId === "nether") {
            const anchorY = _findNetherCavernY(targetDim, 64, 64);
            world.setDynamicProperty("aetheria_nether_anchor_y", anchorY);
            finalDest = { x: 64.5, y: anchorY + 2.2, z: 64.5 };
            await _buildNetherCitadel(targetDim, anchorY);
          } else if (realmId === "aether") {
            await _buildAetherArchipelago(targetDim);
          } else if (realmId === "void") {
            await _buildVoidCitadel(targetDim);
          }
          world.setDynamicProperty(propKey, true);
        } catch (e) {
        } finally {
          _activeBuilds.delete(realmId);
        }
        try {
          if (valid(p)) {
            p.addEffect("slow_falling", 100, { amplifier: 0, showParticles: false });
            p.teleport(finalDest, { dimension: targetDim });
            bar(p, `${meta.color}✦ ${meta.name} pronto!`);
          }
        } catch (e) {}
      }
    }, 5);
  }
}

function spawnIgnisOverlord(p) {
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
  if (lvl < 7) {
    msg(p, "§c🔥 Ignaroth — Senhor das Cinzas exige Nível 7+.");
    bar(p, "§cNível 7+ necessário para invocar Ignaroth!");
    return;
  }
  if (p.dimension.id !== "minecraft:nether") {
    msg(p, "§c🔥 Viaje primeiro a §cUmbra Pyra (Nether)§c para invocar Ignaroth!");
    return;
  }
  const v = p.getViewDirection();
  const rawX = p.location.x + v.x * 8, rawZ = p.location.z + v.z * 8;
  const loc = findOpenSpot(p.dimension, rawX, p.location.y, rawZ) ?? { x: p.location.x, y: p.location.y + 1, z: p.location.z };
  try {
    const b = p.dimension.spawnEntity("aetheria:ignis_overlord", loc);
    b.nameTag = "§c🔥 Ignaroth — Senhor das Cinzas";
    bosses.add(b);
    title(p, "§c🔥 IGNAROTH DESPERTOU!", "§6O Senhor das Cinzas incendeia Umbra Pyra!");
    particles(p.dimension, loc, "minecraft:basic_flame_particle", 16);
    sound(p.dimension, loc, "mob.wither.spawn");
  } catch (e) {
    msg(p, "§cNão foi possível invocar Ignaroth aqui. Afaste-se de paredes.");
  }
}

async function dimensionForm(p) {
  const cur = currentRealm(p);
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
  const icons = typeof UI_ICONS !== "undefined" ? UI_ICONS : {};
  const f = new ActionFormData()
    .title("🌀 Portal dos Reinos")
    .body(`Reino atual: ${cur.color}${cur.name}§r · Seu Nível: §e${lvl}§r\n\nEscolha seu destino dimensional (agache sobre um Núcleo de Portal ou use o Orbe dos Reinos a qualquer momento):`)
    .button("§aReino de Aetheria\n§8Overworld · Nv. 1+", icons.dim_overworld)
    .button("§cUmbra Pyra\n§8Submundo de Cinzas & Magma Azul · Nv. 5+", icons.dim_nether)
    .button("§bÉter Celeste\n§8Arquipélago Flutuante · Nv. 8+", icons.dim_aether)
    .button("§5Abismo Estelar\n§8Cidadela do Eclipse · Nv. 12+", icons.dim_void)
    .button("§6🔥 Invocar Ignaroth\n§8Chefão de Umbra Pyra · Nv. 7+", icons.dim_nether);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  if (r.selection === 0) travelToRealm(p, "overworld");
  else if (r.selection === 1) travelToRealm(p, "nether");
  else if (r.selection === 2) travelToRealm(p, "aether");
  else if (r.selection === 3) travelToRealm(p, "void");
  else if (r.selection === 4) spawnIgnisOverlord(p);
}

function tickDimensions(tick) {
  if (tick % 20 === 0) {
    for (const p of world.getPlayers()) {
      const realm = currentRealm(p);

      // Física do Éter Celeste (gravidade leve + resgate se cair abaixo de Y=205)
      if (realm.id === "aether") {
        try {
          p.addEffect("jump_boost", 60, { amplifier: 1, showParticles: false });
          p.addEffect("slow_falling", 60, { amplifier: 0, showParticles: false });
          if (p.location.y < 205) {
            p.addEffect("slow_falling", 120, { amplifier: 0, showParticles: false });
            p.addEffect("resistance", 80, { amplifier: 4, showParticles: false });
            p.teleport({ x: 40000.5, y: 240, z: 40000.5 }, { dimension: p.dimension });
            bar(p, "§b☁ Ventos celestes resgataram você para a Ilha Central!");
            sound(p.dimension, p.location, "mob.endermen.portal");
          }
        } catch (e) {}
      }

      // Passiva do Manto Alado de Éter (aether_wings_chestplate)
      try {
        const chest = p.getComponent(EntityComponentTypes.Equippable)?.getEquipment(EquipmentSlot.Chest);
        if (chest?.typeId === "aetheria:aether_wings_chestplate") {
          p.addEffect("slow_falling", 60, { amplifier: 0, showParticles: false });
          p.addEffect("jump_boost", 60, { amplifier: 1, showParticles: false });
          p.addEffect("speed", 60, { amplifier: 0, showParticles: false });
          if (p.isSneaking) particles(p.dimension, p.location, "minecraft:endrod", 2);
        }
      } catch (e) {}

      // Detecção de agachar sobre Núcleo de Portal Dimensional (cooldown 60 ticks)
      if (p.isSneaking) {
        try {
          const lx = Math.floor(p.location.x), ly = Math.floor(p.location.y), lz = Math.floor(p.location.z);
          const under = p.dimension.getBlock({ x: lx, y: ly - 1, z: lz });
          const atFeet = p.dimension.getBlock({ x: lx, y: ly, z: lz });
          let skipPortal = false;
          try { const held = inv(p)?.getItem(p.selectedSlotIndex)?.typeId; skipPortal = held === "aetheria:ability_amulet" || !!(held && weaponInfo(held)); } catch (e) {}
          if (!skipPortal && (under?.typeId === "aetheria:portal_core_block" || atFeet?.typeId === "aetheria:portal_core_block")) {
            const now = system.currentTick;
            if ((dimPortalCd.get(p.id) ?? 0) <= now) {
              dimPortalCd.set(p.id, now + 60);
              dimensionForm(p);
            }
          }
        } catch (e) {}
      }
    }
  }

  // Ignaroth rastreado (spawn/evento); reconciliação completa só a cada ~60 s
  if (tick % 60 === 0) {
    for (const e of [...bosses]) {
      if (!valid(e) || e.typeId !== "aetheria:ignis_overlord") continue;
      try {
        const h = e.getComponent(EntityComponentTypes.Health);
        if (h && h.currentValue / h.effectiveMax < 0.5 && e.getDynamicProperty("ignis_phase2") !== true) {
          e.setDynamicProperty("ignis_phase2", true);
          for (let i = 0; i < 2; i++) {
            const sp = findOpenSpot(e.dimension, e.location.x + (i ? 3 : -3), e.location.y, e.location.z);
            if (sp) {
              try { e.dimension.spawnEntity(i === 0 ? "aetheria:cinder_demon" : "aetheria:soul_reaper", sp); } catch (err) {}
            }
          }
          for (const pl of world.getPlayers({ location: e.location, maxDistance: 32 })) {
            msg(pl, "§c🔥 Ignaroth convoca Demônios das Brasas e Ceifadores de Almas!");
          }
        }
      } catch (err) {}
    }
  }
  if (tick % 1200 === 0) {
    try { const nether = world.getDimension("nether"); for (const e of nether.getEntities({ type: "aetheria:ignis_overlord" })) if (![...bosses].some((b) => b.id === e.id)) bosses.add(e); } catch (e) {}
  }

  // Spawns ambientais seguros usando findOpenSpot (nunca nascem dentro de paredes sólidas)
  if (tick % 400 === 0 && perfPreset() !== "low") {
    for (const p of world.getPlayers()) {
      const realm = currentRealm(p);
      try {
        if (realm.id === "nether") {
          const netherTypes = ["aetheria:cinder_demon", "aetheria:magma_crawler", "aetheria:soul_reaper"];
          let near = 0;
          for (const t of netherTypes) near += p.dimension.getEntities({ type: t, location: p.location, maxDistance: 44 }).length;
          if (near < 4 && Math.random() < 0.55) {
            const a = Math.random() * Math.PI * 2;
            const dist = 12 + Math.random() * 8;
            const spot = findOpenSpot(p.dimension, p.location.x + Math.cos(a) * dist, p.location.y, p.location.z + Math.sin(a) * dist);
            if (spot) {
              const pick = netherTypes[Math.floor(Math.random() * netherTypes.length)];
              p.dimension.spawnEntity(pick, spot);
            }
          }
        } else if (realm.id === "aether") {
          const near = p.dimension.getEntities({ type: "aetheria:aether_valkyrie", location: p.location, maxDistance: 56 }).length;
          if (near < 3 && Math.random() < 0.5) {
            const spot = findOpenSpot(p.dimension, 40000 + (Math.random() - 0.5) * 10, 239, 40027 + (Math.random() - 0.5) * 10);
            if (spot) p.dimension.spawnEntity("aetheria:aether_valkyrie", spot);
          }
        } else if (realm.id === "void") {
          const near = p.dimension.getEntities({ type: "aetheria:void_wraith", location: p.location, maxDistance: 48 }).length;
          if (near < 3 && Math.random() < 0.5) {
            const a = Math.random() * Math.PI * 2;
            const spot = findOpenSpot(p.dimension, p.location.x + Math.cos(a) * 14, p.location.y, p.location.z + Math.sin(a) * 14);
            if (spot) p.dimension.spawnEntity("aetheria:void_wraith", spot);
          }
        }
      } catch (e) {}
    }
  }
}
'''
