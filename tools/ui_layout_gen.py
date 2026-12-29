#!/usr/bin/env python3
"""
Gerador de Layout UI & UX Mobile — Aetheria RPG v4.0 (Minecraft Bedrock 1.21.90+)
Gera:
  - RP/textures/ui/aetheria_hud_frame.png (24x24 RGBA 9-slice)
  - RP/textures/ui/aetheria_hud_frame.json (nineslice_size: 4, base_size: [24, 24])
  - RP/textures/ui/aetheria_qcast1{,_hover,_pressed}.png + .json (48x48 RPG 9-slice)
  - RP/textures/ui/aetheria_qcast2{,_hover,_pressed}.png + .json (48x48 RPG 9-slice)
  - RP/ui/hud_screen.json (HUD Card RPG top-left + barra aetheria_qcast_bar abaixo do Pulo, nativa sem Cheats)
  - 24 ícones pixel-art 16x16 nítidos em RP/textures/ui/
  - Prévia visual mockup 960x540 (quando preview_out é informado ou via CLI)
Exporta também UI_HELPERS_JS para inclusão direta em BP/scripts/main.js.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Constante ES Module JS para inclusão em main.js
# ---------------------------------------------------------------------------
UI_HELPERS_JS = r'''
// ==================== UI & HUD MOBILE HELPERS (Aetheria v3.0) ====================
const UI_ICONS = {
  // Hub Principal
  hub_skills: "textures/ui/icon_hub_skills.png",
  hub_portal: "textures/ui/icon_hub_portal.png",
  hub_forge: "textures/ui/icon_hub_forge.png",
  hub_tree: "textures/ui/icon_hub_tree.png",
  hub_rift: "textures/ui/icon_hub_rift.png",
  hub_gear: "textures/ui/icon_hub_gear.png",
  hub_stats: "textures/ui/icon_hub_stats.png",
  hub_hud: "textures/ui/icon_hub_hud.png",
  // Dimensões / Reinos
  dim_overworld: "textures/ui/icon_dim_overworld.png",
  dim_nether: "textures/ui/icon_dim_nether.png",
  dim_aether: "textures/ui/icon_dim_aether.png",
  dim_void: "textures/ui/icon_dim_void.png",
  // Árvore de Talentos
  branch_power: "textures/ui/icon_branch_power.png",
  branch_vital: "textures/ui/icon_branch_vital.png",
  branch_arcane: "textures/ui/icon_branch_arcane.png",
  branch_wise: "textures/ui/icon_branch_wise.png",
  // 8 Classes
  cls_guerreiro: "textures/ui/icon_cls_guerreiro.png",
  cls_bruxo: "textures/ui/icon_cls_bruxo.png",
  cls_mago: "textures/ui/icon_cls_mago.png",
  cls_paladino: "textures/ui/icon_cls_paladino.png",
  cls_vampiro: "textures/ui/icon_cls_vampiro.png",
  cls_bardo: "textures/ui/icon_cls_bardo.png",
  cls_arqueiro: "textures/ui/icon_cls_arqueiro.png",
  cls_assassino: "textures/ui/icon_cls_assassino.png",
};

const HUD_CLASS_GLYPHS = {
  Guerreiro: "⚔",
  Bruxo: "🔮",
  Mago: "🔥",
  Paladino: "⚖",
  Vampiro: "🧛",
  Bardo: "🎵",
  Arqueiro: "🏹",
  Assassino: "🗡",
};

const HUD_REALM_META = {
  overworld: { color: "§a", name: "Overworld" },
  "minecraft:overworld": { color: "§a", name: "Overworld" },
  nether: { color: "§c", name: "Ignis" },
  "minecraft:nether": { color: "§c", name: "Ignis" },
  aether: { color: "§b", name: "Éter Celeste" },
  void: { color: "§5", name: "Abismo" },
  the_end: { color: "§5", name: "Abismo" },
  "minecraft:the_end": { color: "§5", name: "Abismo" },
};

function meterBar(cur, max, len = 8, fullColor = "§c", emptyColor = "§8") {
  const safeMax = Math.max(1, Number(max) || 1);
  const ratio = Math.max(0, Math.min(1, (Number(cur) || 0) / safeMax));
  const filled = Math.round(ratio * len);
  const empty = Math.max(0, len - filled);
  return `${fullColor}${"█".repeat(filled)}${emptyColor}${"░".repeat(empty)}`;
}

function hudModeOf(p) {
  try {
    const mode = p.getDynamicProperty("aetheria_hud_mode");
    if (mode === "card" || mode === "compact" || mode === "off") return mode;
    if (p.getDynamicProperty("aetheria_hud_off") === true) return "off";
  } catch (e) {}
  return "card";
}

function formatHudCard(p, cls, lvl, hp, maxHp, mana, q1Name, q1Wait, q2Name, q2Wait, realm, extra, stage = 1, alert = "") {
  const mode = hudModeOf(p);
  if (mode === "off") return "";

  const clsName = cls || "Aventureiro";
  const clsIcon = HUD_CLASS_GLYPHS[clsName] ?? "⚔";
  const hpVal = Math.max(0, Math.ceil(Number(hp) || 0));
  const maxHpVal = Math.max(1, Math.round(Number(maxHp) || 20));
  const manaVal = Math.max(0, Math.round(Number(mana) || 0));

  let realmColor = "§a";
  let realmName = "Overworld";
  if (realm && typeof realm === "object") {
    realmColor = realm.color ?? "§a";
    realmName = realm.name ?? "Overworld";
  } else if (typeof realm === "string" && realm.length > 0) {
    const meta = HUD_REALM_META[realm.toLowerCase()];
    if (meta) {
      realmColor = meta.color;
      realmName = meta.name;
    } else {
      realmColor = "§7";
      realmName = realm;
    }
  }

  const q1 = q1Name ? String(q1Name) : "—";
  const q2 = q2Name ? String(q2Name) : "—";
  const status1 = q1Name ? (Number(q1Wait) > 0 ? `§c${Math.ceil(q1Wait)}s` : "§aOK") : "§8—";
  const status2 = q2Name ? (Number(q2Wait) > 0 ? `§c${Math.ceil(q2Wait)}s` : "§aOK") : "§8—";
  const extraTxt = extra ? (String(extra).startsWith(" ") ? String(extra) : ` ${extra}`) : "";

  if (mode === "compact") {
    return `§6✦ AETHERIA §8│ §e${clsName} Nv.${lvl} §7[E${stage}]§r §c❤${hpVal} §b💧${manaVal} §e⚡1:${status1} §d⚡2:${status2}${extraTxt}${alert ? ` §e⚠${String(alert).slice(0, 18)}` : ""}`;
  }

  const hpBar = meterBar(hpVal, maxHpVal, 8, "§c", "§8");
  const manaBar = meterBar(manaVal, 100, 8, "§b", "§8");
  return (
    `§6✦ AETHERIA §8· §e${clsIcon} ${clsName} §fNv.${lvl} §7[E${stage}]§r §8· ${realmColor}${realmName}\n` +
    `§c❤ ${hpBar} §f${hpVal}/${maxHpVal}  §b💧 ${manaBar} §f${manaVal}\n` +
    `§e⚡1 ${q1} ${status1}  §d⚡2 ${q2} ${status2}${extraTxt}` +
    (alert ? `\n§e⚠ ${alert}` : "")
  );
}
'''.strip()


# ---------------------------------------------------------------------------
# Helpers de Pixel-Art 16x16 com Contorno Escuro e Sombreamento 3 Tons
# ---------------------------------------------------------------------------
OUTLINE = (20, 14, 28, 255)


def _rgba(hex_str: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def _add_outline(im: Image.Image, outline_col: tuple[int, int, int, int] = OUTLINE) -> Image.Image:
    w, h = im.size
    src = im.load()
    out = im.copy()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 20:
                        dst[x, y] = outline_col
                        break
    return out


def _render_grid(grid: list[str], palette: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    """Renderiza uma grade 14x14 centralizada em 16x16 e aplica contorno 1px escuro."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    gh = len(grid)
    gw = len(grid[0]) if gh else 0
    ox = (16 - gw) // 2
    oy = (16 - gh) // 2
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != "." and ch in palette:
                px[ox + x, oy + y] = palette[ch]
    return _add_outline(im)


def _p3(light: str, mid: str, dark: str) -> dict[str, tuple[int, int, int, int]]:
    return {"L": _rgba(light), "M": _rgba(mid), "D": _rgba(dark)}


