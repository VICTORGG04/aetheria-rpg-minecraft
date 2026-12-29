#!/usr/bin/env python3
"""Gerador de ícones HD 32x32, modelos 3D voxel handheld (attachables) e emblemas Quick-Cast.

Uso via build_addon.py:
    import starter_items_gen
    starter_items_gen.gerar_itens_3d(BP, RP, ROOT)

Gera:
  - 2 itens Quick-Cast HUD emblem (BP/items/quick_cast_1.json, quick_cast_2.json) + ícones 32x32
  - 19 ícones HD 32x32 (8 relíquias iniciais + 8 armas Estágio 1 de classe + 3 armas míticas)
  - 19 geometrias 3D voxel (RP/models/entity/items/<item>.geo.json, 64x64 UV)
  - 19 texturas 64x64 (RP/textures/entity/items/<item>.png)
  - 19 attachables 3D handheld (RP/attachables/<item>.attachable.json)
  - 1 arquivo de animações 3D (RP/animations/items_3d.animation.json)
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw

# ---------------------------------------------------------------------------
# Helpers de cor, desenho 32x32 e empacotamento UV 64x64
# ---------------------------------------------------------------------------

RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]


def hex_rgb(c: str) -> RGB:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def shade(col: RGB, factor: float) -> RGB:
    boost = 8 if factor > 1.0 else 0
    return (
        max(0, min(255, int(col[0] * factor + boost))),
        max(0, min(255, int(col[1] * factor + boost))),
        max(0, min(255, int(col[2] * factor + boost))),
    )


def blend(c1: RGB, c2: RGB, t: float) -> RGB:
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def rgba(col: RGB, a: int = 255) -> RGBA:
    return (col[0], col[1], col[2], a)


def wjson(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def add_outline_and_glow(
    im: Image.Image,
    outline: RGBA = (18, 12, 26, 255),
    glow: Optional[RGB] = None,
) -> Image.Image:
    """Adiciona contorno nítido 1px e aura luminosa opcional para destacar no slot da hotbar."""
    w, h = im.size
    src = im.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dst = out.load()

    if glow is not None:
        for x in range(w):
            for y in range(h):
                if src[x, y][3] > 0:
                    continue
                near2 = False
                for dx in range(-2, 3):
                    for dy in range(-2, 3):
                        if dx == 0 and dy == 0:
                            continue
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 180:
                            if abs(dx) + abs(dy) <= 3:
                                near2 = True
                                break
                    if near2:
                        break
                if near2:
                    dst[x, y] = rgba(glow, 62)

    for x in range(w):
        for y in range(h):
            if src[x, y][3] > 0:
                dst[x, y] = src[x, y]
            else:
                adj = any(
                    0 <= x + dx < w and 0 <= y + dy < h and src[x + dx, y + dy][3] > 180
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                )
                if adj:
                    dst[x, y] = outline
    return out


def draw_sparkle(d: ImageDraw.ImageDraw, cx: int, cy: int, col: RGB, size: int = 2) -> None:
    d.point((cx, cy), fill=rgba((255, 255, 255)))
    for i in range(1, size + 1):
        a = 230 if i == 1 else 140
        c = rgba(col if i > 1 else blend(col, (255, 255, 255), 0.5), a)
        d.point((cx + i, cy), fill=c)
        d.point((cx - i, cy), fill=c)
        d.point((cx, cy + i), fill=c)
        d.point((cx, cy - i), fill=c)


def draw_gem(d: ImageDraw.ImageDraw, cx: int, cy: int, rx: int, ry: int, col: RGB) -> None:
    light = blend(col, (255, 255, 255), 0.55)
    dark = shade(col, 0.52)
    pts = [(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)]
    d.polygon(pts, fill=rgba(col))
    d.polygon([(cx, cy - ry), (cx, cy), (cx - rx, cy)], fill=rgba(light))
    d.polygon([(cx, cy), (cx + rx, cy), (cx, cy + ry)], fill=rgba(dark))
    d.point((cx - max(1, rx // 3), cy - max(1, ry // 2)), fill=rgba((255, 255, 255)))


# ---------------------------------------------------------------------------
# ÍCONES HD 32x32 — 2 Quick-Cast + 8 Relíquias + 8 Armas Estágio 1 + 3 Míticas
# ---------------------------------------------------------------------------

def icon_quick_cast(slot_num: int) -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if slot_num == 1:
        bg_outer = hex_rgb("0c2742")
        bg_inner = hex_rgb("144a75")
        rim = hex_rgb("f4bf32")
        rim_l = hex_rgb("fff2a6")
        bolt_main = hex_rgb("4df3ff")
        bolt_hi = hex_rgb("e8ffff")
        glow = hex_rgb("35d8ff")
    else:
        bg_outer = hex_rgb("2c0f47")
        bg_inner = hex_rgb("591e87")
        rim = hex_rgb("f29d38")
        rim_l = hex_rgb("ffe699")
        bolt_main = hex_rgb("ff5ce1")
        bolt_hi = hex_rgb("ffe8fb")
        glow = hex_rgb("e04dff")

    oct_outer = [(9, 3), (22, 3), (28, 9), (28, 22), (22, 28), (9, 28), (3, 22), (3, 9)]
    oct_inner = [(10, 5), (21, 5), (26, 10), (26, 21), (21, 26), (10, 26), (5, 21), (5, 10)]
    d.polygon(oct_outer, fill=rgba(rim))
    d.line([(9, 3), (22, 3), (28, 9)], fill=rgba(rim_l), width=1)
    d.polygon(oct_inner, fill=rgba(bg_outer))
    d.ellipse([7, 7, 24, 24], fill=rgba(bg_inner))

    if slot_num == 1:
        bolt = [(18, 6), (10, 17), (15, 17), (12, 25), (22, 14), (17, 14)]
        d.polygon(bolt, fill=rgba(bolt_main))
        d.line([(17, 7), (12, 16)], fill=rgba(bolt_hi), width=1)
        d.line([(16, 15), (14, 22)], fill=rgba(bolt_hi), width=1)
        # Numeral "1" dourado no canto inferior direito
        d.rectangle([21, 19, 28, 28], fill=rgba(bg_outer))
        d.rectangle([21, 19, 28, 28], outline=rgba(rim))
        d.line([(24, 21), (24, 26)], fill=rgba(rim_l), width=2)
        d.point((23, 22), fill=rgba(rim_l))
        d.line([(23, 26), (26, 26)], fill=rgba(rim_l), width=1)
    else:
        bolt1 = [(14, 6), (8, 15), (12, 15), (10, 22), (17, 13), (13, 13)]
        bolt2 = [(21, 8), (15, 17), (19, 17), (17, 24), (24, 15), (20, 15)]
        d.polygon(bolt1, fill=rgba(bolt_main))
        d.polygon(bolt2, fill=rgba(blend(bolt_main, rim_l, 0.35)))
        d.line([(14, 7), (10, 14)], fill=rgba(bolt_hi), width=1)
        d.line([(21, 9), (17, 16)], fill=rgba(bolt_hi), width=1)
        # Numeral "2" dourado no canto inferior direito
        d.rectangle([21, 19, 28, 28], fill=rgba(bg_outer))
        d.rectangle([21, 19, 28, 28], outline=rgba(rim))
        d.line([(23, 21), (26, 21)], fill=rgba(rim_l), width=1)
        d.point((26, 22), fill=rgba(rim_l))
        d.line([(23, 23), (26, 23)], fill=rgba(rim_l), width=1)
        d.point((23, 24), fill=rgba(rim_l))
        d.point((23, 25), fill=rgba(rim_l))
        d.line([(23, 26), (26, 26)], fill=rgba(rim_l), width=1)

    draw_sparkle(d, 7, 7, bolt_hi, 1)
    draw_sparkle(d, 24, 7, bolt_hi, 1)
    return add_outline_and_glow(im, glow=glow)


def icon_class_scroll() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    wood = hex_rgb("8c5228")
    wood_d = hex_rgb("4f2c14")
    gold = hex_rgb("f4bf32")
    gold_l = hex_rgb("fff2a6")
    parch = hex_rgb("f0ddb0")
    parch_s = hex_rgb("d4ba82")
    parch_l = hex_rgb("fbf2d8")
    ink = hex_rgb("6b4a26")
    seal = hex_rgb("c92238")

    # Pergaminho desenrolado central
    d.polygon([(8, 7), (25, 7), (24, 24), (7, 24)], fill=rgba(parch))
    d.polygon([(8, 7), (13, 7), (12, 24), (7, 24)], fill=rgba(parch_l))
    d.polygon([(21, 7), (25, 7), (24, 24), (20, 24)], fill=rgba(parch_s))

    # Rolos superior e inferior com pontas douradas
    d.rectangle([5, 4, 27, 8], fill=rgba(parch_s))
    d.line([(6, 5), (26, 5)], fill=rgba(parch_l), width=1)
    d.rectangle([3, 4, 6, 8], fill=rgba(wood))
    d.rectangle([26, 4, 29, 8], fill=rgba(wood_d))
    d.rectangle([4, 3, 5, 9], fill=rgba(gold))
    d.rectangle([27, 3, 28, 9], fill=rgba(gold))

    d.rectangle([5, 23, 27, 27], fill=rgba(parch_s))
    d.line([(6, 24), (26, 24)], fill=rgba(parch_l), width=1)
    d.rectangle([3, 23, 6, 27], fill=rgba(wood))
    d.rectangle([26, 23, 29, 27], fill=rgba(wood_d))
    d.rectangle([4, 22, 5, 28], fill=rgba(gold))
    d.rectangle([27, 22, 28, 28], fill=rgba(gold))

    # Caligrafia arcana
    for y, x1, x2 in ((11, 10, 21), (14, 10, 19), (17, 10, 17), (20, 10, 15)):
        d.line([(x1, y), (x2, y)], fill=rgba(ink), width=1)
    d.point((10, 11), fill=rgba(seal))
    d.point((11, 11), fill=rgba(seal))

    # Selo de cera carmesim com estrela dourada
    d.ellipse([16, 16, 24, 24], fill=rgba(seal))
    d.ellipse([17, 17, 23, 23], outline=rgba(shade(seal, 0.7)))
    d.polygon([(20, 17), (21, 20), (20, 23), (19, 20)], fill=rgba(gold_l))
    d.polygon([(17, 20), (20, 19), (23, 20), (20, 21)], fill=rgba(gold))
    return add_outline_and_glow(im)


def icon_ability_amulet() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    gold = hex_rgb("f4bf32")
    gold_l = hex_rgb("fff2a6")
    gold_d = hex_rgb("a36a10")
    gem = hex_rgb("b54aff")

    # Corrente dourada
    d.arc([7, 2, 24, 18], start=190, end=350, fill=rgba(gold), width=2)
    d.arc([8, 3, 23, 17], start=200, end=340, fill=rgba(gold_l), width=1)
    d.line([(7, 10), (12, 15)], fill=rgba(gold), width=2)
    d.line([(24, 10), (19, 15)], fill=rgba(gold_d), width=2)

    # Moldura ornamentada do medalhão
    d.ellipse([8, 12, 23, 28], fill=rgba(gold))
    d.ellipse([9, 13, 22, 27], outline=rgba(gold_l))
    d.ellipse([10, 14, 21, 26], fill=rgba(gold_d))
    # Pontas ornamentais cardeais
    for px, py in ((15, 11), (16, 11), (15, 29), (16, 29), (7, 20), (24, 20)):
        d.point((px, py), fill=rgba(gold_l))

    # Gema ametista facetada
    draw_gem(d, 16, 20, 5, 6, gem)
    draw_sparkle(d, 12, 16, hex_rgb("f0ccff"), 2)
    return add_outline_and_glow(im, glow=hex_rgb("a84cff"))


def icon_dimensional_compass() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    brass = hex_rgb("e5b030")
    brass_l = hex_rgb("fff0a8")
    brass_d = hex_rgb("8c5d12")
    void_bg = hex_rgb("14102b")
    cyan = hex_rgb("3ef0ff")
    violet = hex_rgb("b84dff")

    # Argola superior do astrolábio
    d.ellipse([13, 2, 18, 7], outline=rgba(brass_l), width=2)
    # Anel externo dourado
    d.ellipse([4, 6, 27, 29], fill=rgba(brass))
    d.ellipse([5, 7, 26, 28], outline=rgba(brass_l))
    d.ellipse([7, 9, 24, 26], fill=rgba(brass_d))
    d.ellipse([8, 10, 23, 25], fill=rgba(void_bg))

    # Estrelas no mostrador dimensional
    for sx, sy in ((11, 13), (20, 14), (12, 22), (19, 21)):
        d.point((sx, sy), fill=rgba((210, 235, 255)))
    # Pontos cardeais
    for cx, cy in ((16, 8), (16, 27), (6, 18), (25, 18)):
        d.rectangle([cx - 1, cy - 1, cx, cy], fill=rgba(brass_l))

    # Agulha dimensional dupla (ciano + violeta)
    d.polygon([(16, 11), (19, 17), (16, 18), (13, 17)], fill=rgba(cyan))
    d.polygon([(16, 24), (19, 18), (16, 17), (13, 18)], fill=rgba(violet))
    d.ellipse([14, 16, 17, 19], fill=rgba((255, 255, 255)))
    draw_sparkle(d, 22, 11, cyan, 1)
    return add_outline_and_glow(im, glow=cyan)


def icon_runic_hammer() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    wood = hex_rgb("7a4a24")
    wood_d = hex_rgb("472811")
    gold = hex_rgb("f4bf32")
    gold_l = hex_rgb("fff2a6")
    steel = hex_rgb("9cb0c2")
    steel_l = hex_rgb("dceaf5")
    steel_d = hex_rgb("4d5d6e")
    rune = hex_rgb("4df3ff")

    # Cabo diagonal
    d.line([(6, 26), (19, 13)], fill=rgba(wood), width=4)
    d.line([(7, 27), (20, 14)], fill=rgba(wood_d), width=1)
    # Enrolamento de couro & pomo dourado
    for t in (9, 12):
        d.line([(t - 2, 29 - t), (t + 1, 32 - t)], fill=rgba(gold), width=1)
    d.ellipse([3, 24, 8, 29], fill=rgba(gold))
    d.point((5, 26), fill=rgba(gold_l))

    # Cabeça massiva do martelo rúnico
    d.polygon([(11, 8), (19, 3), (28, 12), (22, 19)], fill=rgba(steel))
    d.polygon([(11, 8), (19, 3), (21, 5), (13, 10)], fill=rgba(steel_l))
    d.polygon([(20, 17), (26, 10), (28, 12), (22, 19)], fill=rgba(steel_d))
    # Faixas douradas na cabeça
    d.line([(14, 6), (24, 16)], fill=rgba(gold), width=2)
    d.line([(15, 5), (25, 15)], fill=rgba(gold_l), width=1)
    # Runa ciano brilhante gravada
    d.line([(18, 9), (21, 12)], fill=rgba(rune), width=2)
    d.line([(21, 9), (18, 12)], fill=rgba(rune), width=1)
    draw_sparkle(d, 20, 10, rune, 1)
    return add_outline_and_glow(im, glow=hex_rgb("40d8ff"))


def icon_rift_crystal() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    core = hex_rgb("9b3df0")
    hi = hex_rgb("7df9ff")
    dk = hex_rgb("2d0d59")
    mid = hex_rgb("c86bff")

    # Cristal lateral esquerdo
    d.polygon([(9, 11), (14, 15), (12, 25), (7, 21)], fill=rgba(dk))
    d.polygon([(9, 11), (11, 16), (9, 23), (7, 21)], fill=rgba(core))
    # Cristal lateral direito
    d.polygon([(23, 12), (26, 20), (21, 25), (18, 16)], fill=rgba(dk))
    d.polygon([(23, 12), (24, 19), (21, 25), (20, 16)], fill=rgba(mid))
    # Espiral principal central
    d.polygon([(16, 3), (22, 12), (20, 26), (16, 29), (12, 26), (10, 12)], fill=rgba(core))
    d.polygon([(16, 3), (16, 29), (12, 26), (10, 12)], fill=rgba(mid))
    d.polygon([(16, 3), (16, 17), (12, 13)], fill=rgba(hi))
    d.line([(16, 5), (16, 24)], fill=rgba((245, 252, 255)), width=1)
    draw_sparkle(d, 10, 7, hi, 2)
    draw_sparkle(d, 23, 9, mid, 1)
    return add_outline_and_glow(im, glow=core)


def icon_aetheria_guide() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cover = hex_rgb("5c2794")
    cover_l = hex_rgb("8844c7")
    spine = hex_rgb("35135c")
    gold = hex_rgb("f4bf32")
    gold_l = hex_rgb("fff2a6")
    pages = hex_rgb("efe3c2")
    cyan = hex_rgb("6ef5ff")

    # Capa traseira e páginas
    d.rectangle([6, 4, 26, 28], fill=rgba(spine))
    d.rectangle([9, 24, 26, 27], fill=rgba(pages))
    d.line([(9, 25), (25, 25)], fill=rgba(hex_rgb("cbb88e")), width=1)
    # Capa principal
    d.rectangle([8, 4, 26, 24], fill=rgba(cover))
    d.line([(9, 5), (25, 5)], fill=rgba(cover_l), width=2)
    # Lombada com nervuras douradas
    d.rectangle([6, 4, 9, 27], fill=rgba(spine))
    for y in (8, 14, 20):
        d.line([(6, y), (9, y)], fill=rgba(gold), width=1)
    # Cantoneiras douradas
    for bx, by in ((23, 4), (23, 21), (10, 4), (10, 21)):
        d.rectangle([bx, by, bx + 2, by + 2], fill=rgba(gold))
    d.point((24, 5), fill=rgba(gold_l))

    # Emblema de cristal ciano na capa
    draw_gem(d, 17, 14, 4, 5, cyan)
    d.rectangle([12, 13, 13, 15], fill=rgba(gold_l))
    d.rectangle([21, 13, 22, 15], fill=rgba(gold_l))
    return add_outline_and_glow(im, glow=hex_rgb("7842c4"))


def icon_aetheria_map() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    parch = hex_rgb("edd69d")
    parch_d = hex_rgb("c7a665")
    parch_l = hex_rgb("faf0d2")
    land = hex_rgb("65a84d")
    land_l = hex_rgb("8ecf69")
    water = hex_rgb("3b8fd6")
    red = hex_rgb("d92638")
    mtn = hex_rgb("7f8a94")

    # Folha do mapa
    d.rectangle([4, 4, 27, 27], fill=rgba(parch))
    d.rectangle([5, 5, 26, 26], outline=rgba(parch_d))
    d.line([(5, 5), (26, 5)], fill=rgba(parch_l), width=1)
    # Continente
    d.polygon([(7, 12), (12, 7), (21, 8), (24, 15), (20, 23), (11, 24), (7, 18)], fill=rgba(land))
    d.polygon([(10, 12), (14, 9), (19, 11), (18, 17), (12, 19)], fill=rgba(land_l))
    # Rio serpenteante
    d.line([(20, 7), (17, 13), (19, 18), (16, 25)], fill=rgba(water), width=2)
    # Montanhas
    d.polygon([(9, 15), (12, 10), (15, 15)], fill=rgba(mtn))
    d.point((12, 11), fill=rgba((255, 255, 255)))
    # X vermelho do tesouro
    d.line([(19, 10), (23, 14)], fill=rgba(red), width=2)
    d.line([(23, 10), (19, 14)], fill=rgba(red), width=2)
    # Rosa dos ventos
    d.line([(9, 20), (9, 24)], fill=rgba(hex_rgb("8c5d12")), width=1)
    d.line([(7, 22), (11, 22)], fill=rgba(hex_rgb("8c5d12")), width=1)
    return add_outline_and_glow(im)


def icon_animator_orb() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    gold = hex_rgb("f4bf32")
    gold_l = hex_rgb("fff2a6")
    orb_d = hex_rgb("521a8c")
    orb_m = hex_rgb("9b3df0")
    orb_l = hex_rgb("dc9eff")

    # Anel orbital traseiro
    d.arc([2, 9, 29, 23], start=180, end=360, fill=rgba(gold), width=2)
    # Esfera cristalina
    d.ellipse([6, 6, 25, 25], fill=rgba(orb_d))
    d.ellipse([7, 7, 24, 24], fill=rgba(orb_m))
    d.ellipse([9, 8, 16, 15], fill=rgba(orb_l))
    d.point((11, 10), fill=rgba((255, 255, 255)))
    # Símbolo dourado de movimento / play no núcleo
    d.polygon([(13, 11), (22, 16), (13, 21)], fill=rgba(gold_l))
    d.polygon([(13, 16), (22, 16), (13, 21)], fill=rgba(gold))
    # Anel orbital frontal
    d.arc([2, 9, 29, 23], start=0, end=180, fill=rgba(gold_l), width=2)
    draw_sparkle(d, 25, 7, gold_l, 1)
    return add_outline_and_glow(im, glow=orb_m)


# --- 8 Armas Estágio 1 de Classe (exatos 8 slugs de classes_gen.py) ---

def icon_guerreiro_1_arma() -> Image.Image:
    """Machado de Batalha do Recruta (Guerreiro) — aço pesado + detalhe carmesim."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    wood = hex_rgb("7a4924")
    wood_d = hex_rgb("472810")
    steel = hex_rgb("9aa6b5")
    steel_l = hex_rgb("e2ebf5")
    steel_d = hex_rgb("4d5563")
    crimson = hex_rgb("d63a2f")
    gold = hex_rgb("e5b030")

    # Cabo longo diagonal
    d.line([(5, 27), (22, 10)], fill=rgba(wood), width=3)
    d.line([(6, 28), (23, 11)], fill=rgba(wood_d), width=1)
    d.ellipse([3, 25, 7, 29], fill=rgba(steel_d))
    # Fita carmesim
    d.line([(9, 23), (12, 26)], fill=rgba(crimson), width=2)
    # Lâmina dupla / machado largo
    d.polygon([(14, 7), (21, 3), (28, 10), (26, 17), (19, 17), (16, 12)], fill=rgba(steel))
    d.polygon([(21, 3), (28, 10), (26, 17), (24, 15), (25, 10), (20, 5)], fill=rgba(steel_l))
    d.polygon([(14, 7), (19, 17), (16, 12)], fill=rgba(steel_d))
    # Contralâmina traseira
    d.polygon([(11, 11), (15, 8), (17, 13), (12, 15)], fill=rgba(steel_d))
    # Colar dourado + gema carmesim
    d.rectangle([17, 10, 21, 14], fill=rgba(gold))
    d.rectangle([18, 11, 20, 13], fill=rgba(crimson))
    return add_outline_and_glow(im)


