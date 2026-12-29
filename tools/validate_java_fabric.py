#!/usr/bin/env python3
"""SUPER-Validador estrutural do port Java Edition (Fabric 1.21.4, Yarn 1.21.4+build.8, sem GeckoLib) — v4.4.

Inspeciona o JAR final `AetheriaRPG-4.0.0-fabric-1.21.4.jar` (ou um caminho passado
como argumento) e confere:
  - ZIP íntegro (`testzip() is None`), fabric.mod.json válido (zero GeckoLib, depends só fabric-api,
    suggests playeranimator/sodium/particle_effects/damagetint)
  - classes .class compiladas em Java 21 (classfile 65) e remapeadas para intermediary (`net/minecraft/class_*`)
  - 4 abas criativas (`weapons`, `armor`, `blocks`, `relics`) em ModItemGroups + lang pt_br/en_us
  - 100% de cobertura dos 223 itens de `port_manifest.json` (194 itens + 14 blocos + 15 spawn eggs):
    `assets/aetheria/items/<id>.json`, todos os modelos JSON referenciados e todas as texturas PNG válidas
  - Texturas Ultra-HD v4.4: 194/194 itens 64×64, 5/5 mochilas vestidas 64×64, 62/62 armaduras vestidas 256×128, 14/14 blocos 32×32
  - GUARDA FULL REAL SIZE (v4.4): todas as 29 espadas/adagas/lança/machados/martelos PNG no JAR têm bbox x_min<=4, y_min<=4, x_max>=59, y_max>=59
  - GUARDA AXE-IS-NEVER-A-SWORD (v4.4): todo item com "machado"/"axe" no ID ou pt_br (8 machados) está em
    `data/minecraft/tags/item/axes.json` (e NÃO em `swords.json`), usa `ReforgeableAxeItem` (`AxeItem`) e passa
    na silhueta geométrica de lâmina de machado (`max head width >= 2.1 * median handle width`)
  - GUARDA BACKPACKS (v4.4): 8 itens de mochila/upgrade, 5 PNGs vestíveis 64×64, `BackpackItems.class`,
    `OpenBackpackPayload.class`, `BackpackFeatureRenderer.class`, 189 receitas e `CreateSophBackpacks.zip` válido
    nas duas pastas `resourcepacks/`
  - 31 conjuntos de armaduras customizadas MC 1.21.4 (`assets/aetheria/equipment/<set>.json`),
    `CustomArmorItem` + `ArmorSetEffects` no JAR
  - 17 armas à distância: `RangedWeapons$RangedStaffItem`, `RangedWeapons$BardInstrumentItem`,
    `RangedWeapons$AetheriaBowItem` compiladas no JAR + IDs registrados
  - 28 armas corpo-a-corpo clássicas (`v4.2`/`v4.4`): `parent: "minecraft:item/handheld"` em `models/item/<id>.json`
    e `minecraft:model` direto em `items/<id>.json` (sem `display_context`)
  - Sistemas v4.2/v4.3/v4.4 compilados no JAR: `ReforgeSystem`, `SkillTree` (24 nós), `RpgSkill` (24 magias / 8 ultimates),
    `SkillTreeScreen`, `HitDamageOverlay`, payloads v4.3/v4.4, 4 `compat/*.class`, e `aetheria_skills.json` (12 animações)
  - 15 entidades + 15 modelos 3D + 15 atlas box-UV PNG válidos no JAR + 4 bosses (36/37/34/36 cubos)
  - HUD Resize: `AetheriaHudOverlay` compilado + `HUD_SCALE = 0.8f`, `HUD_OFFSET_X = 2.0f`, `HUD_OFFSET_Y = 2.0f`
  - Loot tables de entidades: ZERO `survives_explosion` em `data/aetheria/loot_table/entities/*.json`
  - 14 blocos, 12 modelos `*_3d.json` ativos com `display_context` (relíquias + armas à distância T1), 189 receitas, 2 dimensões (`aether` 256 / `void_realm` 128), 10+10 features
"""
import io, json, re, struct, sys, zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
JAR = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "AetheriaRPG-4.0.0-fabric-1.21.4.jar"
SRC_MODELS = ROOT / "java-fabric/src/main/java/com/aetheria/client/render/model"
SRC_HUD = ROOT / "java-fabric/src/main/java/com/aetheria/client/hud/AetheriaHudOverlay.java"
SRC_ITEM_GROUPS = ROOT / "java-fabric/src/main/java/com/aetheria/registry/ModItemGroups.java"
SRC_MOD_ITEMS = ROOT / "java-fabric/src/main/java/com/aetheria/registry/ModItems.java"
RESOURCEPACK_PATHS = (
    Path.home() / ".minecraft/instances/AETHERIA_RPG/resourcepacks/CreateSophBackpacks.zip",
    Path.home() / ".minecraft/resourcepacks/CreateSophBackpacks.zip",
)