# Paletas compartilhadas (alta legibilidade mobile)
GOLD = ("fff3a8", "f4bf32", "a86a12")
CYAN = ("d8ffff", "5ee8ff", "1d82ad")
VIOLET = ("f0c8ff", "a84cf2", "4f1d87")
CRIMSON = ("ffb6ac", "e64545", "8a1829")
EMERALD = ("d4ffd8", "3ed96d", "19783a")
STEEL = ("f2f7fc", "9ab0c4", "495a6e")
WOOD = ("d19c66", "8c5b32", "4d2e17")
FLAME = ("fff099", "ff8c1a", "b8320e")
SHADOW = ("b4bed0", "5a657a", "272c38")
PARCHMENT = ("fff5d6", "e0c389", "9c7b46")


def _pal(**groups: tuple[str, str, str]) -> dict[str, tuple[int, int, int, int]]:
    """Cria dicionário de cores onde cada prefixo usa X (mid), x (light), X_dark via mapeamento."""
    out: dict[str, tuple[int, int, int, int]] = {}
    for k, (l, m, d) in groups.items():
        if len(k) == 3:
            out[k[0]] = _rgba(l)
            out[k[1]] = _rgba(m)
            out[k[2]] = _rgba(d)
    return out


# ---------------------------------------------------------------------------
# Definição dos 24 Ícones Pixel-Art 16x16 (grades 14x14 + contorno automático)
# ---------------------------------------------------------------------------
def _build_all_icons() -> dict[str, Image.Image]:
    icons: dict[str, Image.Image] = {}

    # === HUB (8) ===
    # 1. icon_hub_skills: Raio Arcano Dourado + Centelha Ciano
    icons["icon_hub_skills"] = _render_grid(
        [
            "......cc......",
            ".....cGGc.....",
            "....cGggG.....",
            "...cGgGG......",
            "..cGgGG...c...",
            "..GGgGGGGGGc..",
            "..dGGGGgGGd...",
            "....ddGgGd....",
            ".....cGgG.....",
            "....cGgGd.....",
            "...cGgGd......",
            "..cGGd........",
            "..cGd.........",
            "...d..........",
        ],
        {
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "d": _rgba(GOLD[2]),
            "c": _rgba(CYAN[1]),
        },
    )

    # 2. icon_hub_portal: Portal Dimensional Roxo/Ciano com Arco Dourado
    icons["icon_hub_portal"] = _render_grid(
        [
            "....gGGGGg....",
            "..gGvvvvvvGg..",
            ".gGvVccccVvGg.",
            ".GvVcCWWcCVvG.",
            "gGvVcWCCWcVvGg",
            "GvVcCWCCWCcVvG",
            "GvVcCWWCCWcVvG",
            "GvVcCWCCWCcVvG",
            "dGvVcCWWcCVvGd",
            ".dGvVccccVvGd.",
            ".dGGvvvvvvGGd.",
            "..ddGGGGGGdd..",
            "...dDDDDDDd...",
            "..............",
        ],
        {
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "d": _rgba(GOLD[2]),
            "v": _rgba(VIOLET[0]),
            "V": _rgba(VIOLET[1]),
            "D": _rgba(VIOLET[2]),
            "c": _rgba(CYAN[1]),
            "C": _rgba(CYAN[2]),
            "W": _rgba(CYAN[0]),
        },
    )

    # 3. icon_hub_forge: Bigorna de Aço + Martelo/Faísca Dourada
    icons["icon_hub_forge"] = _render_grid(
        [
            "......f.g.....",
            "....g.F..f....",
            ".....fGf......",
            "..............",
            ".ssssssssssss.",
            "sSSSSSSSSSSSSS",
            ".dSSSSSSSSSSd.",
            "...ddSSSSdd...",
            "....sSSSSd....",
            "....sSSSSd....",
            "...sSSSSSSd...",
            "..sSSSSSSSSd..",
            ".dDDDDDDDDDDd.",
            "..............",
        ],
        {
            "s": _rgba(STEEL[0]),
            "S": _rgba(STEEL[1]),
            "d": _rgba(STEEL[2]),
            "D": _rgba("2c3645"),
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "f": _rgba(FLAME[0]),
            "F": _rgba(FLAME[1]),
        },
    )

    # 4. icon_hub_tree: Árvore de Talentos Esmeralda & Ouro
    icons["icon_hub_tree"] = _render_grid(
        [
            ".....gGGg.....",
            "...eeGggGee...",
            "..eEEeGGEEee..",
            ".eEEgEEEEEgEe.",
            ".eEEGEEEEEGEe.",
            ".EEDEEEEEEEDE.",
            "..DDeEEEEeDD..",
            "...DDwWWwDD...",
            ".....wWWd.....",
            ".....wWWd.....",
            "....wWWWWd....",
            "...wWWwwWWd...",
            "..dDDd..dDDd..",
            "..............",
        ],
        {
            "e": _rgba(EMERALD[0]),
            "E": _rgba(EMERALD[1]),
            "D": _rgba(EMERALD[2]),
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "w": _rgba(WOOD[0]),
            "W": _rgba(WOOD[1]),
            "d": _rgba(WOOD[2]),
        },
    )

    # 5. icon_hub_rift: Fenda Arcana Carmesim-Violeta
    icons["icon_hub_rift"] = _render_grid(
        [
            "......vv......",
            ".....vVVv.....",
            "....vVrRVv....",
            "...vVrWWRVv...",
            "..vVrWrrWRVv..",
            ".vVRrWvvWRRVv.",
            ".VVRrWvvWRRVV.",
            ".VVRrWrrWRRVV.",
            "..dVRWWRRVdd..",
            "...dVrRRVdd...",
            "....dVRRdd....",
            ".....dVVd.....",
            "......dd......",
            "..............",
        ],
        {
            "v": _rgba(VIOLET[0]),
            "V": _rgba(VIOLET[1]),
            "d": _rgba(VIOLET[2]),
            "r": _rgba(CRIMSON[0]),
            "R": _rgba(CRIMSON[1]),
            "W": _rgba("ffffff"),
        },
    )

    # 6. icon_hub_gear: Peitoral Mithril com Trim Dourado
    icons["icon_hub_gear"] = _render_grid(
        [
            ".gg........gg.",
            "gGGg......gGGg",
            "cCCcGG..GGcCCc",
            "cCCCCcGGcCCCCc",
            "cCCcCCCCCCcCCc",
            ".dDcCCggCCcDd.",
            "..DcCCgGCCcD..",
            "..DcCCCCCCcD..",
            "..DcCCGGCCcD..",
            "..DcCCCCCCcD..",
            "..DdCCCCCCdD..",
            "..dGGGGGGGGd..",
            "...dddddddd...",
            "..............",
        ],
        {
            "c": _rgba(CYAN[0]),
            "C": _rgba(CYAN[1]),
            "D": _rgba(CYAN[2]),
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "d": _rgba(GOLD[2]),
        },
    )

    # 7. icon_hub_stats: Pergaminho Dourado com Barras de Status
    icons["icon_hub_stats"] = _render_grid(
        [
            "..gGGGGGGGGg..",
            ".gGppppppppGg.",
            "..dppppppppd..",
            "..dpRRRRpppd..",
            "..dppppppppd..",
            "..dpCCCCpppd..",
            "..dppppppppd..",
            "..dpEEEEpppd..",
            "..dppppppppd..",
            "..dpGGGGpppd..",
            "..dPPPPPPPPd..",
            ".gGddddddddGg.",
            "..dGGGGGGGGd..",
            "..............",
        ],
        {
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "d": _rgba(GOLD[2]),
            "p": _rgba(PARCHMENT[0]),
            "P": _rgba(PARCHMENT[1]),
            "R": _rgba(CRIMSON[1]),
            "C": _rgba(CYAN[1]),
            "E": _rgba(EMERALD[1]),
        },
    )

    # 8. icon_hub_hud: Mini Card HUD com Barras de HP e Mana
    icons["icon_hub_hud"] = _render_grid(
        [
            "..............",
            ".gGGGGGGGGGGg.",
            "gGbbbbbbbbbbGg",
            "GbggbbbbccbbGd",
            "GbbbbbbbbbbbGd",
            "GbrRRRRRbbbbGd",
            "GbbbbbbbbbbbGd",
            "GbcCCCCCbbbbGd",
            "GbbbbbbbbbbbGd",
            "GbggbbvvbbbbGd",
            "dGbbbbbbbbbbGd",
            ".dGGGGGGGGGGd.",
            "..............",
            "..............",
        ],
        {
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "d": _rgba(GOLD[2]),
            "b": _rgba("221836"),
            "r": _rgba(CRIMSON[0]),
            "R": _rgba(CRIMSON[1]),
            "c": _rgba(CYAN[0]),
            "C": _rgba(CYAN[1]),
            "v": _rgba(VIOLET[1]),
        },
    )

    # === DIMENSÕES (4) ===
    # 9. icon_dim_overworld: Bloco/Globo Verdejante do Overworld
    icons["icon_dim_overworld"] = _render_grid(
        [
            "....eeeeee....",
            "..eeEEEEEEee..",
            ".eEEEEeeEEEEe.",
            ".eEEEEEEEEEEe.",
            "eEEEEDEEEDEEEe",
            "EDDDwDwwDwDDDE",
            "wWWwWWWWWWwWWw",
            "wWWWsWWWWsWWWw",
            "WddWWWWWWWWddW",
            "WddWWWsWWWWddW",
            ".ddWWWWWWWWdd.",
            ".ddWWWWWWWWdd.",
            "..dddddddddd..",
            "..............",
        ],
        {
            "e": _rgba(EMERALD[0]),
            "E": _rgba(EMERALD[1]),
            "D": _rgba(EMERALD[2]),
            "w": _rgba(WOOD[0]),
            "W": _rgba(WOOD[1]),
            "d": _rgba(WOOD[2]),
            "s": _rgba(STEEL[1]),
        },
    )

    # 10. icon_dim_nether: Chama Infernal de Ignis
    icons["icon_dim_nether"] = _render_grid(
        [
            "......f.......",
            ".....fFf......",
            "....fFFRf.....",
            "...fFFRRRf....",
            "..fFFRrrRFf...",
            "..FFRrffrRFF..",
            ".fFRrfggfrRFf.",
            ".FFRrfggfrRFF.",
            ".RRRrffffrRRR.",
            ".dRRRRffRRRRd.",
            "..dRRRRRRRRd..",
            "...ddRRRRdd...",
            ".....dddd.....",
            "..............",
        ],
        {
            "g": _rgba(GOLD[0]),
            "f": _rgba(FLAME[0]),
            "F": _rgba(FLAME[1]),
            "r": _rgba(CRIMSON[0]),
            "R": _rgba(CRIMSON[1]),
            "d": _rgba(CRIMSON[2]),
        },
    )

    # 11. icon_dim_aether: Ilha Flutuante Celeste com Cristal & Nuvens
    icons["icon_dim_aether"] = _render_grid(
        [
            "......cc......",
            ".....cCCc.....",
            "....cCWWCc....",
            ".....cCCc.....",
            "..ww..gg..ww..",
            ".wWWwgGGgwWWw.",
            "wWWWWGGGGWWWWw",
            ".cCCCCCCCCCCc.",
            "..cCCcCCcCCc..",
            "...dCCCCCCd...",
            "....dCCCCd....",
            ".....dCCd.....",
            "......dd......",
            "..............",
        ],
        {
            "W": _rgba("ffffff"),
            "w": _rgba("e2f5ff"),
            "c": _rgba(CYAN[0]),
            "C": _rgba(CYAN[1]),
            "d": _rgba(CYAN[2]),
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
        },
    )

    # 12. icon_dim_void: Orbe do Eclipse no Abismo Estelar
    icons["icon_dim_void"] = _render_grid(
        [
            "........vv....",
            "....vvVVv.....",
            "..vVddddVv....",
            ".vVddbbddVv...",
            ".VddbbbbddV.v.",
            "vVdbbbbbbdVvV.",
            "VddbbvvbbdVV..",
            "VddbbvvbbdV...",
            ".VddbbbbddV...",
            ".vVddbbddVv...",
            "..vVddddVv....",
            ".vVVvvvvV.....",
            "vv............",
            "..............",
        ],
        {
            "v": _rgba(VIOLET[0]),
            "V": _rgba(VIOLET[1]),
            "d": _rgba(VIOLET[2]),
            "b": _rgba("170b2b"),
        },
    )

    # === ÁRVORE DE TALENTOS (4) ===
    # 13. icon_branch_power: Espada de Poder Carmesim & Ouro
    icons["icon_branch_power"] = _render_grid(
        [
            "..........rr..",
            ".........rRRr.",
            "........rRrRr.",
            ".......rRrRd..",
            "......rRrRd...",
            ".....rRrRd....",
            "..g.rRrRd.....",
            "...gGRRd......",
            "....gGGg......",
            "...wWGGdg.....",
            "..wWWd..g.....",
            ".gGWd.........",
            ".dg...........",
            "..............",
        ],
        {
            "r": _rgba(CRIMSON[0]),
            "R": _rgba(CRIMSON[1]),
            "d": _rgba(CRIMSON[2]),
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "w": _rgba(WOOD[0]),
            "W": _rgba(WOOD[1]),
        },
    )

    # 14. icon_branch_vital: Coração Radiante Rubi/Ouro
    icons["icon_branch_vital"] = _render_grid(
        [
            "..............",
            "..rrr....rrr..",
            ".rRRRr..rRRRr.",
            "rRrrRRrrRRRRRr",
            "rRrRRRRRRRRRRr",
            "rRRRRRggRRRRRd",
            "rRRRRggggRRRRd",
            ".RRRRRggRRRRd.",
            "..RRRRRRRRRd..",
            "...RRRRRRRd...",
            "....RRRRRd....",
            ".....RRRd.....",
            "......dd......",
            "..............",
        ],
        {
            "r": _rgba(CRIMSON[0]),
            "R": _rgba(CRIMSON[1]),
            "d": _rgba(CRIMSON[2]),
            "g": _rgba(GOLD[0]),
        },
    )

    # 15. icon_branch_arcane: Estrela Cristalina Arcana Ciano/Violeta
    icons["icon_branch_arcane"] = _render_grid(
        [
            "......cc......",
            "......cC......",
            ".....cWWc.....",
            "....vCWWCv....",
            "...vVCWWCVv...",
            "..cCWWWWWWCc..",
            "ccCWWWWWCCWCcc",
            "..dCWWWWWWCd..",
            "...dVCWWCVd...",
            "....dCWWCd....",
            ".....dCCd.....",
            "......dC......",
            "......dd......",
            "..............",
        ],
        {
            "W": _rgba("ffffff"),
            "c": _rgba(CYAN[0]),
            "C": _rgba(CYAN[1]),
            "d": _rgba(CYAN[2]),
            "v": _rgba(VIOLET[0]),
            "V": _rgba(VIOLET[1]),
        },
    )

    # 16. icon_branch_wise: Grimório Aberto de Sabedoria
    icons["icon_branch_wise"] = _render_grid(
        [
            "..............",
            ".gGGGg..gGGGg.",
            "gGpppGggGpppGg",
            "GpccppGGppccpG",
            "GpppppGGpppppG",
            "GpccppGGppccpG",
            "GpppppGGpppppG",
            "GpccppGGppccpG",
            "GpppppGGpppppG",
            "dGppppGGppppGd",
            ".dGGGGddGGGGd.",
            "..dddd..dddd..",
            "..............",
            "..............",
        ],
        {
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "d": _rgba(GOLD[2]),
            "p": _rgba(PARCHMENT[0]),
            "c": _rgba(CYAN[1]),
        },
    )

    # === 8 CLASSES ===
    # 17. icon_cls_guerreiro: Espada + Escudo Carmesim/Ouro
    icons["icon_cls_guerreiro"] = _render_grid(
        [
            "...........ss.",
            "..........sSS.",
            "..gGGGGGGsSS..",
            ".gGRRRRRRSSd..",
            ".GRRgggRRRd...",
            ".GRRgGgRRRd...",
            ".GRRgggRRRd...",
            ".GRRRRRRRRd...",
            "..dRRRRRRd....",
            "...dRRRRd.....",
            "....dRRd......",
            ".....dd.......",
            "..............",
            "..............",
        ],
        {
            "s": _rgba(STEEL[0]),
            "S": _rgba(STEEL[1]),
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "R": _rgba(CRIMSON[1]),
            "d": _rgba(CRIMSON[2]),
        },
    )

    # 18. icon_cls_bruxo: Orbe Amaldiçoado Roxo + Chama Esmeralda
    icons["icon_cls_bruxo"] = _render_grid(
        [
            "......ee......",
            ".....eEEe.....",
            "....eE..Ee....",
            "...vVVVVVVv...",
            "..vVvvvvVVVv..",
            ".vVvVVVVVVVVv.",
            ".VVeEVVVVeEVV.",
            ".VVeeVVVVeeVV.",
            ".VVVVVVVVVVVV.",
            "..dVVVeeVVVd..",
            "...dVVVVVVd...",
            "....dGGGGd....",
            "...gGGGGGGg...",
            "..............",
        ],
        {
            "e": _rgba(EMERALD[0]),
            "E": _rgba(EMERALD[1]),
            "v": _rgba(VIOLET[0]),
            "V": _rgba(VIOLET[1]),
            "d": _rgba(VIOLET[2]),
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
        },
    )

    # 19. icon_cls_mago: Cajado Arcano com Cristal Flamejante/Ciano
    icons["icon_cls_mago"] = _render_grid(
        [
            "........cc....",
            ".......cWWc...",
            "......cCWWCc..",
            "......cCCCCc..",
            ".......gGGg...",
            "......gGwWg...",
            ".....wWWd.....",
            "....wWWd......",
            "...wWWd.......",
            "..wWWd........",
            ".wWWd.........",
            ".gWd..........",
            ".dg...........",
            "..............",
        ],
        {
            "W": _rgba("ffffff"),
            "c": _rgba(CYAN[0]),
            "C": _rgba(CYAN[1]),
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "w": _rgba(WOOD[0]),
            "d": _rgba(WOOD[2]),
        },
    )

    # 20. icon_cls_paladino: Martelo Sagrado / Escudo Solar Dourado
    icons["icon_cls_paladino"] = _render_grid(
        [
            ".....gGGg.....",
            "....gGWWGg....",
            "..gGGWWWWGGg..",
            ".gGGGWggWGGGg.",
            ".GGWWWWWWWWGG.",
            ".GGWWWWWWWWGG.",
            ".dGGGWggWGGGd.",
            "..dGGWWWWGGd..",
            "...dGGWWGGd...",
            "....dGGGGd....",
            ".....dGGd.....",
            "......dd......",
            "..............",
            "..............",
        ],
        {
            "W": _rgba("fffdf0"),
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "d": _rgba(GOLD[2]),
        },
    )

    # 21. icon_cls_vampiro: Asas de Morcego & Gota Carmesim
    icons["icon_cls_vampiro"] = _render_grid(
        [
            "..............",
            "......rr......",
            ".ss..rRRr..ss.",
            "sSSsrRrRRrsSSs",
            "sSSSrRRRRrSSSs",
            "dSSSrRRRRrSSSd",
            ".dSS.RRRR.SSd.",
            "..d..dRRd..d..",
            "......dd......",
            "....gGGGGg....",
            ".....dGGd.....",
            "....dGGGGd....",
            "..............",
            "..............",
        ],
        {
            "r": _rgba(CRIMSON[0]),
            "R": _rgba(CRIMSON[1]),
            "d": _rgba(CRIMSON[2]),
            "s": _rgba(SHADOW[0]),
            "S": _rgba(SHADOW[1]),
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
        },
    )

    # 22. icon_cls_bardo: Lira Dourada com Nota Musical Ciano
    icons["icon_cls_bardo"] = _render_grid(
        [
            ".........ccc..",
            "..gG....gGGc..",
            ".gG......GGc..",
            ".Gg.w..w.GG...",
            ".GG.w..w.GGc..",
            ".GG.w..w.GG...",
            ".GG.w..w.GG...",
            "..GGw..wGG....",
            "...GGGGGG.....",
            "....dGGd......",
            "....gGGg......",
            "...gGGGGg.....",
            "...dddddd.....",
            "..............",
        ],
        {
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "d": _rgba(GOLD[2]),
            "w": _rgba("fff5d6"),
            "c": _rgba(CYAN[1]),
        },
    )

    # 23. icon_cls_arqueiro: Arco Recurvo com Flecha Esmeralda
    icons["icon_cls_arqueiro"] = _render_grid(
        [
            "........ee....",
            ".....ww.eEe...",
            "...wwWWsEe....",
            "..wWW..se.....",
            ".wWW..s..s....",
            ".wW..s....s...",
            ".wW.s......s..",
            ".wWs........s.",
            ".wWs..........",
            "..wWW.........",
            "...wwWW.......",
            ".....ww.......",
            "..............",
            "..............",
        ],
        {
            "w": _rgba(WOOD[0]),
            "W": _rgba(WOOD[1]),
            "s": _rgba(STEEL[0]),
            "e": _rgba(EMERALD[0]),
            "E": _rgba(EMERALD[1]),
        },
    )

    # 24. icon_cls_assassino: Adagas Gêmeas Sombrias com Brilho Violeta
    icons["icon_cls_assassino"] = _render_grid(
        [
            ".vv........vv.",
            ".vVs......sVv.",
            "..vSs....sSv..",
            "...vSs..sSv...",
            "....vSssSv....",
            ".....sSSs.....",
            "....sSssSs....",
            "...sSd..dSs...",
            "..gGd....dGg..",
            ".wWg......gWw.",
            ".dw........wd.",
            "..............",
            "..............",
            "..............",
        ],
        {
            "v": _rgba(VIOLET[0]),
            "V": _rgba(VIOLET[1]),
            "s": _rgba(STEEL[0]),
            "S": _rgba(STEEL[1]),
            "d": _rgba(SHADOW[2]),
            "g": _rgba(GOLD[0]),
            "G": _rgba(GOLD[1]),
            "w": _rgba(WOOD[0]),
            "W": _rgba(WOOD[1]),
        },
    )

    return icons