def icon_bruxo_1_arma() -> Image.Image:
    """Cajado Ocultista do Iniciado (Bruxo) — madeira sombria + cristal verde-eldritch."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    staff_c = hex_rgb("4b2a6b")
    staff_d = hex_rgb("231336")
    bone = hex_rgb("dfd5b8")
    fel = hex_rgb("6dff5a")
    fel_l = hex_rgb("d8ffd0")

    # Haste retorcida
    d.line([(5, 28), (12, 20), (15, 16), (20, 12)], fill=rgba(staff_c), width=3)
    d.line([(6, 28), (13, 20), (16, 16), (21, 12)], fill=rgba(staff_d), width=1)
    # Garras de osso envolvendo o cristal
    d.line([(16, 12), (14, 6), (18, 4)], fill=rgba(bone), width=2)
    d.line([(20, 16), (26, 15), (27, 10)], fill=rgba(bone), width=2)
    # Cristal verde-eldritch flutuante
    draw_gem(d, 22, 9, 4, 5, fel)
    draw_sparkle(d, 26, 5, fel_l, 2)
    draw_sparkle(d, 15, 8, fel, 1)
    return add_outline_and_glow(im, glow=fel)


def icon_mago_1_arma() -> Image.Image:
    """Cajado Arcano do Aprendiz (Mago) — azul-real + ouro + orbe solar/safira."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    wood = hex_rgb("2b55b8")
    wood_d = hex_rgb("152c6b")
    gold = hex_rgb("ffd84a")
    gold_d = hex_rgb("c28e18")
    orb = hex_rgb("42d4ff")

    # Haste azul-real com anéis dourados
    d.line([(5, 27), (19, 13)], fill=rgba(wood), width=3)
    d.line([(6, 28), (20, 14)], fill=rgba(wood_d), width=1)
    for x, y in ((9, 23), (14, 18), (18, 14)):
        d.line([(x - 1, y - 1), (x + 1, y + 1)], fill=rgba(gold), width=2)
    # Crescente dourada no topo
    d.arc([14, 3, 28, 17], start=110, end=340, fill=rgba(gold), width=2)
    d.arc([15, 4, 27, 16], start=120, end=330, fill=rgba(gold_d), width=1)
    # Orbe arcano brilhante
    d.ellipse([17, 5, 26, 14], fill=rgba(orb))
    d.ellipse([19, 6, 23, 10], fill=rgba((225, 252, 255)))
    draw_sparkle(d, 26, 5, gold, 2)
    return add_outline_and_glow(im, glow=orb)