ENTITIES = [
    "ancient_golem", "ignis_overlord", "shadow_queen", "eclipse_archon",
    "goblin_scout", "shadow_skeleton", "crystal_golem", "cinder_demon", "magma_crawler",
    "soul_reaper", "aether_valkyrie", "void_wraith", "npc_elder", "npc_merchant", "npc_trainer",
]
MODELS = [
    "AncientGolem", "IgnisOverlord", "ShadowQueen", "EclipseArchon", "GoblinScout",
    "ShadowSkeleton", "CrystalGolem", "CinderDemon", "MagmaCrawler", "SoulReaper",
    "AetherValkyrie", "VoidWraith", "NpcElder", "NpcMerchant", "NpcTrainer",
]
BOSS_CUBES = {"AncientGolem": 36, "IgnisOverlord": 37, "ShadowQueen": 34, "EclipseArchon": 36}
CREATIVE_TABS = ("weapons", "armor", "blocks", "relics")
ARMOR_SETS = [
    "aco", "mithril", "runica", "adamantita", "aether_wings", "abismo", "manto_sombrio",
    "guerreiro_1", "guerreiro_2", "guerreiro_3",
    "bruxo_1", "bruxo_2", "bruxo_3",
    "mago_1", "mago_2", "mago_3",
    "paladino_1", "paladino_2", "paladino_3",
    "vampiro_1", "vampiro_2", "vampiro_3",
    "bardo_1", "bardo_2", "bardo_3",
    "arqueiro_1", "arqueiro_2", "arqueiro_3",
    "assassino_1", "assassino_2", "assassino_3",
]
RANGED_WEAPON_IDS = [
    "varinha_simples", "mage_staff", "cajado_sombrio",
    "mago_1_arma", "mago_2_arma", "mago_3_arma",
    "bruxo_1_arma", "bruxo_2_arma", "bruxo_3_arma",
    "lira_do_bardo", "bardo_1_arma", "bardo_2_arma", "bardo_3_arma",
    "twilight_bow", "arqueiro_1_arma", "arqueiro_2_arma", "arqueiro_3_arma",
]
AXE_WEAPON_IDS = [
    "guerreiro_1_arma", "guerreiro_2_arma", "guerreiro_3_arma",
    "machado_do_guerreiro", "aco_axe", "mithril_axe", "adamantita_axe", "ignis_battleaxe",
]
AXE_WEAPON_SET = set(AXE_WEAPON_IDS)
MELEE_WEAPON_IDS = [
    "aco_sword", "mithril_sword", "adamantita_sword", "ignis_greatsword",
    "celestial_blade", "aether_lance", "runeblade", "lamina_do_abismo",
    "machado_do_guerreiro", "aco_axe", "mithril_axe", "adamantita_axe", "ignis_battleaxe",
    "martelo_do_paladino", "adaga_do_assassino", "punhal_carmesim",
    "guerreiro_1_arma", "guerreiro_2_arma", "guerreiro_3_arma",
    "paladino_1_arma", "paladino_2_arma", "paladino_3_arma",
    "assassino_1_arma", "assassino_2_arma", "assassino_3_arma",
    "vampiro_1_arma", "vampiro_2_arma", "vampiro_3_arma",
]
MELEE_WEAPON_SET = set(MELEE_WEAPON_IDS)
FULL_SIZE_WEAPON_IDS_29 = MELEE_WEAPON_IDS + ["runic_hammer"]
BACKPACK_TIERS = ("leather", "iron", "gold", "diamond", "netherite")
BACKPACK_ITEM_IDS = [
    "backpack_leather", "backpack_iron", "backpack_gold", "backpack_diamond", "backpack_netherite",
    "backpack_magnet_upgrade", "backpack_feeding_upgrade", "backpack_crafting_upgrade",
]
REQUIRED_CLASSES = [
    "com/aetheria/AetheriaMod.class",
    "com/aetheria/client/AetheriaClient.class",
    "com/aetheria/client/hud/AetheriaHudOverlay.class",
    "com/aetheria/client/hud/HitDamageOverlay.class",
    "com/aetheria/client/keybind/ModKeybindings.class",
    "com/aetheria/client/screen/RpgMenuScreen.class",
    "com/aetheria/client/screen/SkillTreeScreen.class",
    "com/aetheria/client/compat/PlayerAnimatorCompat.class",
    "com/aetheria/client/compat/DamageTintCompat.class",
    "com/aetheria/client/compat/SodiumCompat.class",
    "com/aetheria/client/compat/ParticleEffectsCompat.class",
    "com/aetheria/client/render/ModEntityRenderers.class",
    "com/aetheria/client/render/AetheriaMobRenderer.class",
    "com/aetheria/client/render/AetheriaEntityRenderState.class",
    "com/aetheria/client/render/BackpackFeatureRenderer.class",
    "com/aetheria/entity/ModEntities.class",
    "com/aetheria/entity/AetheriaBossEntity.class",
    "com/aetheria/entity/AetheriaNpcEntity.class",
    "com/aetheria/registry/ModBlocks.class",
    "com/aetheria/registry/ModItems.class",
    "com/aetheria/registry/ModItems$ReforgeableAxeItem.class",
    "com/aetheria/registry/BackpackItems.class",
    "com/aetheria/registry/ModItemGroups.class",
    "com/aetheria/registry/CustomArmorItem.class",
    "com/aetheria/registry/RangedWeapons.class",
    "com/aetheria/registry/RangedWeapons$RangedStaffItem.class",
    "com/aetheria/registry/RangedWeapons$BardInstrumentItem.class",
    "com/aetheria/registry/RangedWeapons$AetheriaBowItem.class",
    "com/aetheria/rpg/ArmorSetEffects.class",
    "com/aetheria/rpg/ReforgeSystem.class",
    "com/aetheria/rpg/RpgSkill.class",
    "com/aetheria/rpg/SkillTree.class",
    "com/aetheria/rpg/SkillTree$Branch.class",
    "com/aetheria/rpg/SkillTree$Node.class",
    "com/aetheria/rpg/RpgEvents.class",
    "com/aetheria/network/ModNetworking.class",
    "com/aetheria/network/EquipSkillPayload.class",
    "com/aetheria/network/SkillTreeActionPayload.class",
    "com/aetheria/network/PlayPlayerAnimPayload.class",
    "com/aetheria/network/HitDamagePayload.class",
    "com/aetheria/network/OpenBackpackPayload.class",
    "com/aetheria/world/ModWorldGen.class",
    "com/aetheria/world/DimensionArchitect.class",
    "com/aetheria/command/ModCommands.class",
]
EXPECTED_SUGGESTS = ("playeranimator", "sodium", "particle_effects", "damagetint")
SKILL_TREE_NODES_24 = [
    "sharp_blade", "crit_chance", "devastating_blow", "battle_frenzy", "bloodlust", "class_ultimate",
    "astral_reservoir", "ethereal_meditation", "mystic_power", "runic_haste", "arcane_economy", "cosmic_resonance",
    "titan_blood", "adamant_skin", "elemental_shield", "vital_regen", "runic_thorns", "phoenix_aegis",
    "wind_steps", "shadow_reflex", "master_hunter", "explorer_fortune", "runesmith_blessing", "realm_sovereign",
]
RPG_SKILLS_24 = [
    f"{cls}_{tier}"
    for cls in ("guerreiro", "bruxo", "mago", "paladino", "vampiro", "bardo", "arqueiro", "assassino")
    for tier in (1, 2, 3)
]
PLAYER_ANIMS_12 = [
    "whirlwind_slash", "seismic_slam", "arcane_cast", "dark_invocation",
    "holy_blessing", "crimson_lunge", "bard_symphony", "archer_volley",
    "shadow_strike", "wand_flick", "forge_strike", "ultimate_ascension",
]
ENTITY_CLASSES = [
    "AncientGolemEntity", "IgnisOverlordEntity", "ShadowQueenEntity", "EclipseArchonEntity",
    "GoblinScoutEntity", "ShadowSkeletonEntity", "CrystalGolemEntity", "CinderDemonEntity",
    "MagmaCrawlerEntity", "SoulReaperEntity", "AetherValkyrieEntity", "VoidWraithEntity",
]
DIM_HEIGHTS = {
    "data/aetheria/dimension_type/aether.json": (256, 256, 0),
    "data/aetheria/dimension_type/void_realm.json": (128, 128, 0),
}