# ---------------------------------------------------------------------------
# Textura 9-Slice 24x24 do Card HUD RPG
# ---------------------------------------------------------------------------
def _build_hud_frame_9slice() -> Image.Image:
    """
    24x24 RGBA com nineslice_size = 4:
      - Cantos 4x4 e bordas uniformes nas faixas 4..19 para esticamento limpo.
      - Fundo obsidian-roxo translúcido (alpha 215).
      - Borda dupla pixel-art dourada externa + filete interno ciano arcano.
    """
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    px = im.load()

    bg = (18, 12, 32, 215)
    outer = (10, 7, 18, 242)
    gold_hi = (255, 240, 168, 255)
    gold_mid = (244, 191, 50, 255)
    gold_dk = (168, 108, 20, 255)
    sep = (26, 18, 44, 232)
    cyan_line = (86, 224, 255, 196)
    cyan_gem = (210, 252, 255, 255)

    for y in range(24):
        for x in range(24):
            # Chanfro nos 4 cantos extremos (0,0), (23,0), (0,23), (23,23)
            if (x in (0, 23)) and (y in (0, 23)):
                px[x, y] = (0, 0, 0, 0)
                continue

            # Anel 0: contorno obsidian escuro
            if x == 0 or y == 0 or x == 23 or y == 23:
                px[x, y] = outer
            # Anel 1: borda dourada com luz no topo/esquerda e sombra embaixo/direita
            elif x == 1 or y == 1 or x == 22 or y == 22:
                if (x in (1, 2) and y in (1, 2)) or y == 1 or x == 1:
                    px[x, y] = gold_hi if (x <= 2 and y <= 2) else gold_mid
                else:
                    px[x, y] = gold_dk if (x == 22 and y == 22) else gold_mid
            # Anel 2: separador escuro
            elif x == 2 or y == 2 or x == 21 or y == 21:
                px[x, y] = sep
            # Anel 3: borda interna ciano arcano com gemas nos 4 cantos
            elif x == 3 or y == 3 or x == 20 or y == 20:
                if x in (3, 20) and y in (3, 20):
                    px[x, y] = cyan_gem
                else:
                    px[x, y] = cyan_line
            # Interior 4..19: fundo obsidian-roxo translúcido uniforme (ideal para 9-slice)
            else:
                px[x, y] = bg

    return im