def icon_paladino_1_arma() -> Image.Image:
    """Martelo Sagrado do Escudeiro (Paladino) — prata-marfim + ouro alado."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    haft = hex_rgb("8c6239")
    ivory = hex_rgb("e9e6dc")
    ivory_d = hex_rgb("a7a08c")
    gold = hex_rgb("f4bf32")
    gold_l = hex_rgb("fff4b8")

    # Cabo reto-diagonal com punho dourado
    d.line([(5, 27), (20, 12)], fill=rgba(haft), width=3)
    d.ellipse([3, 25, 7, 29], fill=rgba(gold))
    # Cabeça alada de marfim-prata
    d.polygon([(11, 9), (18, 3), (28, 13), (21, 19)], fill=rgba(ivory))
    d.polygon([(11, 9), (18, 3), (20, 5), (13, 11)], fill=rgba((255, 255, 255)))
    d.polygon([(19, 17), (26, 11), (28, 13), (21, 19)], fill=rgba(ivory_d))
    # Ponta superior dourada
    d.polygon([(22, 5), (27, 3), (25, 8)], fill=rgba(gold_l))
    # Cruz solar dourada no centro
    d.line([(16, 8), (22, 14)], fill=rgba(gold), width=2)
    d.line([(22, 8), (16, 14)], fill=rgba(gold_l), width=2)
    draw_sparkle(d, 26, 4, gold_l, 1)
    return add_outline_and_glow(im, glow=gold)


def icon_vampiro_1_arma() -> Image.Image:
    """Punhal Carmesim do Neófito (Vampiro) — lâmina curva obsidiana + rubi."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    obs = hex_rgb("35212d")
    obs_l = hex_rgb("6b495c")
    crimson = hex_rgb("e01b3f")
    crimson_l = hex_rgb("ff7a92")
    gold = hex_rgb("d9a326")

    # Lâmina curva estilizada
    d.polygon([(13, 17), (19, 9), (26, 4), (24, 12), (17, 20)], fill=rgba(obs))
    d.line([(14, 16), (25, 5)], fill=rgba(obs_l), width=2)
    # Canal de sangue rubi
    d.line([(15, 17), (23, 9)], fill=rgba(crimson), width=2)
    d.line([(18, 14), (22, 10)], fill=rgba(crimson_l), width=1)
    # Guarda em asa de morcego
    d.polygon([(8, 14), (13, 18), (18, 23), (15, 24), (12, 20), (8, 17)], fill=rgba(gold))
    # Punho e pomo rubi
    d.line([(7, 25), (12, 20)], fill=rgba(hex_rgb("1a0d14")), width=3)
    d.ellipse([4, 24, 9, 29], fill=rgba(crimson))
    d.point((6, 26), fill=rgba(crimson_l))
    return add_outline_and_glow(im, glow=crimson)