errors = []
def err(msg):
    errors.append(msg)

def read_png_dims(data: bytes):
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])

def measure_weapon_png_metrics(png_bytes: bytes):
    """Mede bbox opaco + largura mediana do cabo vs largura máxima da cabeça do machado no PNG 64x64."""
    im = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    px = im.load()
    w, h = im.size
    xs, ys = [], []
    handle_slices = {}
    head_slices = {}
    for y in range(h):
        for x in range(w):
            if px[x, y][3] > 0:
                xs.append(x)
                ys.append(y)
                u = x + (h - 1 - y)
                v = x + y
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
    return bbox, handle_w, head_w, ratio

if not JAR.is_file():
    print(f"❌ JAR não encontrado: {JAR}")
    sys.exit(1)

zf = zipfile.ZipFile(JAR)
bad = zf.testzip()
if bad is not None:
    err(f"Entrada corrompida no JAR: {bad}")
names = set(zf.namelist())
A, D = "assets/aetheria/", "data/aetheria/"

# 1. fabric.mod.json
fmj = {}
if "fabric.mod.json" not in names:
    err("fabric.mod.json ausente no JAR")
else:
    raw = zf.read("fabric.mod.json").decode("utf-8")
    fmj = json.loads(raw)
    if "geckolib" in raw.lower():
        err("fabric.mod.json ainda menciona geckolib")
    if fmj.get("id") != "aetheria":
        err(f"fabric.mod.json id != aetheria: {fmj.get('id')}")
    if fmj.get("version") != "4.0.0":
        err(f"fabric.mod.json version não expandida para 4.0.0: {fmj.get('version')}")
    deps = fmj.get("depends", {})
    if set(deps) - {"fabricloader", "minecraft", "java", "fabric-api"}:
        err(f"Dependências extras em fabric.mod.json: {sorted(deps)}")
    if "fabric-api" not in deps or not str(deps.get("minecraft", "")).endswith("1.21.4"):
        err(f"depends inválido (precisa fabric-api + minecraft ~1.21.4): {deps}")
    suggests = fmj.get("suggests", {})
    for smod in EXPECTED_SUGGESTS:
        if smod not in suggests:
            err(f"fabric.mod.json suggests sem '{smod}': {suggests}")
    ep = fmj.get("entrypoints", {})
    for kind, cls in (("main", "com.aetheria.AetheriaMod"), ("client", "com.aetheria.client.AetheriaClient")):
        if cls not in ep.get(kind, []):
            err(f"Entrypoint {kind} sem {cls}")
        if cls.replace(".", "/") + ".class" not in names:
            err(f"Classe do entrypoint {kind} ausente no JAR: {cls}")
    icon = fmj.get("icon")
    if icon and icon not in names:
        err(f"Ícone do mod ausente: {icon}")
if any("geckolib" in n.lower() for n in names):
    err("JAR contém arquivos do GeckoLib")

# 2. Classes compiladas e remapeadas (intermediary, Java 21)
classes = sorted(n for n in names if n.endswith(".class"))
for rc in REQUIRED_CLASSES:
    if rc not in names:
        err(f"Classe obrigatória ausente: {rc}")
for ec in ENTITY_CLASSES:
    if f"com/aetheria/entity/{ec}.class" not in names:
        err(f"Classe de entidade ausente: {ec}")