# ---------------------------------------------------------------------------
# JSON UI: RP/ui/hud_screen.json
# ---------------------------------------------------------------------------
def _build_hud_screen_json() -> dict:
    return {
        "namespace": "hud",
        "aetheria_hud_label": {
            "type": "label",
            "text": "$actionbar_text",
            "shadow": True,
            "localize": False,
            "text_alignment": "left",
            "font_scale_factor": 0.88,
            "layer": 21,
            "anchor_from": "center",
            "anchor_to": "center",
        },
        "aetheria_hud_card": {
            "type": "image",
            "texture": "textures/ui/aetheria_hud_frame",
            "anchor_from": "top_left",
            "anchor_to": "top_left",
            "offset": [42, 38],
            "size": ["100%c + 14px", "100%c + 10px"],
            "layer": 20,
            "$atext": "$actionbar_text",
            "visible": "(not (($atext - 'AETHERIA') = $atext))",
            "controls": [
                {"aetheria_hud_label@hud.aetheria_hud_label": {}},
            ],
        },
        "aetheria_hud_factory": {
            "type": "panel",
            "size": ["100%", "100%"],
            "factory": {
                "name": "hud_actionbar_text_factory",
                "control_ids": {
                    "hud_actionbar_text": "aetheria_hud_card@hud.aetheria_hud_card",
                },
            },
        },
        # Template base para atalhos Quick-Cast nativos (sem Cheats, via hotbar_items + button.hotbar_select)
        "aetheria_qcast_button_base@common.button": {
            "size": [35, 35],
            "layer": 45,
            "anchor_from": "bottom_right",
            "anchor_to": "bottom_right",
            "focus_enabled": False,
            "consume_event": True,
            "sound_name": "random.click",
            "sound_volume": 0.45,
            "sound_pitch": 1.15,
            "default_control": "default",
            "hover_control": "hover",
            "pressed_control": "pressed",
            "collection_name": "hotbar_items",
            "collection_index": "$qcast_slot_index",
            "bindings": [
                {
                    "binding_type": "collection_details",
                    "binding_collection_name": "hotbar_items",
                }
            ],
            "button_mappings": [
                {
                    "from_button_id": "button.menu_select",
                    "to_button_id": "button.hotbar_select",
                    "mapping_type": "pressed",
                },
                {
                    "from_button_id": "button.menu_secondary_select",
                    "to_button_id": "button.hotbar_select",
                    "mapping_type": "pressed",
                },
            ],
            "controls": [
                {
                    "default": {
                        "type": "image",
                        "texture": "$qcast_default_texture",
                        "size": ["100%", "100%"],
                        "layer": 1,
                        "controls": [
                            {
                                "badge_label": {
                                    "type": "label",
                                    "text": "$qcast_badge",
                                    "color": "$qcast_text_color",
                                    "shadow": True,
                                    "localize": False,
                                    "font_size": "normal",
                                    "font_scale_factor": 0.7,
                                    "anchor_from": "bottom_middle",
                                    "anchor_to": "bottom_middle",
                                    "offset": [0, -3],
                                    "layer": 2,
                                }
                            }
                        ],
                    }
                },
                {
                    "hover": {
                        "type": "image",
                        "texture": "$qcast_hover_texture",
                        "size": ["100%", "100%"],
                        "layer": 1,
                        "controls": [
                            {
                                "badge_label": {
                                    "type": "label",
                                    "text": "$qcast_badge",
                                    "color": [1.0, 1.0, 1.0],
                                    "shadow": True,
                                    "localize": False,
                                    "font_size": "normal",
                                    "font_scale_factor": 0.72,
                                    "anchor_from": "bottom_middle",
                                    "anchor_to": "bottom_middle",
                                    "offset": [0, -3],
                                    "layer": 2,
                                }
                            }
                        ],
                    }
                },
                {
                    "pressed": {
                        "type": "image",
                        "texture": "$qcast_pressed_texture",
                        "size": ["100%", "100%"],
                        "layer": 1,
                        "controls": [
                            {
                                "badge_label": {
                                    "type": "label",
                                    "text": "$qcast_badge",
                                    "color": [1.0, 1.0, 1.0],
                                    "shadow": True,
                                    "localize": False,
                                    "font_size": "normal",
                                    "font_scale_factor": 0.68,
                                    "anchor_from": "bottom_middle",
                                    "anchor_to": "bottom_middle",
                                    "offset": [0, -2],
                                    "layer": 2,
                                }
                            }
                        ],
                    }
                },
            ],
        },
        # ⚡1 -> Hotbar slot 9 (collection_index: 8), botão inferior da pilha vertical no canto inferior direito
        "aetheria_qcast1_button@hud.aetheria_qcast_button_base": {
            "$qcast_slot_index": 8,
            "$qcast_default_texture": "textures/ui/aetheria_qcast1",
            "$qcast_hover_texture": "textures/ui/aetheria_qcast1_hover",
            "$qcast_pressed_texture": "textures/ui/aetheria_qcast1_pressed",
            "$qcast_badge": "⚡1",
            "$qcast_text_color": [1.0, 0.92, 0.48],
            "offset": [-8, -8],
        },
        # ⚡2 -> Hotbar slot 8 (collection_index: 7), botão superior da pilha vertical (acima do ⚡1)
        "aetheria_qcast2_button@hud.aetheria_qcast_button_base": {
            "$qcast_slot_index": 7,
            "$qcast_default_texture": "textures/ui/aetheria_qcast2",
            "$qcast_hover_texture": "textures/ui/aetheria_qcast2_hover",
            "$qcast_pressed_texture": "textures/ui/aetheria_qcast2_pressed",
            "$qcast_badge": "⚡2",
            "$qcast_text_color": [0.92, 0.74, 1.0],
            "offset": [-8, -49],
        },
        # Pilha vertical Quick-Cast (⚡2 sobre ⚡1) ancorada em bottom_right, botões 35px (-25%)
        "aetheria_qcast_bar": {
            "type": "panel",
            "anchor_from": "bottom_right",
            "anchor_to": "bottom_right",
            "offset": [0, 0],
            "size": [51, 92],
            "layer": 45,
            "collection_name": "hotbar_items",
            "controls": [
                {"aetheria_qcast2_button@hud.aetheria_qcast2_button": {}},
                {"aetheria_qcast1_button@hud.aetheria_qcast1_button": {}},
            ],
        },
        "root_panel": {
            "modifications": [
                {
                    "array_name": "controls",
                    "operation": "insert_front",
                    "value": [
                        {"aetheria_hud_factory@hud.aetheria_hud_factory": {}},
                        {"aetheria_qcast_bar@hud.aetheria_qcast_bar": {}},
                    ],
                }
            ]
        },
        "hud_actionbar_text": {
            "$atext": "$actionbar_text",
            "visible": "(($atext - 'AETHERIA') = $atext)",
            "offset": [0, "50%-80px"],
        },
    }