def icon_bardo_1_arma() -> Image.Image:
    """Alaúde do Trovador (Bardo) — madeira âmbar-dourada + esmeralda + cordas prateadas."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body = hex_rgb("d98634")
    body_l = hex_rgb("f5bc62")
    body_d = hex_rgb("8c4d19")
    em = hex_rgb("2e8b6e")
    em_l = hex_rgb("59d4ab")
    gold = hex_rgb("ffd24c")

    # Braço do alaúde
    d.line([(16, 15), (26, 5)], fill=rgba(body_d), width=3)
    d.line([(16, 14), (25, 5)], fill=rgba(em), width=1)
    # Cravelhas no topo
    d.polygon([(24, 4), (28, 4), (27, 8)], fill=rgba(gold))
    # Corpo em forma de pera
    d.ellipse([5, 12, 20, 27], fill=rgba(body))
    d.arc([6, 13, 19, 26], start=130, end=310, fill=rgba(body_l), width=2)
    d.arc([6, 13, 19, 26], start=320, end=120, fill=rgba(body_d), width=2)
    # Roseta sonora dourada e esmeralda
    d.ellipse([10, 17, 16, 23], fill=rgba(body_d), outline=rgba(gold))
    d.ellipse([12, 19, 14, 21], fill=rgba(em_l))
    # Cordas prateadas
    for off in (-1, 0, 1):
        d.line([(11 + off, 21 + off), (25 + off, 7 + off)], fill=rgba((240, 245, 250)), width=1)
    return add_outline_and_glow(im, glow=em_l)


def icon_arqueiro_1_arma() -> Image.Image:
    """Arco Recurvo do Batedor (Arqueiro) — carvalho + verde silvestre + flecha."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    wood = hex_rgb("8a5a2b")
    wood_l = hex_rgb("c99a5b")
    leaf = hex_rgb("4f7a32")
    leaf_l = hex_rgb("82c253")
    string_c = hex_rgb("e8edf2")
    steel = hex_rgb("d6e2eb")

    # Arco recurvo diagonal
    d.arc([4, 4, 28, 28], start=135, end=315, fill=rgba(wood), width=3)
    d.arc([5, 5, 27, 27], start=145, end=305, fill=rgba(wood_l), width=1)
    # Detalhes folhosos nas pontas e empunhadura
    d.ellipse([21, 5, 25, 9], fill=rgba(leaf_l))
    d.ellipse([5, 21, 9, 25], fill=rgba(leaf_l))
    d.rectangle([8, 8, 12, 12], fill=rgba(leaf))
    # Corda tensionada
    d.line([(23, 7), (7, 23)], fill=rgba(string_c), width=1)
    # Flecha engatilhada
    d.line([(9, 23), (25, 7)], fill=rgba(wood_l), width=2)
    d.polygon([(27, 5), (22, 6), (26, 10)], fill=rgba(steel))
    d.polygon([(7, 25), (10, 21), (11, 24)], fill=rgba(leaf_l))
    return add_outline_and_glow(im)


def icon_assassino_1_arma() -> Image.Image:
    """Adaga das Sombras do Gatuno (Assassino) — aço fumê + canal ametista."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    steel = hex_rgb("4a5163")
    steel_l = hex_rgb("9aa4bd")
    steel_d = hex_rgb("1c1f29")
    vio = hex_rgb("8a5cff")
    vio_l = hex_rgb("d4bfff")

    # Lâmina afiada e esguia
    d.polygon([(12, 18), (25, 5), (27, 5), (27, 7), (15, 20)], fill=rgba(steel))
    d.line([(13, 17), (26, 5)], fill=rgba(steel_l), width=1)
    d.line([(15, 19), (26, 8)], fill=rgba(steel_d), width=1)
    # Canal rúnico violeta
    d.line([(15, 16), (23, 8)], fill=rgba(vio), width=2)
    d.line([(17, 14), (22, 9)], fill=rgba(vio_l), width=1)
    # Guarda angular das sombras
    d.polygon([(9, 15), (17, 23), (15, 25), (7, 17)], fill=rgba(steel_d))
    d.line([(9, 16), (16, 23)], fill=rgba(vio), width=1)
    # Empunhadura & anel de pomo
    d.line([(6, 26), (11, 21)], fill=rgba(steel_d), width=3)
    d.ellipse([3, 24, 8, 29], outline=rgba(vio_l), width=2)
    return add_outline_and_glow(im, glow=vio)


# --- 3 Armas Míticas ---

def icon_celestial_blade() -> Image.Image:
    """Lâmina Celestial de Aetheria — espada mítica cristalina + guarda alada dourada."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blade = hex_rgb("7df9ff")
    blade_hi = hex_rgb("ffffff")
    blade_d = hex_rgb("2ba5d4")
    gold = hex_rgb("f4bf32")
    gold_l = hex_rgb("fff5b3")

    # Lâmina larga luminosa
    d.polygon([(11, 18), (25, 4), (28, 4), (28, 7), (14, 21)], fill=rgba(blade))
    d.line([(12, 18), (27, 4)], fill=rgba(blade_hi), width=2)
    d.line([(14, 20), (27, 7)], fill=rgba(blade_d), width=1)
    # Guarda alada dourada
    d.polygon([(7, 13), (12, 17), (15, 20), (19, 25), (15, 25), (11, 21), (7, 17)], fill=rgba(gold))
    d.line([(8, 14), (17, 23)], fill=rgba(gold_l), width=1)
    # Punho e cristal estelar no pomo
    d.line([(6, 26), (11, 21)], fill=rgba(hex_rgb("284b7a")), width=3)
    draw_gem(d, 5, 27, 3, 3, blade)
    draw_sparkle(d, 25, 5, blade_hi, 2)
    draw_sparkle(d, 15, 10, gold_l, 1)
    return add_outline_and_glow(im, glow=blade)