for m in MODELS:
    if f"com/aetheria/client/render/model/{m}Model.class" not in names:
        err(f"Classe de modelo 3D ausente: {m}Model")

intermediary_hits, yarn_hits = 0, []
YARN_MARKERS = (b"net/minecraft/util/Identifier", b"net/minecraft/item/Item;", b"net/minecraft/registry/Registries")
for c in classes:
    b = zf.read(c)
    if b[:4] != b"\xca\xfe\xba\xbe":
        err(f"Classe inválida (magic): {c}")
        continue
    major = int.from_bytes(b[6:8], "big")
    if major != 65:
        err(f"{c} compilado para classfile {major} (esperado 65 = Java 21)")
    if b"net/minecraft/class_" in b:
        intermediary_hits += 1
    if any(mk in b for mk in YARN_MARKERS):
        yarn_hits.append(c)
if intermediary_hits < 45:
    err(f"Poucas classes remapeadas para intermediary: {intermediary_hits}")
if yarn_hits:
    err(f"Classes com nomes Yarn não remapeados ({len(yarn_hits)}): {yarn_hits[:5]}")

me = "com/aetheria/entity/ModEntities.class"
if me in names:
    meb = zf.read(me)
    for e in ENTITIES:
        if e.encode() not in meb:
            err(f"ID de entidade '{e}' não registrado em ModEntities")

# 2b. v4.3: 24 nós em SkillTree$Node.class e 24 habilidades em RpgSkill.class
skill_tree_nodes_ok = 0
st_node_cls = "com/aetheria/rpg/SkillTree$Node.class"
if st_node_cls in names:
    st_bytes = zf.read(st_node_cls)
    for nid in SKILL_TREE_NODES_24:
        if nid.encode() in st_bytes:
            skill_tree_nodes_ok += 1
        else:
            err(f"Nó '{nid}' da Árvore de Talentos ausente em SkillTree$Node.class")

rpg_skills_ok = 0
rs_cls = "com/aetheria/rpg/RpgSkill.class"
if rs_cls in names:
    rs_bytes = zf.read(rs_cls)
    for sid in RPG_SKILLS_24:
        if sid.encode() in rs_bytes:
            rpg_skills_ok += 1
        else:
            err(f"Habilidade '{sid}' ausente em RpgSkill.class")

# 3. 17 armas à distância registradas em ModItems (5 avulsas + 4 classes x 3 tiers via factories)
STANDALONE_RANGED_IDS = ("varinha_simples", "mage_staff", "cajado_sombrio", "lira_do_bardo", "twilight_bow")
RANGED_FACTORIES = ("createClassStaff", "createClassBard", "createClassBow", "mago", "bruxo", "bardo", "arqueiro")
mi = "com/aetheria/registry/ModItems.class"
if mi in names:
    mib = zf.read(mi)
    for rw in STANDALONE_RANGED_IDS:
        if rw.encode() not in mib:
            err(f"Arma à distância avulsa '{rw}' ausente em ModItems.class")
    for tok in RANGED_FACTORIES:
        if tok.encode() not in mib:
            err(f"Factory/classe de arma à distância '{tok}' ausente em ModItems.class")
for rw in RANGED_WEAPON_IDS:
    if A + f"items/{rw}.json" not in names:
        err(f"Item definition ausente para arma à distância '{rw}'")

# 4. 4 Abas Criativas (ModItemGroups)
mig_cls = "com/aetheria/registry/ModItemGroups.class"
if mig_cls in names:
    migb = zf.read(mig_cls)
    for tab in CREATIVE_TABS:
        if tab.encode() not in migb or f"itemGroup.aetheria.{tab}".encode() not in migb:
            err(f"Aba criativa '{tab}' ausente em ModItemGroups.class")
if SRC_ITEM_GROUPS.is_file():
    mig_src = SRC_ITEM_GROUPS.read_text(encoding="utf-8")
    for tab in CREATIVE_TABS:
        if f'AetheriaMod.id("{tab}")' not in mig_src:
            err(f"Aba criativa '{tab}' ausente em ModItemGroups.java")
else:
    err(f"Fonte ausente: {SRC_ITEM_GROUPS}")

# 5. Bosses 34–37 cubos (fonte gerada dos EntityModel)
for m, exp in BOSS_CUBES.items():
    p = SRC_MODELS / f"{m}Model.java"
    n = p.read_text(encoding="utf-8").count(".cuboid(") if p.is_file() else 0
    if n != exp or not (34 <= n <= 37):
        err(f"Boss {m}Model com {n} cubos (esperado {exp}, faixa 34–37)")

# 6. HUD Resize (fonte + classe compilada)
if not SRC_HUD.is_file():
    err(f"Fonte ausente: {SRC_HUD}")
else:
    hud_src = SRC_HUD.read_text(encoding="utf-8")
    for pat, label in (
        (r"\bHUD_SCALE\s*=\s*0\.8f\b", "HUD_SCALE = 0.8f"),
        (r"\bHUD_OFFSET_X\s*=\s*2\.0f\b", "HUD_OFFSET_X = 2.0f"),
        (r"\bHUD_OFFSET_Y\s*=\s*2\.0f\b", "HUD_OFFSET_Y = 2.0f"),
    ):
        if not re.search(pat, hud_src):
            err(f"AetheriaHudOverlay.java não contém '{label}'")

# 7. JSONs válidos
jsons = {}
for n in sorted(names):
    if n.endswith(".json") or n.endswith(".mcmeta"):
        try:
            jsons[n] = json.loads(zf.read(n).decode("utf-8"))
        except Exception as e:
            err(f"JSON inválido: {n}: {e}")