# ---------------------------------------------------------------------------
# Renderização 9-slice para Prévia Visual 960x540
# ---------------------------------------------------------------------------
def _draw_nineslice(frame: Image.Image, target_w: int, target_h: int, border: int = 4, scale: int = 2) -> Image.Image:
    """Renderiza a textura 9-slice 24x24 em (target_w, target_h) preservando bordas pixel-art."""
    b = border
    fw, fh = frame.size
    sb = b * scale
    out = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))

    # 9 regiões da fonte
    tl = frame.crop((0, 0, b, b)).resize((sb, sb), Image.NEAREST)
    tr = frame.crop((fw - b, 0, fw, b)).resize((sb, sb), Image.NEAREST)
    bl = frame.crop((0, fh - b, b, fh)).resize((sb, sb), Image.NEAREST)
    br = frame.crop((fw - b, fh - b, fw, fh)).resize((sb, sb), Image.NEAREST)

    mw = max(1, target_w - 2 * sb)
    mh = max(1, target_h - 2 * sb)

    top = frame.crop((b, 0, fw - b, b)).resize((mw, sb), Image.NEAREST)
    bot = frame.crop((b, fh - b, fw - b, fh)).resize((mw, sb), Image.NEAREST)
    left = frame.crop((0, b, b, fh - b)).resize((sb, mh), Image.NEAREST)
    right = frame.crop((fw - b, b, fw, fh - b)).resize((sb, mh), Image.NEAREST)
    mid = frame.crop((b, b, fw - b, fh - b)).resize((mw, mh), Image.NEAREST)

    out.paste(tl, (0, 0), tl)
    out.paste(tr, (target_w - sb, 0), tr)
    out.paste(bl, (0, target_h - sb), bl)
    out.paste(br, (target_w - sb, target_h - sb), br)
    out.paste(top, (sb, 0), top)
    out.paste(bot, (sb, target_h - sb), bot)
    out.paste(left, (0, sb), left)
    out.paste(right, (target_w - sb, sb), right)
    out.paste(mid, (sb, sb), mid)
    return out


def _load_font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = []
    if mono:
        candidates.extend([
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        ])
    elif bold:
        candidates.extend([
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        ])
    else:
        candidates.extend([
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        ])
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _draw_colored_segments(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    segments: list[tuple[str, tuple[int, int, int]]],
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    shadow: bool = True,
) -> int:
    cx = x
    for text, color in segments:
        if shadow:
            draw.text((cx + 1, y + 1), text, font=font, fill=(10, 8, 16, 230))
        draw.text((cx, y), text, font=font, fill=color)
        bbox = draw.textbbox((cx, y), text, font=font)
        cx = bbox[2]
    return cx