def icon_ignis_greatsword() -> Image.Image:
    """Espada Infernal de Ignis — obsidiana denteada + veios de magma flamejante."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    obs = hex_rgb("2b1b24")
    obs_l = hex_rgb("593842")
    lava = hex_rgb("ff5a1f")
    lava_hi = hex_rgb("ffd84a")
    iron = hex_rgb("4a3d45")

    # Lâmina denteada larga
    d.polygon([(10, 18), (24, 4), (28, 3), (28, 8), (15, 22)], fill=rgba(obs))
    d.line([(11, 17), (26, 4)], fill=rgba(obs_l), width=1)
    # Veios de magma incandescente
    d.line([(13, 18), (25, 6)], fill=rgba(lava), width=3)
    d.line([(15, 16), (24, 7)], fill=rgba(lava_hi), width=1)
    # Guarda com chifres de ferro escuro
    d.polygon([(6, 13), (12, 18), (19, 25), (16, 26), (11, 21), (6, 16)], fill=rgba(iron))
    d.ellipse([11, 17, 15, 21], fill=rgba(lava_hi))
    # Punho e brasa
    d.line([(6, 26), (11, 21)], fill=rgba(obs_l), width=3)
    d.ellipse([3, 25, 7, 29], fill=rgba(lava))
    draw_sparkle(d, 26, 5, lava_hi, 2)
    draw_sparkle(d, 19, 14, lava, 1)
    return add_outline_and_glow(im, glow=lava)


def icon_aether_lance() -> Image.Image:
    """Lança Astral do Éter Celeste — ponta alada turquesa + anéis dourados."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    shaft = hex_rgb("2d6ca8")
    shaft_l = hex_rgb("62b4f5")
    gold = hex_rgb("f4bf32")
    gold_l = hex_rgb("fff2a6")
    aether = hex_rgb("5ef7ff")

    # Haste longa esguia
    d.line([(4, 28), (19, 13)], fill=rgba(shaft), width=3)
    d.line([(4, 27), (18, 13)], fill=rgba(shaft_l), width=1)
    # Colar e asas douradas
    d.polygon([(14, 10), (19, 12), (22, 18), (17, 15)], fill=rgba(gold))
    d.line([(15, 11), (20, 16)], fill=rgba(gold_l), width=1)
    # Ponta de lança cristalina
    d.polygon([(18, 12), (28, 3), (21, 15)], fill=rgba(aether))
    d.line([(19, 12), (28, 3)], fill=rgba((255, 255, 255)), width=1)
    # Anel flutuante + base
    d.ellipse([11, 18, 15, 22], outline=rgba(gold_l), width=1)
    d.ellipse([2, 26, 6, 30], fill=rgba(gold))
    draw_sparkle(d, 26, 5, aether, 2)
    return add_outline_and_glow(im, glow=aether)


ICON_GENERATORS = {
    # 8 Relíquias iniciais
    "class_scroll": icon_class_scroll,
    "ability_amulet": icon_ability_amulet,
    "dimensional_compass": icon_dimensional_compass,
    "runic_hammer": icon_runic_hammer,
    "rift_crystal": icon_rift_crystal,
    "aetheria_guide": icon_aetheria_guide,
    "aetheria_map": icon_aetheria_map,
    "animator_orb": icon_animator_orb,
    # 8 Armas Estágio 1 das classes oficiais
    "guerreiro_1_arma": icon_guerreiro_1_arma,
    "bruxo_1_arma": icon_bruxo_1_arma,
    "mago_1_arma": icon_mago_1_arma,
    "paladino_1_arma": icon_paladino_1_arma,
    "vampiro_1_arma": icon_vampiro_1_arma,
    "bardo_1_arma": icon_bardo_1_arma,
    "arqueiro_1_arma": icon_arqueiro_1_arma,
    "assassino_1_arma": icon_assassino_1_arma,
    # 3 Armas Míticas
    "celestial_blade": icon_celestial_blade,
    "ignis_greatsword": icon_ignis_greatsword,
    "aether_lance": icon_aether_lance,
}


# ---------------------------------------------------------------------------
# MODELOS 3D VOXEL HANDHELD (64x64 UV + Attachables + Animações 1.21.90)
# ---------------------------------------------------------------------------

def _cube(
    origin: List[float],
    size: List[float],
    col: str,
    rot: Optional[List[float]] = None,
    piv: Optional[List[float]] = None,
    glow: bool = False,
) -> dict:
    return {
        "origin": origin,
        "size": size,
        "col": hex_rgb(col),
        "rot": rot,
        "piv": piv,
        "glow": glow,
    }