def files(prefix, suffix=".json"):
    return sorted(n for n in names if n.startswith(prefix) and n.endswith(suffix) and n != prefix)

# 8. Blocos
blockstates = files(A + "blockstates/")
block_ids = [Path(n).stem for n in blockstates]
if len(blockstates) != 14:
    err(f"Blockstates: {len(blockstates)} (esperado 14)")
for b in block_ids:
    for need in (A + f"models/block/{b}.json", A + f"items/{b}.json", D + f"loot_table/blocks/{b}.json"):
        if need not in names:
            err(f"Bloco {b}: falta {need}")

# 9. Cobertura 100% dos 223 itens de port_manifest.json (items/*.json -> models -> PNGs)
pm_path = A + "port_manifest.json"
if pm_path not in jsons:
    err("assets/aetheria/port_manifest.json ausente no JAR")
    manifest_223 = []
else:
    pm = jsons[pm_path]
    manifest_223 = sorted(set(pm.get("items", [])) | set(pm.get("blocks", [])) | set(pm.get("spawn_eggs", [])))
    if len(manifest_223) != 223:
        err(f"port_manifest.json união items+blocks+spawn_eggs = {len(manifest_223)} (esperado 223)")

items = files(A + "items/")
item_ids = [Path(n).stem for n in items]
eggs = [i for i in item_ids if i.endswith("_spawn_egg")]
if len(items) != 223:
    err(f"items/*.json: {len(items)} (esperado 223)")
if len(eggs) != 15 or sorted(eggs) != sorted(f"{e}_spawn_egg" for e in ENTITIES):
    err(f"Spawn eggs: {len(eggs)} (esperado 15, um por entidade)")

def collect_model_refs(node, out):
    if isinstance(node, dict):
        m = node.get("model")
        if isinstance(m, str):
            out.append(m)
        elif isinstance(m, dict):
            collect_model_refs(m, out)
        for k, v in node.items():
            if k != "model":
                collect_model_refs(v, out)
    elif isinstance(node, list):
        for v in node:
            collect_model_refs(v, out)

def verify_model_chain(model_ref: str, owner: str, seen=None):
    if seen is None:
        seen = set()
    if model_ref in seen or not model_ref.startswith("aetheria:"):
        return
    seen.add(model_ref)
    rel = model_ref.split(":", 1)[1]
    mp = A + f"models/{rel}.json"
    if mp not in jsons:
        err(f"Item '{owner}' referencia modelo ausente: {mp}")
        return
    md = jsons[mp]
    if not isinstance(md, dict):
        err(f"Modelo inválido {mp}")
        return
    parent = md.get("parent")
    if isinstance(parent, str) and parent.startswith("aetheria:"):
        verify_model_chain(parent, owner, seen)
    textures = md.get("textures") or {}
    if isinstance(textures, dict):
        for tex in textures.values():
            if isinstance(tex, str) and tex.startswith("aetheria:"):
                tp = A + "textures/" + tex.split(":", 1)[1] + ".png"
                if tp not in names:
                    err(f"Textura ausente {tp} (item '{owner}', modelo {mp})")
                elif read_png_dims(zf.read(tp)) is None:
                    err(f"Textura PNG corrompida {tp} (item '{owner}')")

verified_manifest_items = 0
for iid in manifest_223:
    idef = A + f"items/{iid}.json"
    if idef not in jsons:
        err(f"Item de port_manifest.json sem items/{iid}.json")
        continue
    mrefs = []
    collect_model_refs(jsons[idef], mrefs)
    if not mrefs:
        err(f"Item '{iid}' sem referência de modelo em {idef}")
        continue
    for mref in mrefs:
        verify_model_chain(mref, iid)
    verified_manifest_items += 1

models_3d = files(A + "models/item/", "_3d.json")
if len(models_3d) != 19:
    err(f"Modelos *_3d.json: {len(models_3d)} (esperado 19)")
active_3d = 0
for m3 in models_3d:
    iid = Path(m3).stem[:-3]
    idef = A + f"items/{iid}.json"
    if not jsons.get(m3, {}).get("elements"):
        err(f"Modelo 3D {m3} sem elements")
    if iid in MELEE_WEAPON_SET:
        continue
    if idef not in names or "display_context" not in zf.read(idef).decode("utf-8"):
        err(f"Item 3D não-melee {iid} sem items/{iid}.json com display_context")
    else:
        active_3d += 1
if active_3d != 12:
    err(f"Itens 3D com display_context ativos: {active_3d} (esperado 12: 8 relíquias + 4 armas à distância T1)")

# 9b. v4.2/v4.4: Todas as 28 armas corpo-a-corpo em estilo clássico minecraft:item/handheld + minecraft:model direto
melee_ok = 0
for wid in MELEE_WEAPON_IDS:
    mpath = A + f"models/item/{wid}.json"
    ipath = A + f"items/{wid}.json"
    ok_w = True
    md = jsons.get(mpath)
    if not isinstance(md, dict) or md.get("parent") != "minecraft:item/handheld":
        err(f"Arma melee '{wid}': {mpath} sem parent='minecraft:item/handheld'")
        ok_w = False
    elif (md.get("textures") or {}).get("layer0") != f"aetheria:item/{wid}":
        err(f"Arma melee '{wid}': {mpath} sem layer0='aetheria:item/{wid}'")
        ok_w = False
    id_json = jsons.get(ipath)
    mobj = id_json.get("model") if isinstance(id_json, dict) else None
    if not (
        isinstance(mobj, dict)
        and mobj.get("type") == "minecraft:model"
        and mobj.get("model") == f"aetheria:item/{wid}"
    ):
        err(f"Arma melee '{wid}': {ipath} não usa minecraft:model direto para aetheria:item/{wid}")
        ok_w = False
    if ok_w:
        melee_ok += 1