def _generate_preview(frame: Image.Image, icons: dict[str, Image.Image], preview_out: Path) -> None:
    """Gera mockup 960x540 simulando tela de iPhone com HUD RPG top-left e Hub com ícones reais."""
    W, H = 960, 540
    img = Image.new("RGBA", (W, H), (14, 12, 24, 255))
    d = ImageDraw.Draw(img)

    # Gradiente de fundo elegante
    for y in range(H):
        t = y / H
        r = int(14 + 14 * t)
        g = int(12 + 10 * t)
        b = int(26 + 22 * t)
        d.line([(0, y), (W, y)], fill=(r, g, b, 255))

    f_title = _load_font(18, bold=True)
    f_sub = _load_font(11, bold=False)
    f_hud = _load_font(11, bold=True)
    f_hud_mono = _load_font(11, bold=True, mono=True)
    f_small = _load_font(10, bold=False)
    f_btn = _load_font(11, bold=True)
    f_badge = _load_font(9, bold=True)

    # Cabeçalho da prévia
    d.text((22, 12), "AETHERIA RPG v4.0 — HUD Mobile & Quick-Cast Nativo (Sem Cheats)", font=f_title, fill=(255, 226, 130, 255))
    d.text((22, 35), "Card RPG Top-Left (9-Slice)  •  ⚡1/⚡2 abaixo do Pulo (bottom_right, hotbar_select slots 9/8)  •  24 Ícones 16×16", font=f_sub, fill=(175, 195, 225, 255))

    # ==================== LADO ESQUERDO: TELA IPHONE MINECRAFT ====================
    px0, py0, px1, py1 = 22, 58, 592, 412
    # Moldura do iPhone landscape
    d.rounded_rectangle([px0 - 6, py0 - 6, px1 + 6, py1 + 6], radius=24, fill=(26, 26, 34, 255), outline=(88, 92, 118, 255), width=2)
    d.rounded_rectangle([px0, py0, px1, py1], radius=18, fill=(40, 62, 92, 255))

    # Cenário estilizado de Minecraft (céu do Éter/Overworld + ilhas + terreno)
    scene = Image.new("RGBA", (px1 - px0, py1 - py0), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scene)
    sw, sh = scene.size
    for y in range(sh):
        t = y / sh
        if t < 0.58:
            k = t / 0.58
            col = (int(44 + 42 * k), int(78 + 72 * k), int(146 + 68 * k), 255)
        else:
            k = (t - 0.58) / 0.42
            col = (int(42 + 12 * k), int(86 - 24 * k), int(56 - 18 * k), 255)
        sd.line([(0, y), (sw, y)], fill=col)

    # Montanhas / ilhas flutuantes blocadas
    sd.polygon([(70, 205), (140, 145), (225, 205)], fill=(54, 72, 108, 255))
    sd.polygon([(200, 205), (300, 128), (410, 205)], fill=(45, 62, 96, 255))
    sd.polygon([(380, 205), (470, 152), (570, 205)], fill=(52, 70, 104, 255))
    # Ilha flutuante do Éter no céu
    sd.rectangle([420, 84, 515, 96], fill=(125, 224, 255, 220))
    sd.rectangle([432, 96, 503, 108], fill=(82, 128, 178, 230))
    sd.rectangle([450, 108, 485, 118], fill=(60, 92, 138, 230))
    # Terreno pixelado simples
    for bx in range(0, sw, 24):
        sd.rectangle([bx, 205, bx + 23, 217], fill=(76, 152, 68, 255))
        sd.rectangle([bx, 217, bx + 23, 235], fill=(96, 66, 44, 255))

    # Máscara arredondada da tela
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=18, fill=255)
    img.paste(scene, (px0, py0), mask)

    # Dynamic Island (lado esquerdo em modo landscape)
    di_x0, di_y0, di_x1, di_y1 = px0 + 8, py0 + 130, px0 + 24, py0 + 222
    d.rounded_rectangle([di_x0, di_y0, di_x1, di_y1], radius=8, fill=(8, 8, 12, 255), outline=(45, 48, 60, 255))
    d.text((px0 + 10, di_y1 + 5), "DI", font=f_badge, fill=(190, 205, 230, 220))

    # Pocket UI Corações + Coordenadas (topo esquerdo)
    for i in range(10):
        hx = px0 + 34 + i * 11
        hy = py0 + 10
        d.rectangle([hx, hy, hx + 8, hy + 8], fill=(225, 45, 52, 255), outline=(45, 10, 14, 255))
    d.rounded_rectangle([px0 + 34, py0 + 22, px0 + 150, py0 + 35], radius=3, fill=(15, 15, 20, 175))
    d.text((px0 + 39, py0 + 23), "Pos: 128, 72, -44", font=f_badge, fill=(235, 235, 235, 255))

    # Guia visual da margem segura offset [42, 38]
    card_x = px0 + 42
    card_y = py0 + 38
    d.line([(px0 + 2, card_y), (card_x, card_y)], fill=(90, 228, 255, 190), width=1)
    d.line([(card_x, py0 + 2), (card_x, card_y)], fill=(90, 228, 255, 190), width=1)

    # Card HUD RPG 9-slice real!
    card_w, card_h = 338, 72
    hud_card = _draw_nineslice(frame, card_w, card_h, border=4, scale=2)
    img.paste(hud_card, (card_x, card_y), hud_card)

    # Texto das 3 linhas do Card RPG
    _draw_colored_segments(
        d, card_x + 12, card_y + 10,
        [
            ("✦ AETHERIA ", (255, 204, 64)),
            ("· ", (145, 150, 168)),
            ("⚔ Guerreiro ", (255, 240, 120)),
            ("Nv.18 ", (245, 245, 250)),
            ("· ", (145, 150, 168)),
            ("Éter Celeste", (100, 232, 255)),
        ],
        f_hud,
    )
    _draw_colored_segments(
        d, card_x + 12, card_y + 29,
        [
            ("❤ ", (255, 86, 86)),
            ("██████", (240, 68, 68)),
            ("░░ ", (95, 95, 110)),
            ("24/30   ", (245, 245, 250)),
            ("♦ ", (94, 228, 255)),
            ("███████", (76, 212, 255)),
            ("░ ", (95, 95, 110)),
            ("84", (245, 245, 250)),
        ],
        f_hud_mono,
    )
    _draw_colored_segments(
        d, card_x + 12, card_y + 48,
        [
            ("⚡1 ", (255, 228, 92)),
            ("Golpe ", (245, 245, 250)),
            ("OK   ", (98, 242, 128)),
            ("⚡2 ", (226, 136, 255)),
            ("Fúria ", (245, 245, 250)),
            ("4s", (255, 102, 102)),
        ],
        f_hud,
    )

    # Etiqueta callout do offset
    d.rounded_rectangle([card_x + card_w + 8, card_y + 10, px1 - 12, card_y + 58], radius=6, fill=(18, 14, 34, 220), outline=(90, 226, 255, 220))
    d.text((card_x + card_w + 15, card_y + 16), "offset: [42, 38]", font=f_badge, fill=(110, 236, 255, 255))
    d.text((card_x + card_w + 15, card_y + 30), "Livre da Dynamic Island,", font=f_badge, fill=(225, 225, 238, 255))
    d.text((card_x + card_w + 15, card_y + 42), "corações e coordenadas!", font=f_badge, fill=(225, 225, 238, 255))

    # Alerta rápido de combate elevado (offset [0, 50%-80px])
    alert_w, alert_h = 250, 22
    alert_x = px0 + (sw - alert_w) // 2 - 20
    alert_y = py0 + sh - 156
    d.rounded_rectangle([alert_x, alert_y, alert_x + alert_w, alert_y + alert_h], radius=5, fill=(20, 14, 28, 185), outline=(244, 191, 50, 170))
    d.text((alert_x + 14, alert_y + 4), "⚡ Golpe Sísmico! -34 HP (Crítico!)", font=f_small, fill=(255, 228, 120, 255))
    d.text((alert_x + alert_w + 6, alert_y + 5), "offset [0, 50%-80px]", font=f_badge, fill=(255, 220, 130, 220))

    # Controles Touch Mobile translúcidos (overlay alpha_composite)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    # D-pad (esquerda)
    dpx, dpy = px0 + 58, py1 - 76
    for rx, ry in ((dpx, dpy - 22), (dpx, dpy + 22), (dpx - 22, dpy), (dpx + 22, dpy)):
        od.rounded_rectangle([rx - 10, ry - 10, rx + 10, ry + 10], radius=4, fill=(255, 255, 255, 52), outline=(255, 255, 255, 130))

    # Silhueta do botão padrão de PULO (Jump) do Bedrock Mobile (acima dos atalhos ⚡1/⚡2)
    jmp_sz = 52
    jmp_x1 = px1 - 24
    jmp_x0 = jmp_x1 - jmp_sz
    jmp_y1 = py1 - 66
    jmp_y0 = jmp_y1 - jmp_sz
    od.rounded_rectangle(
        [jmp_x0, jmp_y0, jmp_x1, jmp_y1],
        radius=12,
        fill=(255, 255, 255, 54),
        outline=(255, 255, 255, 165),
        width=2,
    )
    # Seta/chevron de Pulo dentro da silhueta
    jcx, jcy = (jmp_x0 + jmp_x1) // 2, (jmp_y0 + jmp_y1) // 2
    od.polygon([(jcx, jcy - 13), (jcx - 12, jcy + 3), (jcx - 5, jcy + 3), (jcx - 5, jcy + 12), (jcx + 5, jcy + 12), (jcx + 5, jcy + 3), (jcx + 12, jcy + 3)], fill=(255, 255, 255, 165))
    od.text((jmp_x0 + 11, jmp_y0 - 13), "PULO", font=f_badge, fill=(235, 244, 255, 220))

    img = Image.alpha_composite(img, overlay)
    d = ImageDraw.Draw(img)

    # Botões RPG Quick-Cast ⚡2 (slot 8) e ⚡1 (slot 9) diretamente ABAIXO do Pulo (bottom_right)
    q1_tex = _build_qcast_texture("gold", "default").resize((46, 46), Image.NEAREST)
    q2_tex = _build_qcast_texture("violet", "default").resize((46, 46), Image.NEAREST)
    q1_x, q1_y = px1 - 14 - 46, py1 - 10 - 46
    q2_x, q2_y = px1 - 64 - 46, py1 - 10 - 46
    img.paste(q2_tex, (q2_x, q2_y), q2_tex)
    img.paste(q1_tex, (q1_x, q1_y), q1_tex)

    # Badges ⚡2 e ⚡1 sobre os botões (espelhando badge_label do hud_screen.json)
    for bx, by, lbl, col in (
        (q2_x, q2_y, "⚡2", (236, 188, 255, 255)),
        (q1_x, q1_y, "⚡1", (255, 236, 124, 255)),
    ):
        tw = d.textlength(lbl, font=f_btn)
        tx = int(bx + (46 - tw) / 2)
        ty = by + 30
        d.text((tx + 1, ty + 1), lbl, font=f_btn, fill=(10, 8, 18, 240))
        d.text((tx, ty), lbl, font=f_btn, fill=col)

    # Callout explicativo da barra Quick-Cast nativa
    d.rounded_rectangle([px1 - 246, py1 - 114, px1 - 88, py1 - 62], radius=6, fill=(18, 14, 34, 225), outline=(244, 191, 50, 220))
    d.text((px1 - 239, py1 - 108), "aetheria_qcast_bar", font=f_badge, fill=(255, 224, 118, 255))
    d.text((px1 - 239, py1 - 95), "⚡2 [-64,-10] · ⚡1 [-14,-10]", font=f_badge, fill=(228, 234, 248, 255))
    d.text((px1 - 239, py1 - 82), "Nativo: hotbar_select (8/9)", font=f_badge, fill=(116, 242, 168, 255))
    d.line([(px1 - 118, py1 - 62), (q2_x + 23, q2_y)], fill=(244, 191, 50, 210), width=1)

    # Hotbar Minecraft
    hb_w = 9 * 24
    hb_x = px0 + (sw - hb_w) // 2 - 22
    hb_y = py1 - 34
    d.rectangle([hb_x - 2, hb_y - 2, hb_x + hb_w + 2, hb_y + 26], fill=(24, 24, 30, 210), outline=(140, 145, 165, 220))
    for i in range(9):
        sx = hb_x + i * 24
        outline_col = (255, 212, 72, 240) if i == 8 else ((196, 132, 252, 240) if i == 7 else (90, 95, 110, 200))
        d.rectangle([sx + 1, hb_y + 1, sx + 22, hb_y + 22], outline=outline_col)
    # Slot 1 com arma e slots 8/9 marcados como Q2/Q1
    ic_sw = icons["icon_cls_guerreiro"].resize((18, 18), Image.NEAREST)
    ic_am = icons["icon_hub_skills"].resize((18, 18), Image.NEAREST)
    img.paste(ic_sw, (hb_x + 3, hb_y + 3), ic_sw)
    img.paste(ic_am, (hb_x + 27, hb_y + 3), ic_am)
    d.text((hb_x + 7 * 24 + 4, hb_y + 6), "Q2", font=f_badge, fill=(226, 168, 255, 255))
    d.text((hb_x + 8 * 24 + 4, hb_y + 6), "Q1", font=f_badge, fill=(255, 226, 112, 255))

    # ==================== FAIXA INFERIOR ESQUERDA: MODO COMPACTO & 8 CLASSES ====================
    bx0, by0, bx1, by1 = 22, 426, 592, 524
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=10, fill=(22, 18, 38, 235), outline=(82, 72, 124, 255))
    d.text((bx0 + 12, by0 + 8), "8 Classes — Ícones Pixel-Art 16×16 (ActionFormData)", font=f_btn, fill=(255, 224, 128, 255))

    cls_list = [
        ("icon_cls_guerreiro", "Guerreiro"),
        ("icon_cls_bruxo", "Bruxo"),
        ("icon_cls_mago", "Mago"),
        ("icon_cls_paladino", "Paladino"),
        ("icon_cls_vampiro", "Vampiro"),
        ("icon_cls_bardo", "Bardo"),
        ("icon_cls_arqueiro", "Arqueiro"),
        ("icon_cls_assassino", "Assassino"),
    ]
    for idx, (ikey, label) in enumerate(cls_list):
        cx = bx0 + 14 + idx * 69
        cy = by0 + 30
        d.rounded_rectangle([cx, cy, cx + 62, cy + 58], radius=6, fill=(32, 26, 54, 240), outline=(92, 84, 138, 220))
        ic = icons[ikey].resize((32, 32), Image.NEAREST)
        img.paste(ic, (cx + 15, cy + 5), ic)
        tw = d.textlength(label, font=f_badge)
        d.text((cx + (62 - tw) / 2, cy + 42), label, font=f_badge, fill=(230, 234, 246, 255))

    # ==================== LADO DIREITO: MENU HUB ACTIONFORMDATA ====================
    mx0, my0, mx1, my1 = 612, 58, 938, 524
    d.rounded_rectangle([mx0, my0, mx1, my1], radius=12, fill=(34, 32, 46, 245), outline=(120, 110, 160, 255), width=2)
    d.rounded_rectangle([mx0 + 2, my0 + 2, mx1 - 2, my0 + 36], radius=10, fill=(46, 38, 72, 255))
    d.text((mx0 + 14, my0 + 11), "✦ HUB AETHERIA (ActionFormData)", font=f_btn, fill=(255, 226, 130, 255))

    hub_buttons = [
        ("icon_hub_skills", "Habilidades & Dual Quick-Cast", "Equipar ⚡1 Arma e ⚡2 Amuleto"),
        ("icon_hub_portal", "Orbe dos 4 Reinos", "Overworld · Ignis · Éter · Abismo"),
        ("icon_hub_forge", "Forja Rúnica de Aetheria", "Aprimorar armas e armaduras"),
        ("icon_hub_tree", "Árvore de Talentos", "Poder · Vitalidade · Arcano · Sábio"),
        ("icon_hub_rift", "Fendas Arcanas & Chefões", "Ondas de combate e recompensas"),
        ("icon_hub_gear", "Equipamento & Classe", "Bônus de conjunto e perfil"),
        ("icon_hub_stats", "Atributos & Progresso", "Nível, XP, fendas e conquistas"),
        ("icon_hub_hud", "Layout HUD Mobile", "Modo: Card / Compacto / Oculto"),
    ]
    for i, (ikey, title, sub) in enumerate(hub_buttons):
        ry = my0 + 44 + i * 41
        d.rounded_rectangle([mx0 + 10, ry, mx1 - 10, ry + 36], radius=6, fill=(52, 48, 68, 255), outline=(96, 92, 128, 255))
        d.rounded_rectangle([mx0 + 14, ry + 4, mx0 + 42, ry + 32], radius=4, fill=(28, 24, 42, 255))
        ic = icons[ikey].resize((24, 24), Image.NEAREST)
        img.paste(ic, (mx0 + 16, ry + 6), ic)
        d.text((mx0 + 50, ry + 5), title, font=f_small, fill=(250, 246, 255, 255))
        d.text((mx0 + 50, ry + 19), sub, font=f_badge, fill=(176, 184, 212, 255))

    # Rodapé direito: 4 Dimensões + 4 Ramos de Talentos
    sy = my0 + 378
    d.text((mx0 + 12, sy), "4 Dimensões & 4 Ramos de Talentos (16×16)", font=f_badge, fill=(120, 232, 255, 255))
    extra_icons = [
        "icon_dim_overworld",
        "icon_dim_nether",
        "icon_dim_aether",
        "icon_dim_void",
        "icon_branch_power",
        "icon_branch_vital",
        "icon_branch_arcane",
        "icon_branch_wise",
    ]
    for i, ikey in enumerate(extra_icons):
        ex = mx0 + 12 + i * 38
        ey = sy + 18
        d.rounded_rectangle([ex, ey, ex + 34, ey + 34], radius=5, fill=(26, 22, 44, 255), outline=(88, 82, 130, 230))
        ic = icons[ikey].resize((24, 24), Image.NEAREST)
        img.paste(ic, (ex + 5, ey + 5), ic)

    d.text((mx0 + 12, sy + 60), "9-Slice Frame 24×24:", font=f_badge, fill=(255, 220, 125, 255))
    f_zoom = frame.resize((36, 36), Image.NEAREST)
    img.paste(f_zoom, (mx0 + 132, sy + 54), f_zoom)
    d.text((mx0 + 176, sy + 60), "nineslice_size: 4", font=f_badge, fill=(185, 200, 225, 255))
    d.text((mx0 + 176, sy + 73), "alpha ~215 obsidian", font=f_badge, fill=(185, 200, 225, 255))

    preview_out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(preview_out, format="PNG")