def build_item_3d_spec(item_id: str) -> Tuple[List[dict], List[dict], float, bool]:
    """Retorna (root_cubes, core_cubes, core_pivot_y, is_emissive) para cada um dos 19 itens."""
    # --- 8 Relíquias Iniciais ---
    if item_id == "class_scroll":
        root = [
            _cube([-3.5, 1.0, -0.5], [7.0, 8.0, 1.0], "f0ddb0"),  # pergaminho
            _cube([-4.5, 8.5, -1.0], [9.0, 1.6, 2.0], "d4ba82"),  # rolo superior
            _cube([-4.5, 0.0, -1.0], [9.0, 1.6, 2.0], "d4ba82"),  # rolo inferior
            _cube([-5.2, 8.7, -0.7], [0.8, 1.2, 1.4], "f4bf32"),  # ponta ouro topo E
            _cube([4.4, 8.7, -0.7], [0.8, 1.2, 1.4], "f4bf32"),   # ponta ouro topo D
            _cube([-5.2, 0.2, -0.7], [0.8, 1.2, 1.4], "f4bf32"),  # ponta ouro base E
            _cube([4.4, 0.2, -0.7], [0.8, 1.2, 1.4], "f4bf32"),   # ponta ouro base D
            _cube([0.5, 2.2, -0.9], [2.2, 2.2, 0.6], "c92238"),   # selo de cera
        ]
        return root, [], 5.0, False

    if item_id == "ability_amulet":
        root = [
            _cube([-2.5, 2.0, -0.8], [5.0, 5.0, 1.6], "f4bf32"),  # moldura ouro
            _cube([-1.5, 7.0, -0.6], [3.0, 1.2, 1.2], "e5b030"),  # elo superior
            _cube([-3.0, 3.8, -0.5], [0.8, 1.4, 1.0], "fff2a6"),  # filigrana E
            _cube([2.2, 3.8, -0.5], [0.8, 1.4, 1.0], "fff2a6"),   # filigrana D
            _cube([-0.7, 1.2, -0.5], [1.4, 0.9, 1.0], "fff2a6"),  # ponta inferior
        ]
        core = [
            _cube([-1.4, 3.1, -1.2], [2.8, 2.8, 2.4], "b54aff", rot=[0, 45, 45], piv=[0, 4.5, 0], glow=True),
        ]
        return root, core, 4.5, True

    if item_id == "dimensional_compass":
        root = [
            _cube([-3.2, 1.5, -1.0], [6.4, 6.4, 2.0], "e5b030"),  # corpo astrolábio
            _cube([-2.4, 2.3, -1.2], [4.8, 4.8, 2.4], "14102b"),  # mostrador estelar
            _cube([-1.0, 7.9, -0.5], [2.0, 1.4, 1.0], "fff0a8"),  # argola topo
            _cube([-3.8, 4.1, -0.5], [0.8, 1.2, 1.0], "fff0a8"),  # marcador oeste
            _cube([3.0, 4.1, -0.5], [0.8, 1.2, 1.0], "fff0a8"),   # marcador leste
        ]
        core = [
            _cube([-0.6, 3.5, -1.5], [1.2, 3.0, 3.0], "3ef0ff", rot=[0, 0, 25], piv=[0, 4.7, 0], glow=True),
            _cube([-0.5, 3.9, -1.6], [1.0, 1.6, 3.2], "b84dff", rot=[0, 0, -25], piv=[0, 4.7, 0], glow=True),
        ]
        return root, core, 4.7, True

    if item_id == "runic_hammer":
        root = [
            _cube([-0.8, -2.0, -0.8], [1.6, 12.0, 1.6], "7a4a24"),  # cabo
            _cube([-1.1, -3.2, -1.1], [2.2, 1.4, 2.2], "f4bf32"),   # pomo dourado
            _cube([-1.1, 8.2, -1.1], [2.2, 1.4, 2.2], "f4bf32"),    # colar
            _cube([-3.6, 9.6, -2.4], [7.2, 4.4, 4.8], "9cb0c2"),    # cabeça aço
            _cube([-3.9, 10.2, -1.8], [0.6, 3.2, 3.6], "dceaf5"),   # face impacto E
            _cube([3.3, 10.2, -1.8], [0.6, 3.2, 3.6], "dceaf5"),    # face impacto D
            _cube([-1.2, 10.8, -2.6], [2.4, 2.0, 5.2], "4df3ff", glow=True),  # runa ciano
        ]
        return root, [], 11.8, True

    if item_id == "rift_crystal":
        root = [
            _cube([-2.6, 1.2, -1.0], [1.8, 4.8, 1.8], "5a1a9e", rot=[0, 0, 18], piv=[-1.7, 2.5, 0], glow=True),
            _cube([0.9, 1.4, -1.0], [1.8, 4.4, 1.8], "7828cc", rot=[0, 0, -18], piv=[1.8, 2.5, 0], glow=True),
        ]
        core = [
            _cube([-1.5, 1.5, -1.5], [3.0, 7.6, 3.0], "9b3df0", rot=[0, 45, 0], piv=[0, 5.3, 0], glow=True),
            _cube([-0.9, 8.6, -0.9], [1.8, 2.2, 1.8], "7df9ff", rot=[0, 45, 0], piv=[0, 9.5, 0], glow=True),
        ]
        return root, core, 5.5, True

    if item_id == "aetheria_guide":
        root = [
            _cube([-3.2, 1.0, -1.4], [6.4, 8.2, 2.8], "5c2794"),  # capa grimório
            _cube([-3.5, 0.9, -1.5], [1.2, 8.4, 3.0], "35135c"),  # lombada
            _cube([-2.3, 1.4, -1.1], [5.2, 7.4, 2.2], "efe3c2"),  # páginas
            _cube([2.2, 7.8, -1.5], [1.2, 1.5, 3.0], "f4bf32"),   # cantoneira topo
            _cube([2.2, 0.9, -1.5], [1.2, 1.5, 3.0], "f4bf32"),   # cantoneira base
            _cube([-0.6, 3.8, -1.7], [2.2, 2.6, 0.5], "6ef5ff", glow=True),  # fecho cristal
        ]
        return root, [], 5.0, False

    if item_id == "aetheria_map":
        root = [
            _cube([-4.2, 1.2, -0.4], [8.4, 7.6, 0.8], "edd69d"),  # pergaminho
            _cube([-2.6, 2.4, -0.55], [4.4, 4.6, 0.3], "65a84d"), # continente
            _cube([0.6, 2.0, -0.6], [1.0, 5.4, 0.3], "3b8fd6"),   # rio
            _cube([1.6, 5.6, -0.65], [1.6, 1.6, 0.3], "d92638"),  # X vermelho
            _cube([-4.6, 1.0, -0.7], [0.8, 8.0, 1.4], "c7a665"),  # borda E
            _cube([3.8, 1.0, -0.7], [0.8, 8.0, 1.4], "c7a665"),   # borda D
        ]
        return root, [], 5.0, False

    if item_id == "animator_orb":
        root = [
            _cube([-3.8, 4.2, -3.8], [7.6, 0.7, 7.6], "f4bf32", rot=[22, 0, 15], piv=[0, 4.5, 0]),  # anel orbital
            _cube([-0.8, 0.6, -0.8], [1.6, 1.4, 1.6], "e5b030"),  # pedestal
        ]
        core = [
            _cube([-2.2, 2.4, -2.2], [4.4, 4.4, 4.4], "9b3df0", rot=[0, 45, 0], piv=[0, 4.6, 0], glow=True),
            _cube([-1.1, 3.5, -1.1], [2.2, 2.2, 2.2], "fff2a6", rot=[45, 45, 0], piv=[0, 4.6, 0], glow=True),
        ]
        return root, core, 4.6, True

    # --- 8 Armas Estágio 1 das Classes Oficiais ---
    if item_id == "guerreiro_1_arma":
        root = [
            _cube([-0.8, -3.0, -0.8], [1.6, 18.0, 1.6], "7a4924"),   # haste
            _cube([-1.1, -4.0, -1.1], [2.2, 1.2, 2.2], "4d5563"),    # pomo
            _cube([-1.2, 10.0, -1.2], [2.4, 3.6, 2.4], "e5b030"),    # colar dourado
            _cube([-0.9, 10.6, -1.4], [1.8, 2.4, 2.8], "d63a2f"),    # emblema carmesim
            _cube([1.2, 8.8, -0.7], [4.6, 6.2, 1.4], "9aa6b5"),      # lâmina principal
            _cube([5.4, 9.2, -0.5], [1.2, 5.4, 1.0], "e2ebf5"),      # gume brilhante
            _cube([-4.2, 9.6, -0.7], [3.0, 4.4, 1.4], "7f8b99"),     # contralâmina
            _cube([-0.7, 15.0, -0.7], [1.4, 2.2, 1.4], "e2ebf5"),    # ponta superior
        ]
        return root, [], 12.0, False

    if item_id == "bruxo_1_arma":
        root = [
            _cube([-0.8, -3.0, -0.8], [1.6, 17.0, 1.6], "4b2a6b"),   # haste oculta
            _cube([-1.1, -3.8, -1.1], [2.2, 1.2, 2.2], "231336"),    # base
            _cube([-2.6, 13.4, -0.7], [1.2, 4.0, 1.4], "dfd5b8", rot=[0, 0, -22], piv=[-2.0, 14.0, 0]),  # garra E
            _cube([1.4, 13.4, -0.7], [1.2, 4.0, 1.4], "dfd5b8", rot=[0, 0, 22], piv=[2.0, 14.0, 0]),     # garra D
            _cube([-1.4, 13.0, -1.4], [2.8, 1.4, 2.8], "231336"),    # anel superior
        ]
        core = [
            _cube([-1.4, 15.0, -1.4], [2.8, 3.6, 2.8], "6dff5a", rot=[0, 45, 0], piv=[0, 16.8, 0], glow=True),
        ]
        return root, core, 16.8, True

    if item_id == "mago_1_arma":
        root = [
            _cube([-0.8, -3.0, -0.8], [1.6, 17.0, 1.6], "2b55b8"),   # haste azul-real
            _cube([-1.1, -3.8, -1.1], [2.2, 1.2, 2.2], "ffd84a"),    # ponta dourada
            _cube([-1.1, 6.0, -1.1], [2.2, 1.0, 2.2], "ffd84a"),     # anel meio
            _cube([-2.8, 13.4, -0.8], [5.6, 1.2, 1.6], "ffd84a"),    # base crescente
            _cube([-3.2, 14.4, -0.7], [1.0, 3.6, 1.4], "ffd84a", rot=[0, 0, -14], piv=[-2.7, 14.6, 0]),
            _cube([2.2, 14.4, -0.7], [1.0, 3.6, 1.4], "ffd84a", rot=[0, 0, 14], piv=[2.7, 14.6, 0]),
        ]
        core = [
            _cube([-1.5, 15.2, -1.5], [3.0, 3.0, 3.0], "42d4ff", rot=[20, 45, 20], piv=[0, 16.7, 0], glow=True),
        ]
        return root, core, 16.7, True

    if item_id == "paladino_1_arma":
        root = [
            _cube([-0.8, -3.0, -0.8], [1.6, 15.0, 1.6], "8c6239"),   # cabo
            _cube([-1.2, -4.0, -1.2], [2.4, 1.4, 2.4], "f4bf32"),    # pomo dourado
            _cube([-4.2, 11.4, -2.2], [8.4, 4.4, 4.4], "e9e6dc"),    # cabeça marfim-prata
            _cube([-4.6, 12.0, -1.6], [0.8, 3.2, 3.2], "f4bf32"),    # placa ouro E
            _cube([3.8, 12.0, -1.6], [0.8, 3.2, 3.2], "f4bf32"),     # placa ouro D
            _cube([-0.9, 15.8, -0.9], [1.8, 2.4, 1.8], "fff4b8"),    # crista solar
            _cube([-1.4, 12.2, -2.5], [2.8, 2.8, 5.0], "f4bf32"),    # emblema cruz
        ]
        return root, [], 13.5, False

    if item_id == "vampiro_1_arma":
        root = [
            _cube([-0.7, -2.2, -0.7], [1.4, 4.8, 1.4], "1a0d14"),    # punho
            _cube([-1.0, -3.2, -1.0], [2.0, 1.2, 2.0], "e01b3f", glow=True),  # pomo rubi
            _cube([-3.2, 2.4, -0.8], [6.4, 1.2, 1.6], "d9a326"),     # guarda morcego
            _cube([-1.0, 3.6, -0.5], [2.0, 7.6, 1.0], "35212d"),     # lâmina obsidiana
            _cube([-0.4, 4.2, -0.65], [0.8, 6.2, 1.3], "e01b3f", glow=True),  # canal sangue
            _cube([-0.6, 11.0, -0.45], [1.2, 2.4, 0.9], "6b495c"),   # ponta
        ]
        return root, [], 7.5, True

    if item_id == "bardo_1_arma":
        root = [
            _cube([-3.2, 0.5, -1.5], [6.4, 6.8, 3.0], "d98634"),     # caixa acústica
            _cube([-2.4, 1.5, -1.7], [4.8, 4.8, 0.4], "f5bc62"),     # tampo
            _cube([-1.2, 2.8, -1.9], [2.4, 2.4, 0.3], "2e8b6e"),     # roseta esmeralda
            _cube([-1.0, 7.3, -0.9], [2.0, 7.6, 1.6], "8c4d19"),     # braço
            _cube([-1.6, 14.8, -0.9], [3.2, 1.8, 1.6], "ffd24c"),    # cravelhas
            _cube([-0.6, 3.0, -2.0], [1.2, 11.8, 0.2], "e8eef5"),    # cordas
        ]
        return root, [], 6.0, False

    if item_id == "arqueiro_1_arma":
        root = [
            _cube([-0.7, -1.0, -1.2], [1.4, 5.0, 1.8], "4f7a32"),    # empunhadura
            _cube([-0.6, 4.0, -1.4], [1.2, 5.4, 1.4], "8a5a2b", rot=[-24, 0, 0], piv=[0, 4.0, -0.5]),  # arco sup
            _cube([-0.6, 8.2, -3.4], [1.2, 4.2, 1.2], "c99a5b", rot=[-46, 0, 0], piv=[0, 8.2, -2.8]),  # ponta sup
            _cube([-0.6, -6.0, -1.4], [1.2, 5.4, 1.4], "8a5a2b", rot=[24, 0, 0], piv=[0, -1.0, -0.5]), # arco inf
            _cube([-0.6, -9.8, -3.4], [1.2, 4.2, 1.2], "c99a5b", rot=[46, 0, 0], piv=[0, -6.0, -2.8]), # ponta inf
            _cube([-0.25, -8.5, -5.2], [0.5, 19.5, 0.5], "e8edf2"),  # corda
        ]
        return root, [], 2.0, False

    if item_id == "assassino_1_arma":
        root = [
            _cube([-0.6, -2.4, -0.6], [1.2, 4.8, 1.2], "1c1f29"),    # punho
            _cube([-0.9, -3.4, -0.9], [1.8, 1.2, 1.8], "8a5cff", glow=True),  # anel pomo
            _cube([-2.6, 2.2, -0.7], [5.2, 1.0, 1.4], "2f3442"),     # guarda angular
            _cube([-0.9, 3.2, -0.45], [1.8, 8.2, 0.9], "4a5163"),    # lâmina fumê
            _cube([-0.35, 3.8, -0.6], [0.7, 6.8, 1.2], "8a5cff", glow=True),  # canal rúnico
            _cube([-0.55, 11.2, -0.4], [1.1, 2.4, 0.8], "9aa4bd"),   # ponta
        ]
        return root, [], 7.5, True

    # --- 3 Armas Míticas ---
    if item_id == "celestial_blade":
        root = [
            _cube([-0.8, -3.2, -0.8], [1.6, 5.6, 1.6], "284b7a"),    # empunhadura
            _cube([-4.8, 2.2, -1.0], [9.6, 1.6, 2.0], "f4bf32"),     # guarda alada
            _cube([-5.4, 3.2, -0.7], [1.6, 2.4, 1.4], "fff5b3", rot=[0, 0, -20], piv=[-4.6, 3.2, 0]),
            _cube([3.8, 3.2, -0.7], [1.6, 2.4, 1.4], "fff5b3", rot=[0, 0, 20], piv=[4.6, 3.2, 0]),
            _cube([-1.6, 3.8, -0.6], [3.2, 15.0, 1.2], "7df9ff", glow=True),  # lâmina estelar
            _cube([-0.6, 4.4, -0.75], [1.2, 13.6, 1.5], "ffffff", glow=True), # núcleo luz
            _cube([-1.0, 18.8, -0.5], [2.0, 3.2, 1.0], "ffffff", glow=True),  # ponta
        ]
        core = [
            _cube([-1.1, -5.0, -1.1], [2.2, 2.2, 2.2], "7df9ff", rot=[0, 45, 45], piv=[0, -3.9, 0], glow=True),
        ]
        return root, core, -3.9, True

    if item_id == "ignis_greatsword":
        root = [
            _cube([-0.9, -3.4, -0.9], [1.8, 5.8, 1.8], "3b252c"),    # empunhadura
            _cube([-1.3, -4.5, -1.3], [2.6, 1.4, 2.6], "ff5a1f", glow=True),  # pomo brasa
            _cube([-5.0, 2.2, -1.2], [10.0, 1.8, 2.4], "4a3d45"),    # guarda chifruda
            _cube([-5.4, 3.4, -0.8], [1.4, 2.6, 1.6], "2b1b24", rot=[0, 0, 22], piv=[-4.7, 3.4, 0]),
            _cube([4.0, 3.4, -0.8], [1.4, 2.6, 1.6], "2b1b24", rot=[0, 0, -22], piv=[4.7, 3.4, 0]),
            _cube([-2.0, 4.0, -0.7], [4.0, 15.4, 1.4], "2b1b24"),    # lâmina obsidiana
            _cube([-0.8, 4.6, -0.9], [1.6, 14.0, 1.8], "ff5a1f", glow=True),  # magma central
            _cube([-1.2, 19.2, -0.6], [2.4, 3.4, 1.2], "ffd84a", glow=True),  # ponta incandescente
        ]
        core = [
            _cube([-1.2, 2.0, -1.4], [2.4, 2.4, 2.8], "ffd84a", rot=[0, 45, 45], piv=[0, 3.2, 0], glow=True),
        ]
        return root, core, 3.2, True

    # aether_lance
    root = [
        _cube([-0.7, -5.0, -0.7], [1.4, 21.0, 1.4], "2d6ca8"),       # haste astral
        _cube([-1.0, -6.2, -1.0], [2.0, 1.4, 2.0], "f4bf32"),        # base dourada
        _cube([-3.6, 14.0, -0.8], [7.2, 1.6, 1.6], "f4bf32"),        # asas douradas
        _cube([-1.4, 15.6, -0.6], [2.8, 5.4, 1.2], "5ef7ff", glow=True),  # ponta lança
        _cube([-0.7, 21.0, -0.5], [1.4, 3.2, 1.0], "ffffff", glow=True),  # agulha ponta
    ]
    core = [
        _cube([-1.3, 12.0, -1.3], [2.6, 2.6, 2.6], "5ef7ff", rot=[0, 45, 45], piv=[0, 13.3, 0], glow=True),
    ]
    return root, core, 13.3, True