# 9c. v4.4 GUARDA FULL REAL SIZE: Todas as 29 espadas/adagas/lança/machados/martelos com bbox vanilla (<=4, <=4, >=59, >=59)
full_size_ok = 0
for wid in FULL_SIZE_WEAPON_IDS_29:
    tpath = A + f"textures/item/{wid}.png"
    if tpath not in names:
        err(f"FULL-SIZE GUARD: textura ausente {tpath}")
        continue
    bbox, _hw, _hdw, _ratio = measure_weapon_png_metrics(zf.read(tpath))
    x0, y0, x1, y1 = bbox
    if x0 <= 4 and y0 <= 4 and x1 >= 59 and y1 >= 59:
        full_size_ok += 1
    else:
        err(f"FULL-SIZE GUARD REGRESSÃO em '{wid}': bbox=({x0},{y0},{x1},{y1}) (esperado x_min<=4, y_min<=4, x_max>=59, y_max>=59)")

# 9d. v4.4 GUARDA AXE-IS-NEVER-A-SWORD: Todo item com "machado"/"axe" no ID ou pt_br.json é AxeItem real, em axes.json (nunca swords.json) e tem silhueta geométrica >= 2.1x
pt_br_for_axes = jsons.get(A + "lang/pt_br.json", {})
discovered_axes = set()
for iid in item_ids:
    pt_name = str(pt_br_for_axes.get(f"item.aetheria.{iid}", ""))
    if ("machado" in iid.lower() or "axe" in iid.lower()
            or "machado" in pt_name.lower() or "axe" in pt_name.lower()):
        discovered_axes.add(iid)
if discovered_axes != AXE_WEAPON_SET:
    err(f"AXE GUARD: conjunto descoberto {sorted(discovered_axes)} != esperado {sorted(AXE_WEAPON_SET)}")

axes_tag_path = "data/minecraft/tags/item/axes.json"
swords_tag_path = "data/minecraft/tags/item/swords.json"
axes_tag_vals = set((jsons.get(axes_tag_path) or {}).get("values") or [])
swords_tag_vals = set((jsons.get(swords_tag_path) or {}).get("values") or [])
if axes_tag_path not in jsons:
    err(f"AXE GUARD: tag ausente {axes_tag_path}")
if swords_tag_path not in jsons:
    err(f"AXE GUARD: tag ausente {swords_tag_path}")

mod_items_src = SRC_MOD_ITEMS.read_text(encoding="utf-8") if SRC_MOD_ITEMS.is_file() else ""
if not mod_items_src:
    err(f"AXE GUARD: fonte ausente {SRC_MOD_ITEMS}")
else:
    if "class ReforgeableAxeItem extends AxeItem" not in mod_items_src:
        err("AXE GUARD: ModItems.java sem 'class ReforgeableAxeItem extends AxeItem'")
    if "new ReforgeableAxeItem(" not in mod_items_src:
        err("AXE GUARD: ModItems.java não instancia ReforgeableAxeItem em registerAxe")
    for aid in ("machado_do_guerreiro", "aco_axe", "mithril_axe", "adamantita_axe", "ignis_battleaxe"):
        if f'registerAxe("{aid}"' not in mod_items_src:
            err(f"AXE GUARD: '{aid}' não está registrado via registerAxe() em ModItems.java")
        if f'registerSword("{aid}"' in mod_items_src:
            err(f"AXE GUARD: '{aid}' NÃO pode usar registerSword() em ModItems.java")
    if 'if ("guerreiro".equals(slug))' not in mod_items_src or 'registerAxe(prefix + "arma"' not in mod_items_src:
        err("AXE GUARD: guerreiro_{1,2,3}_arma não estão registrados via registerAxe() em ModItems.java")

axes_guard_ok = 0
min_axe_ratio = 999.0
for aid in sorted(discovered_axes | AXE_WEAPON_SET):
    fq = f"aetheria:{aid}"
    ok_a = True
    if fq not in axes_tag_vals:
        err(f"AXE GUARD: '{fq}' ausente em {axes_tag_path}")
        ok_a = False
    if fq in swords_tag_vals:
        err(f"AXE GUARD: '{fq}' encontrado indevidamente em {swords_tag_path}")
        ok_a = False
    tpath = A + f"textures/item/{aid}.png"
    if tpath not in names:
        err(f"AXE GUARD: textura ausente {tpath}")
        ok_a = False
    else:
        _bbox, handle_w, head_w, ratio = measure_weapon_png_metrics(zf.read(tpath))
        min_axe_ratio = min(min_axe_ratio, ratio)
        if ratio < 2.1:
            err(f"AXE GUARD SILHUETA REGRESSÃO em '{aid}': head={head_w}px / handle={handle_w}px = {ratio:.2f}x (mínimo 2.10x)")
            ok_a = False
    if ok_a:
        axes_guard_ok += 1

# 9e. v4.4 GUARDA SOPHISTICATED BACKPACKS: 8 itens + 5 texturas vestidas 64x64 + classes + CreateSophBackpacks.zip nas 2 pastas resourcepacks/
backpacks_items_ok = 0
for bpid in BACKPACK_ITEM_IDS:
    if A + f"items/{bpid}.json" not in jsons or A + f"textures/item/{bpid}.png" not in names:
        err(f"BACKPACK GUARD: item ou textura ausente para '{bpid}'")
    else:
        backpacks_items_ok += 1

