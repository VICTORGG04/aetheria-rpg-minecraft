#!/usr/bin/env python3
"""Validador estrito de compatibilidade Minecraft Bedrock 1.21.90+ / iOS / Android (v4.0.0)."""
import json, re, sys, zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BP, RP = ROOT / "AetheriaRPG_BP", ROOT / "AetheriaRPG_RP"
UUID4_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")

errors = []
def err(msg): errors.append(msg)

# 1. Manifests
bp_m = json.loads((BP / "manifest.json").read_text(encoding="utf-8"))
rp_m = json.loads((RP / "manifest.json").read_text(encoding="utf-8"))
seen_uuids = set()

for label, m in [("BP", bp_m), ("RP", rp_m)]:
    if m.get("format_version") != 2:
        err(f"{label} manifest format_version != 2")
    u = m["header"]["uuid"]
    if not UUID4_RE.match(u):
        err(f"{label} header UUID não é UUIDv4 válido: {u}")
    if u in seen_uuids:
        err(f"UUID duplicado: {u}")
    seen_uuids.add(u)
    for mod in m["modules"]:
        mu = mod["uuid"]
        if not UUID4_RE.match(mu):
            err(f"{label} module UUID não é UUIDv4 válido: {mu}")
        if mu in seen_uuids:
            err(f"UUID de módulo duplicado: {mu}")
        seen_uuids.add(mu)
        if "capabilities" in mod:
            err(f"{label} module contém 'capabilities' inválido dentro de modules[]!")
        if mod["type"] == "script" and mod.get("language") != "javascript":
            err("BP script module sem language='javascript'")

if "dependencies" in rp_m:
    err("RP manifest não deve ter dependência circular para o BP")
bp_dep_uuids = [d.get("uuid") for d in bp_m.get("dependencies", []) if "uuid" in d]
if rp_m["header"]["uuid"] not in bp_dep_uuids:
    err("BP manifest não referencia o UUID do RP")

# 2. Todos os JSONs
for p in sorted(list(BP.rglob("*.json")) + list(RP.rglob("*.json"))):
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        err(f"JSON inválido em {p}: {e}")
        continue
    if p.name != "manifest.json" and "format_version" in d:
        if not isinstance(d["format_version"], str):
            err(f"format_version não é string em {p.relative_to(ROOT)}: {d['format_version']}")

# 3. Itens + Texturas + Lang
item_atlas = json.loads((RP / "textures/item_texture.json").read_text(encoding="utf-8"))["texture_data"]
pt_lang = (RP / "texts/pt_BR.lang").read_text(encoding="utf-8")