def pack_item_64(item_id: str, root_cubes: List[dict], core_cubes: List[dict]) -> Image.Image:
    """Empacota UVs por face de todos os cubos dentro de uma textura 64x64 e pinta com sombreamento."""
    all_cubes = root_cubes + core_cubes
    rects: List[Tuple[int, int, dict, str]] = []
    for q in all_cubes:
        w = max(1, min(12, int(round(q["size"][0]))))
        h = max(1, min(14, int(round(q["size"][1]))))
        dp = max(1, min(10, int(round(q["size"][2]))))
        q["uv"] = {}
        for face, (u, v) in {
            "north": (w, h),
            "south": (w, h),
            "east": (dp, h),
            "west": (dp, h),
            "up": (w, dp),
            "down": (w, dp),
        }.items():
            rects.append((v, u, q, face))

    # Empacotamento em linha dentro de 64x64 (reduz escala de UV se necessário para caber 100%)
    ts = 64
    scale = 1.0
    placed: List[Tuple[int, int, int, int, dict, str]] = []
    while True:
        x = y = rh = 0
        ok = True
        placed = []
        for v, u, q, face in sorted(rects, key=lambda r: (-r[0], -r[1])):
            su = max(1, int(round(u * scale)))
            sv = max(1, int(round(v * scale)))
            if x + su > ts:
                x = 0
                y += rh
                rh = 0
            if y + sv > ts or su > ts:
                ok = False
                break
            placed.append((x, y, su, sv, q, face))
            x += su
            rh = max(rh, sv)
        if ok or scale <= 0.4:
            break
        scale *= 0.85

    tex = Image.new("RGBA", (ts, ts), (0, 0, 0, 0))
    rng = random.Random(f"aetheria3d:{item_id}")
    face_shade = {"up": 1.22, "north": 1.02, "south": 0.88, "east": 0.94, "west": 0.94, "down": 0.68}

    for ox, oy, su, sv, q, face in placed:
        q["uv"][face] = {"uv": [ox, oy], "uv_size": [su, sv]}
        base = q["col"]
        is_glow = q.get("glow", False)
        fk = face_shade[face]
        for i in range(su):
            for j in range(sv):
                grad = 1.08 - 0.18 * (j / max(1, sv - 1))
                jitter = 1.0 + rng.uniform(-0.04, 0.04)
                k = fk * grad * jitter
                if su > 2 and sv > 2:
                    if i in (0, su - 1) or j == sv - 1:
                        k *= 0.82 if not is_glow else 0.94
                    elif j == 0:
                        k *= 1.16
                c = shade(base, k)
                if is_glow and su >= 2 and sv >= 2 and i == su // 2:
                    c = blend(c, (255, 255, 255), 0.35)
                tex.putpixel((ox + i, oy + j), rgba(c, 255))
    return tex


def _format_cube(q: dict) -> dict:
    out = {
        "origin": q["origin"],
        "size": q["size"],
        "uv": q["uv"],
    }
    if q.get("rot"):
        out["rotation"] = q["rot"]
        out["pivot"] = q["piv"]
    return out