bp_entity_png_ok = 0
for tier in BACKPACK_TIERS:
    epath = A + f"textures/entity/backpack/{tier}.png"
    if epath not in names:
        err(f"BACKPACK GUARD: textura vestida 3D ausente {epath}")
    else:
        dims = read_png_dims(zf.read(epath))
        if dims != (64, 64):
            err(f"BACKPACK GUARD: {epath} com dimensões {dims} (esperado 64x64)")
        else:
            bp_entity_png_ok += 1

rp_zip_ok = 0
for rp_path in RESOURCEPACK_PATHS:
    if not rp_path.is_file():
        err(f"BACKPACK GUARD: resource pack ausente em {rp_path}")
    else:
        try:
            with zipfile.ZipFile(rp_path) as rzf:
                bad_rp = rzf.testzip()
                if bad_rp is not None:
                    err(f"BACKPACK GUARD: CreateSophBackpacks.zip corrompido em {rp_path} ({bad_rp})")
                else:
                    rp_zip_ok += 1
        except Exception as exc:
            err(f"BACKPACK GUARD: falha ao abrir {rp_path}: {exc}")

# 10. 31 Conjuntos de Armadura Customizados MC 1.21.4 (equipment JSON + 62 PNGs Ultra-HD 256x128)
equip_jsons = files(A + "equipment/")
if len(equip_jsons) != 31:
    err(f"assets/aetheria/equipment/*.json: {len(equip_jsons)} (esperado 31)")
armor_png_ok = 0
for aset in ARMOR_SETS:
    epath = A + f"equipment/{aset}.json"
    if epath not in jsons:
        err(f"Equipment JSON ausente: {epath}")
        continue
    ed = jsons[epath]
    layers = ed.get("layers", {}) if isinstance(ed, dict) else {}
    for layer_key in ("humanoid", "humanoid_leggings"):
        entries = layers.get(layer_key)
        if not isinstance(entries, list) or not entries:
            err(f"{epath}: camada '{layer_key}' ausente ou vazia")
            continue
        tex_ref = entries[0].get("texture") if isinstance(entries[0], dict) else None
        if tex_ref != f"aetheria:{aset}":
            err(f"{epath}: camada '{layer_key}' texture={tex_ref} (esperado aetheria:{aset})")
        tpath = A + f"textures/entity/equipment/{layer_key}/{aset}.png"
        if tpath not in names:
            err(f"Textura de armadura ausente: {tpath}")
        else:
            dims = read_png_dims(zf.read(tpath))
            if dims != (256, 128):
                err(f"Textura de armadura {tpath} com dimensões {dims} (esperado 256x128 Ultra-HD)")
            else:
                armor_png_ok += 1

# 10b. v4.4 Ultra-HD: 194/194 itens (64x64) e 14/14 blocos (32x32)
item_pngs = sorted(
    n for n in names
    if n.startswith(A + "textures/item/") and n.endswith(".png") and n.count("/") == 4
)
item_png_hd_ok = 0
if len(item_pngs) != 194:
    err(f"Texturas de itens em textures/item/*.png: {len(item_pngs)} (esperado 194)")
for ipng in item_pngs:
    dims = read_png_dims(zf.read(ipng))
    if dims != (64, 64):
        err(f"Textura de item {ipng} com dimensões {dims} (esperado 64x64 Ultra-HD)")
    else:
        item_png_hd_ok += 1

block_pngs = files(A + "textures/block/", ".png")
block_png_hd_ok = 0
if len(block_pngs) != 14:
    err(f"Texturas de blocos em textures/block/*.png: {len(block_pngs)} (esperado 14)")
for bpng in block_pngs:
    dims = read_png_dims(zf.read(bpng))
    if dims != (32, 32):
        err(f"Textura de bloco {bpng} com dimensões {dims} (esperado 32x32 HD)")
    else:
        block_png_hd_ok += 1

# 10c. v4.3 PlayerAnimator: assets/aetheria/player_animations/aetheria_skills.json (12 animações)
pa_path = A + "player_animations/aetheria_skills.json"
pa_anims_ok = 0
if pa_path not in jsons:
    err(f"Arquivo de animações PlayerAnimator ausente: {pa_path}")
else:
    pa_data = jsons[pa_path]
    anims = pa_data.get("animations", {}) if isinstance(pa_data, dict) else {}
    if len(anims) != 12:
        err(f"{pa_path}: {len(anims)} animações (esperado 12)")
    for anim_id in PLAYER_ANIMS_12:
        if anim_id in anims:
            pa_anims_ok += 1
        else:
            err(f"{pa_path}: animação obrigatória ausente '{anim_id}'")

# 11. Texturas referenciadas pelos modelos + 15 atlas box-UV das entidades
for n, d in jsons.items():
    if not (n.startswith(A + "models/") and isinstance(d, dict)):
        continue
    for tex in (d.get("textures") or {}).values():
        if isinstance(tex, str) and tex.startswith("aetheria:"):
            tp = A + "textures/" + tex.split(":", 1)[1] + ".png"
            if tp not in names:
                err(f"Textura ausente {tp} (referenciada em {n})")