def _build_qcast_texture(theme: str = "gold", state: str = "default") -> Image.Image:
    """
    Botão RPG 48x48 de alto contraste (9-slice compatível, nineslice_size: 6) para ⚡1 e ⚡2.
    - theme: "gold" (⚡1) ou "violet" (⚡2)
    - state: "default" | "hover" | "pressed"
    Desenha moldura chanfrada obsidian + borda dupla metálica + gemas nos cantos + raio arcano
    na metade superior, deixando a faixa inferior limpa para o badge ⚡1 / ⚡2.
    """
    im = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    px = im.load()

    if theme == "gold":
        b_hi = _rgba("fff4b0")
        b_mid = _rgba("f5be32")
        b_dk = _rgba("9e6210")
        inner_glow = _rgba("ffe484", 190)
        gem = _rgba("78f0ff")
        bg_def = (22, 16, 36, 228)
        bg_hov = (36, 26, 56, 238)
        bg_prs = (54, 38, 22, 244)
        bolt_fill = _rgba("ffe052")
        bolt_hi = _rgba("fff9cc")
    else:
        b_hi = _rgba("f3d4ff")
        b_mid = _rgba("c074fc")
        b_dk = _rgba("63249e")
        inner_glow = _rgba("d89eff", 190)
        gem = _rgba("ff9ce6")
        bg_def = (22, 14, 40, 228)
        bg_hov = (38, 22, 64, 238)
        bg_prs = (58, 28, 76, 244)
        bolt_fill = _rgba("d896ff")
        bolt_hi = _rgba("fff2ff")

    outer = (10, 7, 18, 248)
    sep = (18, 12, 30, 238)
    bg = bg_prs if state == "pressed" else (bg_hov if state == "hover" else bg_def)
    top_border = b_dk if state == "pressed" else b_hi
    bot_border = b_hi if state == "pressed" else b_dk

    for y in range(48):
        for x in range(48):
            # Chanfro nos 4 cantos (2px diagonal)
            if (x + y < 2) or ((47 - x) + y < 2) or (x + (47 - y) < 2) or ((47 - x) + (47 - y) < 2):
                continue
            # Anel 0: contorno obsidian
            if x == 0 or y == 0 or x == 47 or y == 47 or (x + y == 2) or ((47 - x) + y == 2) or (x + (47 - y) == 2) or ((47 - x) + (47 - y) == 2):
                px[x, y] = outer
            # Anéis 1-2: moldura metálica chanfrada
            elif x in (1, 2) or y in (1, 2) or x in (45, 46) or y in (45, 46):
                if y in (1, 2) or x in (1, 2):
                    px[x, y] = top_border if (x == 1 or y == 1) else b_mid
                else:
                    px[x, y] = bot_border if (x == 46 or y == 46) else b_mid
            # Anel 3: sulco escuro
            elif x == 3 or y == 3 or x == 44 or y == 44:
                px[x, y] = sep
            # Anel 4: filete luminoso interno + gemas nos 4 cantos
            elif x == 4 or y == 4 or x == 43 or y == 43:
                if (x in (4, 5, 42, 43)) and (y in (4, 5, 42, 43)):
                    px[x, y] = gem
                elif state in ("hover", "pressed"):
                    px[x, y] = inner_glow
                else:
                    px[x, y] = (inner_glow[0], inner_glow[1], inner_glow[2], 120)
            else:
                px[x, y] = bg

    d = ImageDraw.Draw(im)
    # Faixa sutil mais escura na base para destacar o badge ⚡1 / ⚡2
    d.rectangle([5, 30, 42, 42], fill=(10, 8, 20, 145))

    # Emblema de raio arcano na metade superior (desloca 1px para baixo quando pressionado)
    dy = 1 if state == "pressed" else 0
    bolt_pts = [
        (26, 6 + dy),
        (16, 18 + dy),
        (23, 18 + dy),
        (20, 28 + dy),
        (32, 15 + dy),
        (25, 15 + dy),
    ]
    d.polygon(bolt_pts, fill=bolt_hi if state == "pressed" else bolt_fill, outline=(14, 10, 24, 255))
    # Brilho interno no raio
    d.line([(25, 9 + dy), (19, 17 + dy)], fill=bolt_hi, width=1)
    return im