for p in sorted((BP / "items").glob("*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    comps = d["minecraft:item"]["components"]
    for bad in ("minecraft:equipable", "minecraft:defense"):
        if bad in comps:
            err(f"Componente depreciado {bad} em {p.name}")
    ic = comps.get("minecraft:icon")
    if not (isinstance(ic, dict) and "textures" in ic and "default" in ic["textures"]):
        err(f"minecraft:icon fora do padrão 1.21.40 (textures.default) em {p.name}: {ic}")
    else:
        tkey = ic["textures"]["default"]
        if tkey not in item_atlas:
            err(f"Textura '{tkey}' ausente em item_texture.json ({p.name})")
        else:
            tpath = RP / (item_atlas[tkey]["textures"] + ".png")
            if not tpath.exists():
                err(f"PNG ausente para item {p.name}: {tpath}")
    ib = comps.get("minecraft:interact_button")
    if isinstance(ib, str) and ib.startswith("action.interact.") and (ib + "=") not in pt_lang:
        err(f"Chave de botão touch '{ib}' ausente em pt_BR.lang ({p.name})")

# 4. Blocos
rp_blocks = json.loads((RP / "blocks.json").read_text(encoding="utf-8"))
terrain_atlas = json.loads((RP / "textures/terrain_texture.json").read_text(encoding="utf-8"))["texture_data"]
for p in sorted((BP / "blocks").glob("*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    bid = d["minecraft:block"]["description"]["identifier"]
    if bid not in rp_blocks:
        err(f"Bloco {bid} ausente (com namespace) em RP/blocks.json")
    short = bid.split(":")[1]
    if short not in terrain_atlas or not (RP / (terrain_atlas[short]["textures"] + ".png")).exists():
        err(f"Textura de terreno ausente para {bid}")

# 5. Receitas
for p in sorted((BP / "recipes").glob("*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    if "minecraft:recipe_furnace" in d:
        rf = d["minecraft:recipe_furnace"]
        if not isinstance(rf.get("output"), str):
            err(f"recipe_furnace output deve ser string em {p.name}")
        if "unlock" not in rf:
            err(f"recipe_furnace sem unlock em {p.name}")

# 6. Pastas de animação, player override, segurança iOS (sem BP/dimensions) e JSON UI
if (BP / "entities/player_anim.json").exists():
    err("player_anim.json não deve existir em BP/entities/")
if (BP / "dimensions").exists():
    err("BP/dimensions/ não pode existir para compatibilidade iOS App Store!")
if (RP / "animation").exists() or not (RP / "animations").exists():
    err("Pasta de animações do RP deve se chamar 'animations' (plural)")

hud_ui = RP / "ui/hud_screen.json"
if not hud_ui.exists():
    err("RP/ui/hud_screen.json ausente!")
else:
    hud_raw = hud_ui.read_text(encoding="utf-8")
    hd = json.loads(hud_raw)
    if hd.get("namespace") != "hud" or "aetheria_hud_card" not in hd:
        err("RP/ui/hud_screen.json inválido (namespace/aetheria_hud_card)")
    qbar = hd.get("aetheria_qcast_bar")
    if not isinstance(qbar, dict):
        err("RP/ui/hud_screen.json sem aetheria_qcast_bar!")
    else:
        if qbar.get("anchor_from") != "bottom_right" or qbar.get("anchor_to") != "bottom_right":
            err("aetheria_qcast_bar deve ser ancorado em bottom_right")
    if "hotbar_items" not in hud_raw:
        err("RP/ui/hud_screen.json deve usar binding hotbar_items para Quick-Cast nativo")
    if "/scriptevent" in hud_raw:
        err("RP/ui/hud_screen.json não deve conter /scriptevent (deve funcionar sem Cheats)")

for req_ui in ("textures/ui/aetheria_hud_frame.png", "textures/ui/aetheria_hud_frame.json"):
    if not (RP / req_ui).exists():
        err(f"Ativo UI ausente: RP/{req_ui}")

js_src = (BP / "scripts/main.js").read_text(encoding="utf-8")
if "runCommandAsync" in js_src:
    err("main.js não pode conter runCommandAsync (use BlockVolume/fillBlocks e Script API 2.0)")
for req_sym in ("BlockVolume", "fillBlocks", "playerHotbarSelectedSlotChange", "tickBossPowers"):
    if req_sym not in js_src:
        err(f"Símbolo obrigatório v4.0 ausente em main.js: {req_sym}")
for tex_ref in sorted(set(re.findall(r'"(textures/[a-zA-Z0-9_./-]+\.png)"', js_src))):
    if not (RP / tex_ref).exists():
        err(f"Ícone/textura referenciado no main.js não existe em RP/{tex_ref}")

# 6b. Validações v4.0: Nether spawn_rules, 4 features/feature_rules, 4 bosses 3D (24+ cubos) + animações, 19+ attachables e ícones 32x32
for mob_sr in ("cinder_demon", "magma_crawler", "soul_reaper"):
    srp = BP / f"spawn_rules/{mob_sr}.json"
    if not srp.exists():
        err(f"Spawn rule Nether ausente: BP/spawn_rules/{mob_sr}.json")
    else:
        sraw = srp.read_text(encoding="utf-8")
        if "spawns_on_surface" not in sraw or "spawns_underground" not in sraw:
            err(f"Spawn rule {mob_sr}.json deve conter spawns_on_surface e spawns_underground")

for nf in ("ash_crust", "soul_magma_crystal", "ignis_ore", "pyra_obsidian"):
    if not (BP / f"features/{nf}_feature.json").exists():
        err(f"Feature Nether ausente: BP/features/{nf}_feature.json")
    if not (BP / f"feature_rules/{nf}_rule.json").exists():
        err(f"Feature rule Nether ausente: BP/feature_rules/{nf}_rule.json")

boss_anim_path = RP / "animations/bosses.animation.json"
boss_anims = {}
if not boss_anim_path.exists():
    err("RP/animations/bosses.animation.json ausente!")
else:
    boss_anims = json.loads(boss_anim_path.read_text(encoding="utf-8")).get("animations", {})

boss_cube_counts = {}
for boss_id in ("ancient_golem", "ignis_overlord", "shadow_queen", "eclipse_archon"):
    gp = RP / f"models/entity/{boss_id}.geo.json"
    if not gp.exists():
        err(f"Geometria 3D do boss ausente: RP/models/entity/{boss_id}.geo.json")
    else:
        gd = json.loads(gp.read_text(encoding="utf-8"))
        geos = gd.get("minecraft:geometry", [])
        cubes = sum(len(b.get("cubes", [])) for g in geos for b in g.get("bones", []))
        boss_cube_counts[boss_id] = cubes
        if cubes < 24:
            err(f"Boss {boss_id} tem apenas {cubes} cubos (mínimo v4.0: 24)")
    for act in ("idle", "move", "attack"):
        akey = f"animation.aetheria.{boss_id}.{act}"
        if akey not in boss_anims:
            err(f"Animação de boss ausente em bosses.animation.json: {akey}")

attachables = list((RP / "attachables").glob("*.attachable.json")) if (RP / "attachables").exists() else []
if len(attachables) < 19:
    err(f"RP/attachables/*.attachable.json insuficientes: {len(attachables)} (mínimo v4.0: 19)")

starter_icons_32 = [
    "quick_cast_1", "quick_cast_2",
    "guerreiro_1_arma", "bruxo_1_arma", "mago_1_arma", "paladino_1_arma",
    "vampiro_1_arma", "bardo_1_arma", "arqueiro_1_arma", "assassino_1_arma",
    "class_scroll", "ability_amulet", "dimensional_compass", "runic_hammer",
    "rift_crystal", "aetheria_map", "aetheria_guide", "animator_orb",
    "celestial_blade", "ignis_greatsword", "aether_lance",
]
for sk in starter_icons_32:
    ip = RP / f"textures/items/{sk}.png"
    if not ip.exists():
        err(f"Ícone starter 32x32 ausente: RP/textures/items/{sk}.png")
    else:
        with Image.open(ip) as im:
            if im.size not in ((32, 32), (64, 64)):
                err(f"Ícone {sk}.png tem tamanho {im.size}, esperado (32, 32) ou (64, 64)")

# 6c. Validações v4.4: 4 novos machados + 5 mochilas portáteis sincronizados com HD 64x64
for v44_id in ("aco_axe", "mithril_axe", "adamantita_axe", "ignis_battleaxe",
               "backpack_leather", "backpack_iron", "backpack_gold", "backpack_diamond", "backpack_netherite"):
    if not (BP / f"items/{v44_id}.json").exists():
        err(f"Item v4.4 ausente no BP: items/{v44_id}.json")
    ip = RP / f"textures/items/{v44_id}.png"
    if not ip.exists():
        err(f"Textura v4.4 ausente no RP: textures/items/{v44_id}.png")
    else:
        with Image.open(ip) as im:
            if im.size != (64, 64):
                err(f"Textura v4.4 {v44_id}.png tem tamanho {im.size}, esperado (64, 64)")
if "backpackForm(" not in js_src:
    err("Handler backpackForm() v4.4 ausente em main.js")

# 7. Arquivos .mcpack e .mcaddon para iOS
for pack_name in ("AetheriaRPG_BP.mcpack", "AetheriaRPG_RP.mcpack"):
    zp = ROOT / pack_name
    if not zp.exists():
        err(f"Pacote ausente: {pack_name}")
    else:
        with zipfile.ZipFile(zp) as z:
            names = z.namelist()
            if "manifest.json" not in names:
                err(f"{pack_name} não tem manifest.json na raiz do ZIP!")
            if any("\\" in n for n in names):
                err(f"{pack_name} contém barras invertidas Windows!")

mcaddon = ROOT / "AetheriaRPG.mcaddon"
if not mcaddon.exists():
    err("AetheriaRPG.mcaddon ausente!")
else:
    with zipfile.ZipFile(mcaddon) as z:
        names = set(z.namelist())
        if names != {"AetheriaRPG_BP.mcpack", "AetheriaRPG_RP.mcpack"}:
            err(f"AetheriaRPG.mcaddon deve conter os dois .mcpack na raiz, encontrado: {names}")

if errors:
    print("❌ FALHAS NA VALIDAÇÃO:")
    for e in errors:
        print(" -", e)
    sys.exit(1)

n_items = len(list((BP / "items").glob("*.json")))
n_blocks = len(list((BP / "blocks").glob("*.json")))
n_ents = len(list((BP / "entities").glob("*.json")))
n_recs = len(list((BP / "recipes").glob("*.json")))
n_sr = len(list((BP / "spawn_rules").glob("*.json"))) if (BP / "spawn_rules").exists() else 0
n_att = len(attachables)
boss_summary = ", ".join(f"{k}={v}" for k, v in boss_cube_counts.items())
print(f"✅ VALIDAÇÃO v4.0.0 100% APROVADA! Itens={n_items} | Blocos={n_blocks} | Entidades={n_ents} | Receitas={n_recs} | SpawnRules={n_sr} | Attachables={n_att} | BossCubos({boss_summary}) | HUD Quick-Cast Nativo + UUIDv4 + .mcpack/.mcaddon OK!")