entity_atlas_dims = {}
for e in ENTITIES:
    epng = A + f"textures/entity/{e}.png"
    if epng not in names:
        err(f"Textura de entidade ausente: {e}.png")
    else:
        dims = read_png_dims(zf.read(epng))
        if dims is None:
            err(f"Textura de entidade corrompida: {epng}")
        else:
            w, h = dims
            if w < 64 or h < 64 or (w & (w - 1)) != 0 or (h & (h - 1)) != 0:
                err(f"Atlas box-UV inválido para {e}: {w}x{h} (esperado potência de 2 >= 64)")
            entity_atlas_dims[e] = f"{w}x{h}"

# 12. Loot tables de entidades: ZERO survives_explosion
ent_loots = files(D + "loot_table/entities/")
if len(ent_loots) < 8:
    err(f"Loot tables de entidades insuficientes: {len(ent_loots)} (esperado >= 8)")
ent_survives_hits = 0
for el in ent_loots:
    raw_el = zf.read(el).decode("utf-8")
    if "survives_explosion" in raw_el:
        ent_survives_hits += 1
        err(f"Loot table de entidade {el} ainda contém survives_explosion")

# 13. Lang (pt_br / en_us paridade + itens + entidades + 4 abas criativas)
lang = {}
for code in ("pt_br", "en_us"):
    lang[code] = jsons.get(A + f"lang/{code}.json", {})
    if not lang[code]:
        err(f"lang/{code}.json ausente ou vazio")
if set(lang.get("pt_br", {})) != set(lang.get("en_us", {})):
    err("pt_br.json e en_us.json sem paridade de chaves")
for tab in CREATIVE_TABS:
    key = f"itemGroup.aetheria.{tab}"
    for code in ("pt_br", "en_us"):
        if key not in lang.get(code, {}):
            err(f"Tradução de aba criativa ausente em {code}: {key}")
for i in item_ids:
    if i not in block_ids and f"item.aetheria.{i}" not in lang.get("pt_br", {}):
        err(f"Tradução ausente: item.aetheria.{i}")
for e in ENTITIES:
    if f"entity.aetheria.{e}" not in lang.get("pt_br", {}):
        err(f"Tradução ausente: entity.aetheria.{e}")

# 14. Receitas, dimensões e worldgen
recipes = files(D + "recipe/")
if len(recipes) != 189:
    err(f"Receitas: {len(recipes)} (esperado 189)")
dims = files(D + "dimension/")
dtypes = files(D + "dimension_type/")
if len(dims) != 2 or len(dtypes) != 2:
    err(f"Dimensões: {len(dims)} dimension / {len(dtypes)} dimension_type (esperado 2/2)")
for dt in dtypes:
    d = jsons.get(dt, {})
    exp = DIM_HEIGHTS.get(dt, (128, 128, 0))
    got = (d.get("height"), d.get("logical_height"), d.get("min_y"))
    if got != exp:
        err(f"{dt}: height/logical_height/min_y={got} (esperado {exp})")
cfs = files(D + "worldgen/configured_feature/")
pfs = files(D + "worldgen/placed_feature/")
if len(cfs) != 10 or len(pfs) != 10:
    err(f"Features: {len(cfs)} configured / {len(pfs)} placed (esperado 10/10)")
for pf in pfs:
    feat = jsons.get(pf, {}).get("feature", "")
    if isinstance(feat, str) and feat.startswith("aetheria:"):
        if D + "worldgen/configured_feature/" + feat.split(":", 1)[1] + ".json" not in names:
            err(f"{pf} referencia configured_feature inexistente {feat}")

size = JAR.stat().st_size
summary = (
    f"JAR={JAR.name} ({size} bytes, {size/1024:.1f} KB) | zip=OK | entradas={len(names)} | classes={len(classes)} "
    f"(intermediary={intermediary_hits}, Java 21) | tabs=4 ({','.join(CREATIVE_TABS)}) "
    f"| manifest_items={verified_manifest_items}/223 (eggs={len(eggs)}, blocos={len(blockstates)}, 3d_active={active_3d}/12) "
    f"| hd_tex=items:{item_png_hd_ok}/194(64x64),bp_worn:{bp_entity_png_ok}/5(64x64),armors:{armor_png_ok}/62(256x128),blocks:{block_png_hd_ok}/14(32x32) "
    f"| v4.4_guards=full_size:{full_size_ok}/29,axes:{axes_guard_ok}/8(min_ratio={min_axe_ratio:.2f}x),backpacks:{backpacks_items_ok}/8+rp_zips:{rp_zip_ok}/2 "
    f"| melee={melee_ok}/28 handheld | armors={len(equip_jsons)} sets | ranged=17 (3 classes) "
    f"| v4.3=SkillTree({skill_tree_nodes_ok}/24)+RpgSkill({rpg_skills_ok}/24)+SkillTreeScreen+HitDamageOverlay+4compat+anims({pa_anims_ok}/12) "
    f"| entities={len(entity_atlas_dims)}/15 box-UV | bosses={BOSS_CUBES} | hud=0.8x@(2,2) "
    f"| ent_loots={len(ent_loots)} (survives_explosion={ent_survives_hits}) "
    f"| receitas={len(recipes)} | dims=2 (aether=256, void=128) | features={len(cfs)}+{len(pfs)} | geckolib=0"
)
if errors:
    print(f"❌ SUPER-VALIDAÇÃO JAVA FABRIC FALHOU ({len(errors)} erros):")
    for e in errors:
        print("  -", e)
    print(summary)
    sys.exit(1)
print("✅ SUPER-VALIDAÇÃO JAVA FABRIC 1.21.4 (v4.4) 100% APROVADA! " + summary)