def build_geo_json(item_id: str, root_cubes: List[dict], core_cubes: List[dict], core_y: float) -> dict:
    bones = [
        {
            "name": "item_root",
            "binding": "q.item_slot_to_bone_name(c.item_slot)",
            "pivot": [0, 0, 0],
            "cubes": [_format_cube(q) for q in root_cubes],
        }
    ]
    if core_cubes:
        bones.append(
            {
                "name": "crystal_core",
                "parent": "item_root",
                "pivot": [0, core_y, 0],
                "cubes": [_format_cube(q) for q in core_cubes],
            }
        )
    return {
        "format_version": "1.16.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": f"geometry.aetheria.item_{item_id}",
                    "texture_width": 64,
                    "texture_height": 64,
                    "visible_bounds_width": 3,
                    "visible_bounds_height": 3,
                    "visible_bounds_offset": [0, 0.75, 0],
                },
                "bones": bones,
            }
        ],
    }


def build_attachable_json(item_id: str, has_core: bool, is_emissive: bool) -> dict:
    anims = {
        "first_person": "animation.aetheria.item_3d.first_person",
        "third_person": "animation.aetheria.item_3d.third_person",
    }
    animate: List[object] = [
        {"first_person": "c.is_first_person == 1.0"},
        {"third_person": "c.is_first_person == 0.0"},
    ]
    if has_core:
        anims["crystal_spin"] = "animation.aetheria.item_3d.crystal_spin"
        animate.append("crystal_spin")

    return {
        "format_version": "1.10.0",
        "minecraft:attachable": {
            "description": {
                "identifier": f"aetheria:{item_id}",
                "materials": {
                    "default": "entity_emissive_alpha" if is_emissive else "entity_alphatest",
                    "enchanted": "entity_alphatest_glint",
                },
                "textures": {
                    "default": f"textures/entity/items/{item_id}",
                    "enchanted": "textures/misc/enchanted_actor_glint",
                },
                "geometry": {
                    "default": f"geometry.aetheria.item_{item_id}",
                },
                "animations": anims,
                "scripts": {
                    "animate": animate,
                },
                "render_controllers": ["controller.render.item_default"],
            }
        },
    }


def build_animations_json() -> dict:
    return {
        "format_version": "1.8.0",
        "animations": {
            "animation.aetheria.item_3d.first_person": {
                "loop": True,
                "bones": {
                    "item_root": {
                        "rotation": [65.0, -10.0, -15.0],
                        "position": [2.5, 4.0, -4.5],
                        "scale": 0.72,
                    }
                },
            },
            "animation.aetheria.item_3d.third_person": {
                "loop": True,
                "bones": {
                    "item_root": {
                        "rotation": [90.0, 0.0, 0.0],
                        "position": [0.0, 1.5, -1.5],
                        "scale": 0.88,
                    }
                },
            },
            "animation.aetheria.item_3d.crystal_spin": {
                "loop": True,
                "animation_length": 2.4,
                "bones": {
                    "crystal_core": {
                        "rotation": {
                            "0.0": [0.0, 0.0, 0.0],
                            "1.2": [0.0, 180.0, 0.0],
                            "2.4": [0.0, 360.0, 0.0],
                        },
                        "position": {
                            "0.0": [0.0, 0.0, 0.0],
                            "1.2": [0.0, 0.45, 0.0],
                            "2.4": [0.0, 0.0, 0.0],
                        },
                    }
                },
            },
        },
    }


# ---------------------------------------------------------------------------
# Entrypoint principal: gerar_itens_3d(BP, RP, ROOT)
# ---------------------------------------------------------------------------

def _append_lang_entries(lang_path: Path, entries: Dict[str, str]) -> None:
    lang_path.parent.mkdir(parents=True, exist_ok=True)
    existing = lang_path.read_text(encoding="utf-8") if lang_path.exists() else ""
    lines_to_add = []
    for key, val in entries.items():
        prefix = f"{key}="
        if prefix not in existing:
            lines_to_add.append(f"{key}={val}")
    if lines_to_add:
        sep = "" if (not existing or existing.endswith("\n")) else "\n"
        lang_path.write_text(existing + sep + "\n".join(lines_to_add) + "\n", encoding="utf-8")


def gerar_itens_3d(BP, RP, ROOT) -> Dict[str, int]:
    """Gera itens Quick-Cast, 21 ícones HD 32x32 e 19 modelos 3D handheld attachables."""
    bp = Path(BP)
    rp = Path(RP)
    _ = Path(ROOT)

    items_tex_dir = rp / "textures" / "items"
    items_tex_dir.mkdir(parents=True, exist_ok=True)
    ent_items_tex_dir = rp / "textures" / "entity" / "items"
    ent_items_tex_dir.mkdir(parents=True, exist_ok=True)
    geo_items_dir = rp / "models" / "entity" / "items"
    geo_items_dir.mkdir(parents=True, exist_ok=True)
    attach_dir = rp / "attachables"
    attach_dir.mkdir(parents=True, exist_ok=True)

    # 1. Quick-Cast Emblem Items (BP + 32x32 icons + lang)
    quick_cast_specs = [
        ("quick_cast_1", 1, "⚡ Habilidade 1 (Atalho)", "⚡ Quick-Cast 1"),
        ("quick_cast_2", 2, "⚡ Habilidade 2 (Atalho)", "⚡ Quick-Cast 2"),
    ]
    pt_entries: Dict[str, str] = {}
    en_entries: Dict[str, str] = {}
    atlas_updates: Dict[str, Dict[str, str]] = {}

    for qid, slot_num, pt_name, en_name in quick_cast_specs:
        bp_item = {
            "format_version": "1.21.50",
            "minecraft:item": {
                "description": {
                    "identifier": f"aetheria:{qid}",
                    "menu_category": {"category": "equipment"},
                },
                "components": {
                    "minecraft:max_stack_size": 1,
                    "minecraft:icon": {"textures": {"default": qid}},
                    "minecraft:display_name": {"value": pt_name},
                    "minecraft:hand_equipped": False,
                },
            },
        }
        wjson(bp / "items" / f"{qid}.json", bp_item)
        icon_quick_cast(slot_num).save(items_tex_dir / f"{qid}.png")
        atlas_updates[qid] = {"textures": f"textures/items/{qid}"}
        pt_entries[f"item.aetheria:{qid}.name"] = pt_name
        pt_entries[f"item.aetheria:{qid}"] = pt_name
        en_entries[f"item.aetheria:{qid}.name"] = en_name
        en_entries[f"item.aetheria:{qid}"] = en_name

    _append_lang_entries(rp / "texts" / "pt_BR.lang", pt_entries)
    _append_lang_entries(rp / "texts" / "en_US.lang", en_entries)

    # 2. 19 ícones HD 32x32 + 3D voxel geometries + 64x64 textures + attachables
    n_icons = len(quick_cast_specs)
    n_geos = 0
    n_attachables = 0

    for item_id, draw_fn in ICON_GENERATORS.items():
        # Ícone 32x32 HD
        draw_fn().save(items_tex_dir / f"{item_id}.png")
        atlas_updates[item_id] = {"textures": f"textures/items/{item_id}"}
        n_icons += 1

        # Modelo 3D voxel + textura 64x64 + attachable
        root_cubes, core_cubes, core_y, is_emissive = build_item_3d_spec(item_id)
        tex64 = pack_item_64(item_id, root_cubes, core_cubes)
        tex64.save(ent_items_tex_dir / f"{item_id}.png")

        geo = build_geo_json(item_id, root_cubes, core_cubes, core_y)
        wjson(geo_items_dir / f"{item_id}.geo.json", geo)
        n_geos += 1

        att = build_attachable_json(item_id, bool(core_cubes), is_emissive)
        wjson(attach_dir / f"{item_id}.attachable.json", att)
        n_attachables += 1

    # 3. Animações 3D (1st-person, 3rd-person, crystal_spin)
    wjson(rp / "animations" / "items_3d.animation.json", build_animations_json())

    # 4. Atualiza RP/textures/item_texture.json preservando todas as chaves existentes
    atlas_path = rp / "textures" / "item_texture.json"
    if atlas_path.exists():
        atlas = json.loads(atlas_path.read_text(encoding="utf-8"))
    else:
        atlas = {
            "resource_pack_name": "aetheria_rpg",
            "texture_name": "atlas.items",
            "texture_data": {},
        }
    atlas.setdefault("texture_data", {}).update(atlas_updates)
    wjson(atlas_path, atlas)

    return {
        "quick_cast_items": len(quick_cast_specs),
        "icons_32x32": n_icons,
        "geometries_3d": n_geos,
        "textures_64x64": n_geos,
        "attachables": n_attachables,
    }


if __name__ == "__main__":
    root_dir = Path(__file__).resolve().parent.parent
    stats = gerar_itens_3d(root_dir / "AetheriaRPG_BP", root_dir / "AetheriaRPG_RP", root_dir)
    print("starter_items_gen OK:", stats)