# ---------------------------------------------------------------------------
# API Principal Exportada
# ---------------------------------------------------------------------------
def gerar_ui_layout(RP: Path, preview_out: Path | None = None) -> dict:
    """
    Gera todos os ativos de Layout UI & UX Mobile de Aetheria RPG v4.0 no Resource Pack `RP`.
    Se `preview_out` for fornecido, gera também a imagem mockup 960x540.
    """
    rp_path = Path(RP)
    tex_ui_dir = rp_path / "textures" / "ui"
    ui_dir = rp_path / "ui"
    tex_ui_dir.mkdir(parents=True, exist_ok=True)
    ui_dir.mkdir(parents=True, exist_ok=True)

    # 1. Textura 9-slice 24x24 + JSON
    frame_img = _build_hud_frame_9slice()
    frame_png = tex_ui_dir / "aetheria_hud_frame.png"
    frame_img.save(frame_png, format="PNG")

    frame_json = tex_ui_dir / "aetheria_hud_frame.json"
    frame_json.write_text(
        json.dumps({"nineslice_size": 4, "base_size": [24, 24]}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # 2. RP/ui/hud_screen.json
    hud_screen_path = ui_dir / "hud_screen.json"
    hud_screen_path.write_text(
        json.dumps(_build_hud_screen_json(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # 3. 24 ícones pixel-art 16x16
    icons = _build_all_icons()
    icon_paths: list[Path] = []
    for name, im in icons.items():
        out_p = tex_ui_dir / f"{name}.png"
        im.save(out_p, format="PNG")
        icon_paths.append(out_p)

    # 3b. Botões RPG de atalho ⚡1/⚡2 (default, hover, pressed) + metadados 9-slice
    qcast_nineslice = json.dumps({"nineslice_size": 6, "base_size": [48, 48]}, indent=2, ensure_ascii=False) + "\n"
    for num, theme in ((1, "gold"), (2, "violet")):
        for state, suffix in (("default", ""), ("hover", "_hover"), ("pressed", "_pressed")):
            stem = f"aetheria_qcast{num}{suffix}"
            _build_qcast_texture(theme, state).save(tex_ui_dir / f"{stem}.png", format="PNG")
            (tex_ui_dir / f"{stem}.json").write_text(qcast_nineslice, encoding="utf-8")

    # 4. Prévia visual 960x540 (opcional)
    if preview_out is not None:
        _generate_preview(frame_img, icons, Path(preview_out))

    return {
        "frame_png": frame_png,
        "frame_json": frame_json,
        "hud_screen": hud_screen_path,
        "icons_count": len(icon_paths),
        "preview_out": Path(preview_out) if preview_out is not None else None,
    }


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    default_rp = root / "AetheriaRPG_RP"
    default_preview = Path("/home/ingrid-cavalcante/.gemini/antigravity/brain/22186f4b-468b-48e4-9ea5-f230450064e2/hud_layout_preview.png")
    res = gerar_ui_layout(default_rp, preview_out=default_preview)
    print(f"UI Layout gerado com sucesso: {res['icons_count']} ícones + 9-slice + hud_screen.json")
    print(f"Prévia salva em: {res['preview_out']}")
