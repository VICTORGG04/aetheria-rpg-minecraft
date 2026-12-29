#!/usr/bin/env python3
"""Gera artefato-aetheria-rpg.html v4.0.1 — Companion App Mobile-First interativo.

Inclui:
  - Explorador interativo dos 4 Reinos & Dimensões (Overworld, Umbra Pyra Nether Remake, Éter Celeste BlockVolume, Abismo Estelar)
  - Destaque do Novo Layout Mobile v4.0.1 (Quick-Cast Nativo sem Cheats abaixo do Pulo, Itens 3D 32x32, HUD Card Top-Left 9-slice)
  - Simulador de Build RPG em tempo real com prévia 3D pixel-art dos 24 conjuntos
  - Guia Visual Interativo de Instalação no Android & iOS (iPhone/iPad)
  - Catálogo completo dinâmico com busca e filtros + Ficha dos 4 Chefões 3D Não-Humanoides
  - Seção Java Edition (Fabric 1.21.4): JAR sem GeckoLib, controles R/G/K/H e guia de instalação
    (Launcher Oficial ou Prism Launcher + Fabric Loader + Fabric API)
"""
import base64, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BP, RP = ROOT / "AetheriaRPG_BP", ROOT / "AetheriaRPG_RP"

_PLACEHOLDER_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="10" fill="#12182d" stroke="#2a3a68" stroke-width="2"/>'
    '<text x="32" y="39" text-anchor="middle" font-size="24" fill="#6ee7ff" font-family="sans-serif">✦</text>'
    '</svg>'
)
PLACEHOLDER_URI = "data:image/svg+xml;base64," + base64.b64encode(_PLACEHOLDER_SVG.encode("utf-8")).decode()

def uri(p):
    path = Path(p)
    if not path.is_file():
        return PLACEHOLDER_URI
    mime = "image/svg+xml" if path.suffix.lower() == ".svg" else "image/png"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()

def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

def pretty(item_id):
    if not item_id:
        return "—"
    return LAND.get(item_id) or item_id.split(":")[-1].replace("_", " ").title()

def lang_map(prefix):
    out = {}
    lang_path = RP / "texts/pt_BR.lang"
    if not lang_path.is_file():
        return out
    for line in lang_path.read_text(encoding="utf-8").splitlines():
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        if k.startswith(prefix) and k.endswith(".name"):
            out[k[len(prefix):].split(".")[0]] = v
    return out

ITEM_NAMES, ENT_NAMES = lang_map("item.aetheria:"), lang_map("entity.aetheria:")
BLOCK_NAMES = lang_map("tile.aetheria:")
LAND = {f"aetheria:{k}": v for k, v in ITEM_NAMES.items()}
LAND.update({f"aetheria:{k}": v for k, v in BLOCK_NAMES.items()})
LAND.update({f"aetheria:{k}": v for k, v in ENT_NAMES.items()})

def recipe_html(rec):
    sp = rec.get("minecraft:recipe_shaped")
    if sp:
        rows = "".join("<span>" + r.replace(" ", "·") + "</span>" for r in sp.get("pattern", []))
        ings = ", ".join(
            f"<b>{ch}</b> {pretty(v.get('item') if isinstance(v, dict) else v)}"
            for ch, v in sp.get("key", {}).items()
        )
        return f'<div class="recipe"><div class="pat">{rows}</div><p>{ings}</p></div>'
    sl = rec.get("minecraft:recipe_shapeless")
    if sl:
        cont = {}
        for i in sl.get("ingredients", []):
            it = i.get("item") if isinstance(i, dict) else i
            if it:
                cont[it] = cont.get(it, 0) + 1
        return '<div class="recipe"><p>' + " + ".join(f"{n}× {pretty(i)}" for i, n in cont.items()) + '</p></div>'
    sf = rec.get("minecraft:recipe_furnace")
    if sf:
        out_raw = sf.get("output", "")
        inp_raw = sf.get("input", "")
        out_id = out_raw if isinstance(out_raw, str) else out_raw.get("item", "")
        inp_id = inp_raw if isinstance(inp_raw, str) else inp_raw.get("item", "")
        return f'<div class="recipe"><p>🔥 Fundir <b>{pretty(inp_id)}</b> na fornalha/alto-forno → <b>{pretty(out_id)}</b></p></div>'
    return ""

RECIPES = {}
recipes_dir = BP / "recipes"
if recipes_dir.is_dir():
    for jf in recipes_dir.glob("*.json"):
        rec = load(jf)
        body = rec.get("minecraft:recipe_shaped") or rec.get("minecraft:recipe_shapeless") or rec.get("minecraft:recipe_furnace")
        if not body:
            continue
        res = body.get("result")
        if isinstance(res, dict) and res.get("item"):
            out_raw = res["item"]
        elif isinstance(res, list) and res and isinstance(res[0], dict):
            out_raw = res[0].get("item", "")
        else:
            out_val = body.get("output", "")
            out_raw = out_val if isinstance(out_val, str) else out_val.get("item", "")
        if out_raw:
            RECIPES[out_raw.split(":")[-1]] = recipe_html(rec)

DESC = {
    "class_scroll": "Escolha sua classe e receba automaticamente seu Conjunto 3D Estágio 1 + Arma.",
    "ability_amulet": "Toque: Painel RPG com ícones. Botões ⚡1/⚡2 compactos na tela (pilha vertical no canto inferior direito) disparam as Magias Rápidas sem abrir GUI!",
    "aetheria_map": "Viagem rápida para Vila, Montanhas de Mithril, Arena dos Chefes ou Fenda Arcana.",
    "aetheria_guide": "Manual completo in-game da Edição v4.0.1 — Umbra Pyra, Bosses 3D & Quick-Cast Nativo.",
    "quick_cast_1": "Emblema Quick-Cast ⚡1 (Slot 9 da hotbar): acionado pelo botão nativo ⚡1 na pilha vertical do canto inferior direito — dispara Magia Rápida 1 e devolve sua arma à mão sem precisar de Cheats!",
    "quick_cast_2": "Emblema Quick-Cast ⚡2 (Slot 8 da hotbar): acionado pelo botão nativo ⚡2 na pilha vertical do canto inferior direito — dispara Magia Rápida 2 / Ultimate e devolve sua arma à mão sem precisar de Cheats!",
    "performance_charm": "Alterna o HUD Card RPG Top-Left (Completo/Compacto/Oculto) e os presets de performance Baixo/Médio/Alto (partículas, HUD e scans) — ideal para ajustar o FPS no Android.",
    "ancestral_totem": "Desperta o Golem Ancestral à sua frente (requer Nível 3+).",
    "umbral_totem": "Desperta a Rainha Sombria (requer Golem derrotado + Nível 8+).",
    "eclipse_sigil": "Desperta o chefão final Arconte do Eclipse no Abismo Estelar ou Arena (requer Rainha derrotada + Nível 12+).",
    "rift_crystal": "Abre uma Fenda Arcana de 5 ondas progressivas com recompensas épicas!",
    "runic_hammer": "Abre a Forja Rúnica Mobile: evolua armas até MÍTICO +5, infunda elementos e repare!",
    "celestial_blade": "Relíquia Mítica Suprema (22 de dano, todas as classes): invoca luz estelar nos golpes + Dual Quick-Cast!",
    "companion_charm": "Invoca seu Guardião Lobo domesticado (recarga de 60 s).",
    "mage_staff": "Cajado Arcano (Nv 5+): Toque abre habilidades; Agachar + Toque dispara Magia Rápida 1.",
    "twilight_bow": "Arco do Crepúsculo: Toque abre habilidades do Arqueiro; Agachar + Toque dispara Magia Rápida 1.",
    "rune_power": "Buff de Força — ou infunda Elemento Impacto Rúnico na Forja Rúnica.",
    "rune_flame": "Resistência ao fogo — ou infunda Elemento Chama Solar na Forja Rúnica.",
    "rune_speed": "Buff de Velocidade — ou infunda Elemento Trovão Etéreo na Forja Rúnica.",
    "rune_vitality": "Buff de Regeneração — ou infunda Elemento Sangue Vital na Forja Rúnica.",
    "mithril_ore": "Veios naturais no subsolo (Y −55 a −8). Larga Mithril Bruto.",
    "mithril_block": "Bloco de armazenamento do mithril (9 barras).",
    "runestone_block": "Bloco de ritual luminoso (nível de luz 10).",
    "npc_elder": "Quests e invocação dos chefões de Aetheria com menus 100% ilustrados.",
    "npc_merchant": "Loja de runas, Cristal da Fenda, Martelo Rúnico, Orbe dos Reinos, Selo do Eclipse e Mapa do Tesouro.",
    "npc_trainer": "Classes, subclasses, conjuntos 3D, Forja Rúnica e Ficha do Herói.",
    "ancient_golem": "Chefão 1 — Titã Colossal de Runas (36 cubos 3D · Overworld · Nv 3+): núcleo rúnico orbital, 2 poderes especiais telegrafados e invocação de Golems de Cristal na Fase 2.",
    "shadow_queen": "Chefão 3 — Imperatriz Espectral do Vórtice (34 cubos 3D · Overworld · Nv 8+): corpo sem pernas sobre vórtice sombrio, leques de lâminas, 2 poderes telegrafados e dropa o Selo do Eclipse.",
    "eclipse_archon": "Chefão Final — Ophanim do Eclipse (36 cubos 3D · Abismo Estelar · Nv 12+): 820 HP, anéis oculares contrarrotativos, 4 asas celestes, poderes telegrafados e dropa a Lâmina Celestial!",
    "goblin_scout": "Monstro ágil em bandos noturnos. Larga esmeraldas e pepitas de mithril.",
    "shadow_skeleton": "Guerreiro sombrio noturno. Larga ossos e mithril bruto.",
    "crystal_golem": "Guardião mineral resistente. Larga barras de mithril e fragmentos de amatista.",
    "varinha_simples": "Arma inicial do Mago com suporte a Dual Quick-Cast mobile.",
    "aco_sword": "Espada tier Aço Rochoso — requer Nível 5.",
    "lamina_do_abismo": "Espada tier Abismo — requer Nível 20. Base para forjar a Lâmina Celestial.",
    "animator_orb": "Orbe PlayerAnimator Mobile: 5 emotes 3D visíveis sem alterar sua skin!",
    "aco_ore": "Minério de Aço Rochoso (Y −20 a 45) → Barra de Aço Rochoso (tier Nv 5).",
    "ambar_ore": "Minério de Âmbar na superfície (Y 5 a 65) → gema de Âmbar.",
    "adamantita_ore": "Minério de Adamantita profundo e raro (Y −55 a −25) → tier Nv 25.",
    "adamantita_sword": "Tier Adamantita — requer Nível 25 (17 de dano).",
    "machado_do_guerreiro": "Machado de Batalha do Guerreiro (Nv 10+ · AxeItem real) com Dual Quick-Cast.",
    "aco_axe": "Machado de Batalha de Aço Rochoso (Nv 5+ · AxeItem real) com lâmina barbada de ferro-aço e âmbar.",
    "mithril_axe": "Machado de Batalha de Mithril (Nv 10+ · AxeItem real) com lâmina alada em prata-ciano.",
    "adamantita_axe": "Machado de Batalha de Adamantita (Nv 25+ · AxeItem real) de lâmina dupla em obsidiana-violeta.",
    "ignis_battleaxe": "Machado Infernal de Ignis (Nv 12+ · AxeItem real) forjado em fogo vulcânico — incendeia inimigos!",
    "backpack_leather": "Mochila de Couro (27 slots · tecla [B] no Java / toque no Bedrock): armazenamento portátil com botão Guardar Tudo.",
    "backpack_iron": "Mochila de Ferro (36 slots · tecla [B] no Java / toque no Bedrock): upgrade metálico do sistema Sophisticated Backpacks.",
    "backpack_gold": "Mochila de Ouro (45 slots · tecla [B] no Java / toque no Bedrock): amplo espaço dourado com suporte a upgrades.",
    "backpack_diamond": "Mochila de Diamante (54 slots · tecla [B] no Java / toque no Bedrock): capacidade máxima de 6 linhas!",
    "backpack_netherite": "Mochila de Netherita (54 slots · à prova de fogo + Ímã embutido no Java v4.4): mochila definitiva de Aetheria!",
    "martelo_do_paladino": "Arma de classe do Paladino (Nv 10+) com Dual Quick-Cast.",
    "punhal_carmesim": "Arma de classe do Vampiro (Nv 10+) com Dual Quick-Cast.",
    "adaga_do_assassino": "Arma de classe do Assassino (Nv 10+) com Dual Quick-Cast.",
    "cajado_sombrio": "Arma de classe do Bruxo (Nv 10+) com Dual Quick-Cast.",
    "lira_do_bardo": "Instrumento do Bardo com Dual Quick-Cast (feita com Âmbar).",
    # --- Novos conteúdos v4.0.1 (Umbra Pyra Nether Remake & Reinos BlockVolume) ---
    "pyra_obsidian": "Obsidiana de Pyra (Umbra Pyra / Nether): rocha vulcânica sombria gerada naturalmente no Nether e usada na Catedral Abobadada.",
    "ash_crust": "Crosta de Cinzas (Umbra Pyra / Nether): terreno vulcânico natural do Submundo de Umbra Pyra.",
    "soul_magma_crystal": "Cristal de Magma das Almas (Umbra Pyra / Nether · luz 13): cristal azul incandescente gerado naturalmente no Nether e nos braseiros da Catedral.",
    "ignis_ore": "Minério natural de Umbra Pyra (Nether · luz 9). Larga Fragmentos de Ignis para forja vulcânica.",
    "aether_ore": "Minério celeste incrustado nas ilhas flutuantes do Éter Celeste (luz 7). Larga Essência de Éter pura.",
    "aether_stone": "Pedra etérea leve e cintilante que forma o arquipélago de 4 ilhas cônicas invertidas do Éter Celeste.",
    "aether_crystal_block": "Bloco de Cristal Etéreo luminoso (luz 12) usado na Árvore Gigante de Cristal Âmbar e nos pilares do Éter Celeste.",
    "portal_core_block": "Núcleo de Portal Dimensional físico (luz 15): posicione no mundo e toque para viajar diretamente entre os 4 Reinos!",
    "dimensional_compass": "Orbe dos Reinos (3D 32×32): abre o seletor dimensional para teleportar entre Overworld, Umbra Pyra (Nether), Éter Celeste e Abismo Estelar.",
    "ignis_shard": "Fragmento incandescente minerado em Umbra Pyra (Nether). Funda na fornalha para obter Barras de Ignis.",
    "ignis_ingot": "Barra forjada em fogo infernal (Umbra Pyra). Material-chave para armas flamejantes e portais.",
    "ignis_greatsword": "Espada Infernal de Ignis (modelo 3D handheld · drop de Ignaroth): lâmina flamejante devastadora com Dual Quick-Cast!",
    "aether_essence": "Essência luminosa coletada no Éter Celeste. Base para forjar a Lança Astral e o Manto Alado.",
    "aether_lance": "Lança Astral do Éter Celeste (modelo 3D handheld): arma etérea de alto alcance e precisão com Dual Quick-Cast!",
    "aether_wings_chestplate": "Manto Alado do Éter Celeste: peitoral lendário que concede planagem suave e mobilidade nas ilhas flutuantes!",
    "cinder_demon": "Demônio das Brasas (Umbra Pyra / Nether): nasce naturalmente na superfície e subsolo do Nether. Larga Fragmentos de Ignis.",
    "magma_crawler": "Rastejador de Magma (Umbra Pyra / Nether): aracnídeo não-humanoide de 6 patas com spawn natural na superfície e subsolo do Nether.",
    "soul_reaper": "Ceifador de Almas (Umbra Pyra / Nether): espectro flutuante sem pernas com foice espectral e spawn natural no Nether.",
    "ignis_overlord": "Chefão 2 — Ignaroth, Balrog Dracônico das Cinzas (37 cubos 3D · Umbra Pyra · Nv 5+): 650 HP, asas flamejantes, 2 poderes telegrafados e dropa a Espada Infernal de Ignis!",
    "aether_valkyrie": "Sentinela Celeste que guarda o arquipélago flutuante do Éter Celeste (Nv 8+). Larga Essência de Éter.",
    "void_wraith": "Espectro do Vazio que ronda a Cidadela Estelar do Vazio no Abismo Estelar (Nv 12+).",
}

def category_of(kind, short):
    if kind == "item" and re.match(r"[a-z]+_[123]_", short):
        return "classe"
    if kind == "block":
        return "blocos"
    if kind == "entity":
        if short.startswith("npc_"):
            return "npcs"
        if short in ("ancient_golem", "ignis_overlord", "shadow_queen", "eclipse_archon"):
            return "chefes"
        return "monstros"
    if short.startswith("rune_"):
        return "runas"
    if short in (
        "celestial_blade", "mithril_sword", "runeblade", "mage_staff", "twilight_bow",
        "aco_sword", "lamina_do_abismo", "varinha_simples", "adamantita_sword",
        "machado_do_guerreiro", "aco_axe", "mithril_axe", "adamantita_axe", "ignis_battleaxe",
        "martelo_do_paladino", "punhal_carmesim",
        "adaga_do_assassino", "cajado_sombrio", "lira_do_bardo",
        "ignis_greatsword", "aether_lance",
    ):
        return "armas"
    if short.startswith(("mithril_", "aco_", "runica_", "adamantita_")) and short not in (
        "mithril_ingot", "mithril_nugget", "adamantita_ingot", "raw_adamantita", "aco_ingot", "raw_aco"
    ):
        return "armaduras"
    if short in ("elmo_do_abismo", "manto_sombrio", "aether_wings_chestplate"):
        return "armaduras"
    if short in (
        "mithril_ingot", "mithril_nugget", "raw_mithril", "aco_ingot", "raw_aco",
        "adamantita_ingot", "raw_adamantita", "ambar",
        "ignis_shard", "ignis_ingot", "aether_essence",
    ):
        return "materiais"
    return "utilitários"

def stats_rows(kind, o):
    rows = []
    def add(k, v):
        if v is not None:
            rows.append((k, v))
    if kind == "item":
        c = o.get("minecraft:item", {}).get("components", {})
        dmg = c.get("minecraft:damage")
        add("Dano", dmg.get("value") if isinstance(dmg, dict) else dmg)
        add("Defesa", (c.get("minecraft:wearable") or {}).get("protection"))
        add("Durabilidade", (c.get("minecraft:durability") or {}).get("max_durability"))
        add("Botão Touch Mobile", "Sim" if "minecraft:interact_button" in c else None)
        add("Slot", (c.get("minecraft:wearable") or {}).get("slot"))
        add("Stack máx.", c.get("minecraft:max_stack_size"))
    elif kind == "block":
        c = o.get("minecraft:block", {}).get("components", {})
        mine = (c.get("minecraft:destructible_by_mining") or {}).get("seconds_to_destroy")
        if mine is not None:
            add("Tempo de mineração", f"{mine}s")
        add("Luz emitida", c.get("minecraft:light_emission"))
    else:
        c = o.get("minecraft:entity", {}).get("components", {})
        add("Vida (HP)", (c.get("minecraft:health") or {}).get("value"))
        add("Dano de ataque", (c.get("minecraft:attack") or {}).get("damage"))
        add("Velocidade", (c.get("minecraft:movement") or {}).get("value"))
        add("Barra de Chefão", "Sim" if "minecraft:boss" in c else "Não")
    return rows

EXTRA_BOSS_DROPS = {
    "ancient_golem": " + Lâmina Rúnica & 4× Runestone (garantido)",
    "ignis_overlord": " + Espada Infernal de Ignis & 6× Barra de Ignis (garantido)",
    "shadow_queen": " + Bloco de Mithril, 8× Runestone & Selo do Eclipse (garantido)",
    "eclipse_archon": " + Lâmina Celestial [MÍTICO] & 12× Runestone (garantido)",
}

def loot_names(short):
    p = BP / f"loot_tables/entities/aetheria_{short}.json"
    if not p.exists():
        p = BP / f"loot_tables/entities/{short}.json"
    if not p.exists():
        return EXTRA_BOSS_DROPS.get(short, "").lstrip(" +")
    out = []
    for pool in load(p).get("pools", []):
        rolls = pool.get("rolls", 1)
        for e in pool.get("entries", []):
            name_raw = e.get("name")
            if not name_raw:
                continue
            cnt = f" ×{rolls}" if isinstance(rolls, int) and rolls > 1 else ""
            for fn in e.get("functions", []):
                if fn.get("function") == "set_count":
                    c = fn.get("count")
                    if isinstance(c, dict):
                        cnt = f" ×{c.get('min', 1)}–{c.get('max', 1)}"
                    elif c is not None:
                        cnt = f" ×{c}"
            out.append(pretty(name_raw) + cnt)
    base = ", ".join(out)
    extra = EXTRA_BOSS_DROPS.get(short, "")
    return (base + extra) if base else extra.lstrip(" +")

_main_js_path = BP / "scripts/main.js"
_js_src = _main_js_path.read_text(encoding="utf-8") if _main_js_path.is_file() else ""
LEVEL_REQ = {}
if "const LEVEL_REQ = {" in _js_src:
    _seg = _js_src.split("const LEVEL_REQ = {", 1)[1].split("};", 1)[0]
    LEVEL_REQ = {m.group(1): int(m.group(2)) for m in re.finditer(r'"([a-z_]+)":\s*(\d+)', _seg)}

CATALOG = []
def add_entry(kind, short, name, img_path, stats_obj):
    cat = category_of(kind, short)
    rows = stats_rows(kind, stats_obj)
    if kind == "item" and short in LEVEL_REQ:
        rows.insert(0, ("🔒 Nível mínimo", LEVEL_REQ[short]))
    mt = re.match(r"[a-z]+_([123])_", short)
    if mt and kind == "item":
        rows.insert(0, ("🔒 Nível mínimo", {"1": 1, "2": 10, "3": 20}[mt.group(1)]))
    stats_html = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in rows) or "<tr><td>—</td><td>—</td></tr>"
    drops = loot_names(short) if kind == "entity" else ""
    CATALOG.append({
        "key": f"{cat}:{short}",
        "id": f"aetheria:{short}",
        "name": name,
        "cat": cat,
        "img": uri(img_path),
        "desc": DESC.get(short, ""),
        "statsHtml": stats_html,
        "recipeHtml": RECIPES.get(short, ""),
        "drops": drops,
        "search": f"{name} {short} {cat} {DESC.get(short, '')}".lower(),
    })

if (BP / "items").is_dir():
    for jf in sorted((BP / "items").glob("*.json")):
        s = jf.stem
        add_entry("item", s, ITEM_NAMES.get(s, s.replace("_", " ").title()), RP / f"textures/items/{s}.png", load(jf))
if (BP / "blocks").is_dir():
    for jf in sorted((BP / "blocks").glob("*.json")):
        s = jf.stem
        add_entry("block", s, BLOCK_NAMES.get(s, s.replace("_", " ").title()), RP / f"textures/blocks/{s}.png", load(jf))
if (BP / "entities").is_dir():
    for jf in sorted((BP / "entities").glob("*.json")):
        s = jf.stem
        if s == "player_anim":
            continue
        add_entry("entity", s, ENT_NAMES.get(s, s.replace("_", " ").title()), ROOT / f"tools/previas/{s}.png", load(jf))

CAT_ORDER = ["utilitários", "armas", "armaduras", "classe", "runas", "materiais", "blocos", "chefes", "monstros", "npcs"]
CAT_LABEL = {
    "classe": "👑 Sets 3D",
    "armas": "🗡 Armas",
    "armaduras": "🛡 Armaduras",
    "runas": "🔮 Runas",
    "materiais": "⛏ Materiais",
    "utilitários": "📱 Mobile & RPG",
    "blocos": "🧱 Blocos",
    "monstros": "👹 Monstros",
    "chefes": "🏆 Chefes",
    "npcs": "🧙 NPCs",
}
CARDS = "\n".join(
    f'<button class="card" data-cat="{e["cat"]}" data-search="{e["search"]}" data-key="{e["key"]}">'
    f'<img src="{e["img"]}" alt="{e["name"]}"><strong>{e["name"]}</strong><span>{e["id"]}</span></button>'
    for e in CATALOG
)
CHIPS = '<button class="chip on" data-f="todos">Tudo</button>' + "".join(
    f'<button class="chip" data-f="{c}">{CAT_LABEL[c]}</button>'
    for c in CAT_ORDER if any(e["cat"] == c for e in CATALOG)
)

PASSIVES = {
    "Guerreiro": "Força",
    "Bruxo": "Veneno em área (Nv 5+)",
    "Mago": "Regeneração + Mana Extra",
    "Paladino": "Resistência + Aura Sagrada",
    "Vampiro": "Roubo de Vida + Regen Noturna",
    "Bardo": "Cura e Velocidade em Grupo",
    "Arqueiro": "Velocidade + Salto",
    "Assassino": "Invisibilidade e Velocidade Agachado",
}
CLASS_SLUG = {
    "Guerreiro": "guerreiro", "Bruxo": "bruxo", "Mago": "mago", "Paladino": "paladino",
    "Vampiro": "vampiro", "Bardo": "bardo", "Arqueiro": "arqueiro", "Assassino": "assassino",
}
BASE_DMG = {
    "spin": 9, "dash": 0, "fury": 0, "quake": 20,
    "drain": 11, "curse": 9, "portal": 8, "tentacles": 60,
    "fireball": 14, "rain": 40, "blink": 0, "nova": 18,
    "heal": 0, "judgment": 13, "aegis": 0, "ascension": 16,
    "leech": 10, "mist": 0, "bloodfury": 0, "crimson": 18,
    "songheal": 0, "warsong": 0, "inspire": 0, "symphony": 15,
    "arrowrain": 18, "shadowstep": 0, "focus": 0, "snipe": 34,
    "silentcut": 16, "venom": 7, "vanish": 0, "daggerstorm": 63,
}

CLASSES = []
if "const CLASSES = [" in _js_src and "const COST" in _js_src:
    js_cls = _js_src.split("const CLASSES = [", 1)[1].split("const COST", 1)[0]
    for chunk in re.split(r'\{\s*id:\s*"', js_cls)[1:]:
        m = re.match(r'([^"]+)', chunk)
        if not m:
            continue
        cid = m.group(1)
        desc_m = re.search(r'desc:\s*"([^"]*)"', chunk)
        desc = desc_m.group(1) if desc_m else ""
        abs_ = []
        for am in re.finditer(r'\{\s*k:\s*"([^"]+)",\s*n:\s*"([^"]+)",\s*cost:\s*(\d+),\s*cd:\s*(\d+)(,\s*ult:\s*true)?', chunk):
            ak = am.group(1)
            abs_.append({
                "k": ak,
                "n": am.group(2),
                "cost": int(am.group(3)),
                "cd": round(int(am.group(4)) / 20, 1),
                "ult": bool(am.group(5)),
                "dmg": BASE_DMG.get(ak, 0),
            })
        if abs_:
            slug = CLASS_SLUG.get(cid, cid.lower())
            CLASSES.append({
                "id": cid,
                "slug": slug,
                "desc": desc,
                "passive": PASSIVES.get(cid, "—"),
                "abilities": abs_,
                "sprites": {str(t): uri(ROOT / f"tools/previas/set_{slug}_{t}.png") for t in (1, 2, 3)},
            })

BOSS_BADGES = {
    "ancient_golem": " <span class='ult'>3D · 36 CUBOS · OVERWORLD · NV 3+</span>",
    "ignis_overlord": " <span class='ult'>3D · 37 CUBOS · UMBRA PYRA · 650 HP</span>",
    "shadow_queen": " <span class='ult'>3D · 34 CUBOS · OVERWORLD · NV 8+</span>",
    "eclipse_archon": " <span class='ult'>3D · 36 CUBOS · ABISMO · 820 HP</span>",
}
BOSSES = ""
boss_count = 0
for short in ("ancient_golem", "ignis_overlord", "shadow_queen", "eclipse_archon"):
    e = next((x for x in CATALOG if x["id"] == f"aetheria:{short}"), None)
    if not e:
        continue
    boss_count += 1
    badge = BOSS_BADGES.get(short, "")
    BOSSES += (
        f'<div class="boss card2"><img src="{e["img"]}" alt="{e["name"]}"><div>'
        f'<h3>{e["name"]}{badge}</h3><p>{e["desc"]}</p>'
        f'<table>{e["statsHtml"]}</table><p>Drops: <b>{e["drops"] or "—"}</b></p></div></div>'
    )

N_FILES = sum(1 for b in (BP, RP) if b.is_dir() for p in b.rglob("*") if p.is_file())
DATA_JSON = json.dumps({e["key"]: e for e in CATALOG}, ensure_ascii=False)
SIM_JSON = json.dumps(CLASSES, ensure_ascii=False)
POSTER = uri(RP / "pack_icon.png")
MAP = uri(ROOT / "tools/previas/mapa.png")
SETS_URI = uri(ROOT / "tools/previas/conjuntos.png")

# --- Port Java Edition (Fabric 1.21.4) ---
JAVA_JAR = ROOT / "AetheriaRPG-4.0.0-fabric-1.21.4.jar"
JAVA_RES = ROOT / "java-fabric/src/main/resources"
JAVA_TEX = JAVA_RES / "assets/aetheria/textures"
JAVA_SIZE = f"{JAVA_JAR.stat().st_size / 1024:.0f} KB" if JAVA_JAR.is_file() else "gerar com tools/build_java_fabric.py"
def _jcount(rel, pattern="*.json"):
    d = JAVA_RES / rel
    return len(list(d.glob(pattern))) if d.is_dir() else 0
JAVA_NITEMS = _jcount("assets/aetheria/items")
JAVA_NEGGS = _jcount("assets/aetheria/items", "*_spawn_egg.json")
JAVA_NBLOCKS = _jcount("assets/aetheria/blockstates")
JAVA_N3D = _jcount("assets/aetheria/models/item", "*_3d.json")
JAVA_NRECS = _jcount("data/aetheria/recipe")
JAVA_NFEATS = _jcount("data/aetheria/worldgen/placed_feature")

# --- Simulador 3D v4.2 (PNGs reais 64x32, armas, ArmorSetEffects, ReforgeSystem, RpgSkill) ---
def _armor_def_for_class(slug, tier):
    heavy = slug in ("guerreiro", "paladino")
    light = slug in ("mago", "bruxo", "bardo")
    head = (2 if tier == 1 else 3) + (1 if heavy and tier == 3 else 0) - (1 if light and tier == 1 else 0)
    chest = (6 if tier == 1 else (7 if tier == 2 else 8)) + (1 if heavy else 0) - (2 if light else 0)
    legs = (5 if tier == 1 else 6) + (1 if heavy and tier >= 2 else 0) - (1 if light else 0)
    boots = (2 if tier == 1 else 3) - (1 if light and tier == 1 else 0)
    tough = (0.5 if tier == 1 else (2.0 if tier == 2 else 3.0)) - (0.5 if light else 0.0)
    kb = round(0.05 * tier if slug == "guerreiro" else (0.04 * tier if slug == "paladino" else 0.0), 2)
    return {"head": head, "chest": chest, "legs": legs, "boots": boots, "total": head + chest + legs + boots, "tough": max(0.0, tough), "kb": kb}

def _class_armor_meta(slug, tier):
    name_map = {
        "guerreiro": "Armadura do Guerreiro", "bruxo": "Traje do Bruxo",
        "mago": "Vestes do Mago", "paladino": "Armadura do Paladino",
        "vampiro": "Traje do Vampiro", "bardo": "Traje do Bardo",
        "arqueiro": "Traje do Arqueiro", "assassino": "Traje do Assassino",
    }
    d = _armor_def_for_class(slug, tier)
    if slug == "guerreiro":
        buffs = f"{'Força II' if tier >= 2 else 'Força I'} + {'Resistência II' if tier == 3 else 'Resistência I'} + Anti-Repulsão ({int(d['kb']*100)}%)"
        debuffs = "Lentidão I (armadura pesada)"
        full = "Tanque de linha de frente com dano e defesa ampliados"
        extra = {"manaMax": 0, "manaRegen": 0, "manaCostMult": 1.0, "magicDmg": 0, "rangedDmg": 0, "lifesteal": 0}
    elif slug == "bruxo":
        mr = 3 if tier == 1 else (5 if tier == 2 else 8)
        buffs = f"+{mr} MP/s + Dano Sombrio (+{tier*2}) + Visão Noturna" + (" + Decomposição T2+" if tier >= 2 else "")
        debuffs = "Fraqueza física corpo-a-corpo" + (" + Fome leve" if tier == 1 else "")
        full = "Potencializa cajados sombrios e decomposição arcana"
        extra = {"manaMax": 0, "manaRegen": mr, "manaCostMult": 1.0, "magicDmg": tier * 2, "rangedDmg": 0, "lifesteal": 0}
    elif slug == "mago":
        mm = tier * 40
        mr = 4 if tier == 1 else (6 if tier == 2 else 9)
        buffs = f"+{mm} Mana Máx + Regen +{mr} MP/s + Dano Arcano (+{tier*1.5:g})" + (" + Queda Lenta" if tier == 3 else "")
        debuffs = "Defesa física menor (+15% dano corpo-a-corpo recebido)"
        full = "Reserva arcana massiva para conjuração contínua"
        extra = {"manaMax": mm, "manaRegen": mr, "manaCostMult": 1.0, "magicDmg": tier * 1.5, "rangedDmg": 0, "lifesteal": 0}
    elif slug == "paladino":
        buffs = ("Regeneração II + Resistência ao Fogo" if tier >= 2 else "Regeneração I") + f" + Aura de Cura (+{0.5 + tier*0.5:g} HP/3s)"
        debuffs = "Lentidão I (placas sagradas pesadas)"
        full = "Cura aliados próximos a cada 3s e resiste ao fogo"
        extra = {"manaMax": 0, "manaRegen": 0, "manaCostMult": 1.0, "magicDmg": 0, "rangedDmg": 0, "lifesteal": 0}
    elif slug == "vampiro":
        ls = 15 if tier == 1 else (22 if tier == 2 else 30)
        buffs = f"Roubo de Vida ({ls}%) + {'Velocidade II' if tier >= 2 else 'Velocidade I'} + Visão Noturna"
        debuffs = "Sensibilidade Solar (Fraqueza e queimadura sob sol direto)"
        full = "Predador noturno sustenta vida a cada golpe"
        extra = {"manaMax": 0, "manaRegen": 0, "manaCostMult": 1.0, "magicDmg": 0, "rangedDmg": 0, "lifesteal": ls}
    elif slug == "bardo":
        mr = 2 if tier == 1 else (3 if tier == 2 else 5)
        buffs = ("Velocidade II + Pressa II" if tier >= 2 else "Velocidade I + Pressa I") + f" + Sorte + Regen Mana (+{mr} MP/s)"
        debuffs = "Menos armadura bruta (+10% dano corpo-a-corpo)"
        full = "Ritmo ágil para suporte musical e exploração"
        extra = {"manaMax": 0, "manaRegen": mr, "manaCostMult": 1.0, "magicDmg": 0, "rangedDmg": 0, "lifesteal": 0}
    elif slug == "arqueiro":
        buffs = f"{'Velocidade II' if tier >= 2 else 'Velocidade I'} + {'Salto II' if tier == 3 else 'Salto I'} + Dano à distância (+{tier*2})"
        debuffs = "+12% dano recebido em combate corpo-a-corpo"
        full = "Mobilidade superior e flechas letais de longa distância"
        extra = {"manaMax": 0, "manaRegen": 0, "manaCostMult": 1.0, "magicDmg": 0, "rangedDmg": tier * 2, "lifesteal": 0}
    else:
        buffs = f"Velocidade II + {'Salto II' if tier == 3 else 'Salto I'} + Invisibilidade ao agachar parado"
        debuffs = "Fome ligeiramente mais rápida" if tier <= 2 else "Nenhuma penalidade de fome no Tier III"
        full = "Furtividade letal e reposicionamento instantâneo"
        extra = {"manaMax": 0, "manaRegen": 0, "manaCostMult": 1.0, "magicDmg": 0, "rangedDmg": 0, "lifesteal": 0}
    return {
        "id": f"{slug}_{tier}", "family": slug, "name": f"{name_map[slug]} (Tier {tier})",
        "tier": tier, "pieces": 4, "def": d["total"], "tough": d["tough"], "kb": d["kb"],
        "buffs": buffs, "debuffs": debuffs, "full": full, "kind": "class", **extra,
    }

STANDALONE_ARMOR_LIST = [
    {"id": "aco", "family": "aco", "name": "Armadura de Aço Rochoso", "tier": 0, "pieces": 3, "def": 10, "tough": 0.5, "kb": 0.0,
     "buffs": "Resistência I", "debuffs": "Peso metálico (leve exaustão ao correr)",
     "full": "Proteção física reforçada em aço temperado (Elmo + Peitoral + Botas)", "kind": "standalone",
     "manaMax": 0, "manaRegen": 0, "manaCostMult": 1.0, "magicDmg": 0, "rangedDmg": 0, "lifesteal": 0, "mithrilRegenPct": 0},
    {"id": "mithril", "family": "mithril", "name": "Armadura de Mithril", "tier": 0, "pieces": 3, "def": 14, "tough": 2.5, "kb": 0.05,
     "buffs": "Resistência I + Visão Noturna + +15% Regen de Mana", "debuffs": "Nenhuma (liga pura equilibrada)",
     "full": "Proteção élfica luminosa sem penalidades (Elmo + Peitoral + Botas)", "kind": "standalone",
     "manaMax": 0, "manaRegen": 0, "manaCostMult": 1.0, "magicDmg": 0, "rangedDmg": 0, "lifesteal": 0, "mithrilRegenPct": 15},
    {"id": "runica", "family": "runica", "name": "Armadura Rúnica", "tier": 0, "pieces": 3, "def": 14, "tough": 2.5, "kb": 0.05,
     "buffs": "Força I + Regeneração I", "debuffs": "+15% custo de Mana em habilidades e cajados",
     "full": "Runas ofensivas amplificam combate e vitalidade (Elmo + Peitoral + Botas)", "kind": "standalone",
     "manaMax": 0, "manaRegen": 0, "manaCostMult": 1.15, "magicDmg": 0, "rangedDmg": 0, "lifesteal": 0, "mithrilRegenPct": 0},
    {"id": "adamantita", "family": "adamantita", "name": "Armadura de Adamantita", "tier": 0, "pieces": 3, "def": 17, "tough": 3.5, "kb": 0.15,
     "buffs": "Resistência II + Resistência ao Fogo", "debuffs": "Lentidão I (placas vulcânicas pesadas)",
     "full": "Fortaleza impenetrável contra chamas e impacto (Elmo + Peitoral + Botas)", "kind": "standalone",
     "manaMax": 0, "manaRegen": 0, "manaCostMult": 1.0, "magicDmg": 0, "rangedDmg": 0, "lifesteal": 0, "mithrilRegenPct": 0},
    {"id": "aether_wings", "family": "aether_wings", "name": "Manto Alado de Éter", "tier": 0, "pieces": 1, "def": 5, "tough": 1.0, "kb": 0.0,
     "buffs": "Queda Lenta + Salto Impulsionado II + Trilha Celeste", "debuffs": "Menor armadura torácica (5 def)",
     "full": "Plana suavemente com impulso aéreo contínuo (Peitoral único)", "kind": "standalone",
     "manaMax": 0, "manaRegen": 0, "manaCostMult": 1.0, "magicDmg": 0, "rangedDmg": 0, "lifesteal": 0, "mithrilRegenPct": 0},
    {"id": "abismo", "family": "abismo", "name": "Elmo do Abismo", "tier": 0, "pieces": 1, "def": 4, "tough": 3.0, "kb": 0.1,
     "buffs": "Visão Noturna + Velocidade I + Aura Abissal", "debuffs": "Fome leve sob sol aberto",
     "full": "Sentidos do Vazio ampliam visão e agilidade (Elmo único)", "kind": "standalone",
     "manaMax": 0, "manaRegen": 0, "manaCostMult": 1.0, "magicDmg": 0, "rangedDmg": 0, "lifesteal": 0, "mithrilRegenPct": 0},
    {"id": "manto_sombrio", "family": "manto_sombrio", "name": "Manto Sombrio", "tier": 0, "pieces": 1, "def": 6, "tough": 1.5, "kb": 0.0,
     "buffs": "Visão Noturna + Velocidade I + Invisibilidade ao agachar", "debuffs": "Menor armadura torácica (6 def)",
     "full": "Manto furtivo envolve o portador em névoa sombria (Peitoral único)", "kind": "standalone",
     "manaMax": 0, "manaRegen": 0, "manaCostMult": 1.0, "magicDmg": 0, "rangedDmg": 0, "lifesteal": 0, "mithrilRegenPct": 0},
]

_CLASS_SLUGS_ORDER = ["guerreiro", "bruxo", "mago", "paladino", "vampiro", "bardo", "arqueiro", "assassino"]
ALL_ARMOR_IDS = [f"{s}_{t}" for s in _CLASS_SLUGS_ORDER for t in (1, 2, 3)] + [a["id"] for a in STANDALONE_ARMOR_LIST]

ARMOR_SETS = {}
for _aid in ALL_ARMOR_IDS:
    _hp = JAVA_TEX / "entity/equipment/humanoid" / f"{_aid}.png"
    _lp = JAVA_TEX / "entity/equipment/humanoid_leggings" / f"{_aid}.png"
    ARMOR_SETS[_aid] = {
        "h": uri(_hp) if _hp.is_file() else "",
        "l": uri(_lp) if _lp.is_file() else "",
    }

ARMOR_META = {}
for _s in _CLASS_SLUGS_ORDER:
    for _t in (1, 2, 3):
        ARMOR_META[f"{_s}_{_t}"] = _class_armor_meta(_s, _t)
for _a in STANDALONE_ARMOR_LIST:
    ARMOR_META[_a["id"]] = _a

WEP_META = [
    {"id": "class", "name": "Arma da Classe (Guerreiro = Machado · Tier)", "baseDmg": 0, "kind": "auto", "note": "Usa <classe>_<tier>_arma.png"},
    {"id": "ignis_battleaxe", "name": "🪓 Machado Infernal de Ignis", "baseDmg": 14, "kind": "melee", "note": "AxeItem real · Machado de Batalha"},
    {"id": "celestial_blade", "name": "✦ Lâmina Celestial [Mítica]", "baseDmg": 14, "kind": "melee", "note": "Espada 16×16 full-size handheld"},
    {"id": "ignis_greatsword", "name": "🔥 Espada Infernal de Ignis", "baseDmg": 13, "kind": "melee", "note": "Espada 16×16 full-size handheld"},
    {"id": "lamina_do_abismo", "name": "🌌 Lâmina do Abismo", "baseDmg": 13, "kind": "melee", "note": "Espada 16×16 full-size handheld"},
    {"id": "aether_lance", "name": "☁ Lança Astral (Éter Celeste)", "baseDmg": 12, "kind": "melee", "note": "Lança 16×16 full-size handheld"},
    {"id": "adamantita_axe", "name": "🪓 Machado de Adamantita", "baseDmg": 12, "kind": "melee", "note": "AxeItem real · Machado de Batalha"},
    {"id": "adamantita_sword", "name": "💎 Espada de Adamantita", "baseDmg": 11, "kind": "melee", "note": "Espada 16×16 full-size handheld"},
    {"id": "machado_do_guerreiro", "name": "🪓 Machado do Guerreiro", "baseDmg": 11, "kind": "melee", "note": "AxeItem real · Machado de Batalha"},
    {"id": "martelo_do_paladino", "name": "🔨 Martelo do Paladino", "baseDmg": 11, "kind": "melee", "note": "Martelo full-size handheld"},
    {"id": "mithril_axe", "name": "🪓 Machado de Mithril", "baseDmg": 10, "kind": "melee", "note": "AxeItem real · Machado de Batalha"},
    {"id": "runeblade", "name": "🔮 Lâmina Rúnica", "baseDmg": 10, "kind": "melee", "note": "Espada 16×16 full-size handheld"},
    {"id": "mithril_sword", "name": "⚔ Espada de Mithril", "baseDmg": 9, "kind": "melee", "note": "Espada 16×16 full-size handheld"},
    {"id": "punhal_carmesim", "name": "🩸 Punhal Carmesim", "baseDmg": 9, "kind": "melee", "note": "Adaga full-size handheld"},
    {"id": "aco_axe", "name": "🪓 Machado de Aço Rochoso", "baseDmg": 8, "kind": "melee", "note": "AxeItem real · Machado de Batalha"},
    {"id": "adaga_do_assassino", "name": "🗡 Adaga do Assassino", "baseDmg": 8, "kind": "melee", "note": "Adaga full-size handheld"},
    {"id": "aco_sword", "name": "⚙ Espada de Aço Rochoso", "baseDmg": 7, "kind": "melee", "note": "Espada 16×16 full-size handheld"},
    {"id": "cajado_sombrio", "name": "💀 Cajado Sombrio", "baseDmg": 16, "kind": "ranged", "note": "Raio de Almas (14 MP)"},
    {"id": "mage_staff", "name": "✨ Cajado Arcano", "baseDmg": 15, "kind": "ranged", "note": "Orbe Nova AoE (14 MP)"},
    {"id": "twilight_bow", "name": "🏹 Arco do Crepúsculo", "baseDmg": 12, "kind": "ranged", "note": "Flechas reais + Brilho"},
    {"id": "varinha_simples", "name": "🪄 Varinha Simples", "baseDmg": 10, "kind": "ranged", "note": "Dardo Arcano (6 MP)"},
    {"id": "lira_do_bardo", "name": "🎵 Lira do Bardo", "baseDmg": 8, "kind": "ranged", "note": "Onda sônica + buffs"},
]

_WEP_ICON_IDS = [w["id"] for w in WEP_META if w["id"] != "class"] + [f"{s}_{t}_arma" for s in _CLASS_SLUGS_ORDER for t in (1, 2, 3)]
WEP_ICONS = {}
for _wid in _WEP_ICON_IDS:
    _wp = JAVA_TEX / "item" / f"{_wid}.png"
    WEP_ICONS[_wid] = uri(_wp) if _wp.is_file() else ""

# Exatamente as 24 skills de RpgSkill.java / RpgEvents.java (8 classes × 3: 2 base + 1 Ultimate Tier-3)
SKILLS_24 = [
    {"id": "guerreiro_1", "cls": "Guerreiro", "slug": "guerreiro", "slot": 1, "ult": False, "n": "Girar Lâmina", "short": "Girar", "cost": 20, "cd": 5.0, "dmg": 9.0, "type": "AoE + Avanço", "color": "#f59e0b", "anim": "whirlwind_slash"},
    {"id": "guerreiro_2", "cls": "Guerreiro", "slug": "guerreiro", "slot": 2, "ult": False, "n": "Terremoto", "short": "Terrem.", "cost": 40, "cd": 11.0, "dmg": 15.0, "type": "AoE Pesado + Força II", "color": "#d97706", "anim": "seismic_slam"},
    {"id": "guerreiro_3", "cls": "Guerreiro", "slug": "guerreiro", "slot": 3, "ult": True, "n": "Colosso Imortal", "short": "Colosso", "cost": 70, "cd": 20.0, "dmg": 26.0, "type": "ULT · Impacto Titânico + Absorção IV", "color": "#f59e0b", "anim": "ultimate_ascension"},
    {"id": "bruxo_1", "cls": "Bruxo", "slug": "bruxo", "slot": 1, "ult": False, "n": "Dreno Sombrio", "short": "Dreno", "cost": 25, "cd": 6.0, "dmg": 10.0, "type": "AoE Sombrio + Cura", "color": "#a855f7", "anim": "dark_invocation"},
    {"id": "bruxo_2", "cls": "Bruxo", "slug": "bruxo", "slot": 2, "ult": False, "n": "Maldição Abissal", "short": "Maldiç.", "cost": 35, "cd": 10.0, "dmg": 11.0, "type": "Fraqueza + Wither", "color": "#7e22ce", "anim": "dark_invocation"},
    {"id": "bruxo_3", "cls": "Bruxo", "slug": "bruxo", "slot": 3, "ult": True, "n": "Apocalipse Abissal", "short": "Apocalipse", "cost": 75, "cd": 21.0, "dmg": 28.0, "type": "ULT · Ruptura Void + Wither II", "color": "#a855f7", "anim": "dark_invocation"},
    {"id": "mago_1", "cls": "Mago", "slug": "mago", "slot": 1, "ult": False, "n": "Bola de Fogo", "short": "Fogo", "cost": 30, "cd": 6.0, "dmg": 12.0, "type": "Explosão + Fogo 4s", "color": "#38bdf8", "anim": "arcane_cast"},
    {"id": "mago_2", "cls": "Mago", "slug": "mago", "slot": 2, "ult": False, "n": "Nova Arcana", "short": "Nova", "cost": 45, "cd": 12.0, "dmg": 16.0, "type": "Onda Radial 7.5m", "color": "#0284c7", "anim": "arcane_cast"},
    {"id": "mago_3", "cls": "Mago", "slug": "mago", "slot": 3, "ult": True, "n": "Meteoro Astral", "short": "Meteoro", "cost": 80, "cd": 22.0, "dmg": 32.0, "type": "ULT · Impacto Estelar AoE", "color": "#38bdf8", "anim": "ultimate_ascension"},
    {"id": "paladino_1", "cls": "Paladino", "slug": "paladino", "slot": 1, "ult": False, "n": "Cura Sagrada", "short": "Cura", "cost": 25, "cd": 8.0, "dmg": 0.0, "heal": 8.0, "type": "Cura Aliados + Absorção", "color": "#fde047", "anim": "holy_blessing"},
    {"id": "paladino_2", "cls": "Paladino", "slug": "paladino", "slot": 2, "ult": False, "n": "Julgamento Divino", "short": "Julgam.", "cost": 35, "cd": 10.0, "dmg": 14.0, "type": "AoE Radiante + Resist.", "color": "#eab308", "anim": "holy_blessing"},
    {"id": "paladino_3", "cls": "Paladino", "slug": "paladino", "slot": 3, "ult": True, "n": "Santuário Celestial", "short": "Santuário", "cost": 70, "cd": 21.0, "dmg": 18.0, "heal": 14.0, "type": "ULT · Cúpula Sagrada + Cura/AoE", "color": "#fde047", "anim": "holy_blessing"},
    {"id": "vampiro_1", "cls": "Vampiro", "slug": "vampiro", "slot": 1, "ult": False, "n": "Dreno de Vida", "short": "Sangue", "cost": 20, "cd": 6.0, "dmg": 10.5, "type": "Roubo de Vida AoE", "color": "#f43f5e", "anim": "crimson_lunge"},
    {"id": "vampiro_2", "cls": "Vampiro", "slug": "vampiro", "slot": 2, "ult": False, "n": "Chuva Carmesim", "short": "Carmes.", "cost": 40, "cd": 11.0, "dmg": 15.0, "type": "Nova + Vel. II + Invis.", "color": "#be123c", "anim": "crimson_lunge"},
    {"id": "vampiro_3", "cls": "Vampiro", "slug": "vampiro", "slot": 3, "ult": True, "n": "Senhor do Sangue", "short": "Sg. Sangue", "cost": 70, "cd": 20.0, "dmg": 25.0, "type": "ULT · Tempestade Carmesim + Lifesteal", "color": "#f43f5e", "anim": "crimson_lunge"},
    {"id": "bardo_1", "cls": "Bardo", "slug": "bardo", "slot": 1, "ult": False, "n": "Canção Curadora", "short": "Canção", "cost": 25, "cd": 8.0, "dmg": 0.0, "heal": 6.0, "type": "Cura + Regen + Vel. II", "color": "#2dd4bf", "anim": "bard_symphony"},
    {"id": "bardo_2", "cls": "Bardo", "slug": "bardo", "slot": 2, "ult": False, "n": "Sinfonia de Guerra", "short": "Sinfon.", "cost": 35, "cd": 11.0, "dmg": 12.5, "type": "Sônico AoE + Força II", "color": "#0d9488", "anim": "bard_symphony"},
    {"id": "bardo_3", "cls": "Bardo", "slug": "bardo", "slot": 3, "ult": True, "n": "Ópera do Destino", "short": "Ópera", "cost": 70, "cd": 21.0, "dmg": 22.0, "heal": 12.0, "type": "ULT · Grande Sinfonia + Buffs Grupo", "color": "#2dd4bf", "anim": "bard_symphony"},
    {"id": "arqueiro_1", "cls": "Arqueiro", "slug": "arqueiro", "slot": 1, "ult": False, "n": "Chuva de Flechas", "short": "Flechas", "cost": 25, "cd": 7.0, "dmg": 9.0, "type": "8 Flechas + Crítico", "color": "#4ade80", "anim": "archer_volley"},
    {"id": "arqueiro_2", "cls": "Arqueiro", "slug": "arqueiro", "slot": 2, "ult": False, "n": "Passo Sombra", "short": "Passo", "cost": 20, "cd": 7.0, "dmg": 0.0, "type": "Dash + Vel. II + Força", "color": "#16a34a", "anim": "shadow_strike"},
    {"id": "arqueiro_3", "cls": "Arqueiro", "slug": "arqueiro", "slot": 3, "ult": True, "n": "Tempestade Estelar", "short": "Estelar", "cost": 70, "cd": 20.0, "dmg": 24.0, "type": "ULT · Saraivada Estelar AoE", "color": "#4ade80", "anim": "archer_volley"},
    {"id": "assassino_1", "cls": "Assassino", "slug": "assassino", "slot": 1, "ult": False, "n": "Corte Silencioso", "short": "Corte", "cost": 25, "cd": 6.5, "dmg": 13.5, "type": "Dash Letal + Crítico", "color": "#94a3b8", "anim": "shadow_strike"},
    {"id": "assassino_2", "cls": "Assassino", "slug": "assassino", "slot": 2, "ult": False, "n": "Chuva de Adagas", "short": "Adagas", "cost": 40, "cd": 11.0, "dmg": 12.0, "type": "Veneno II + Invis. + Vel.", "color": "#475569", "anim": "shadow_strike"},
    {"id": "assassino_3", "cls": "Assassino", "slug": "assassino", "slot": 3, "ult": True, "n": "Dança das Mil Lâminas", "short": "Mil Lâminas", "cost": 70, "cd": 20.0, "dmg": 30.0, "type": "ULT · Execução Sombria Crítica", "color": "#c084fc", "anim": "shadow_strike"},
]

# Exatamente os 4 ramos × 6 tiers = 24 nós de SkillTree.java (v4.3)
TREE_BRANCHES = [
    {"id": "COMBAT", "name": "Fúria Bélica", "color": "#ef4444"},
    {"id": "ARCANE", "name": "Fluxo Astral", "color": "#38bdf8"},
    {"id": "GUARDIAN", "name": "Bastião Imortal", "color": "#f59e0b"},
    {"id": "HUNTER", "name": "Senda do Caçador", "color": "#10b981"},
]

TREE_NODES = [
    # COMBAT (Fúria Bélica)
    {"id": "sharp_blade", "branch": "COMBAT", "tier": 1, "maxRank": 5, "req": 0, "name": "Lâmina Afiada", "bonus": "+4% dano arma / rank", "desc": "Aumenta o dano corpo-a-corpo e de armas."},
    {"id": "crit_chance", "branch": "COMBAT", "tier": 2, "maxRank": 5, "req": 2, "name": "Golpe Crítico", "bonus": "+5% chance crítico / rank", "desc": "Aumenta chance de acerto crítico."},
    {"id": "devastating_blow", "branch": "COMBAT", "tier": 3, "maxRank": 3, "req": 5, "name": "Golpe Devastador", "bonus": "+15% dano crít. & KB res / rank", "desc": "Críticos mais fortes e resistência a repulsão."},
    {"id": "battle_frenzy", "branch": "COMBAT", "tier": 4, "maxRank": 3, "req": 8, "name": "Frenesi Bélico", "bonus": "+6% vel. ataque / rank", "desc": "Golpes mais rápidos em combate."},
    {"id": "bloodlust", "branch": "COMBAT", "tier": 5, "maxRank": 3, "req": 11, "name": "Sede de Sangue", "bonus": "+3% roubo de vida / rank", "desc": "Cura uma fração do dano causado."},
    {"id": "class_ultimate", "branch": "COMBAT", "tier": 6, "maxRank": 1, "req": 14, "name": "Ultimate de Classe", "bonus": "★ Libera Ultimates T3 + 10% Dano", "desc": "Desbloqueia ⚡3 [V] em sobrevivência e +10% dano total."},
    # ARCANE (Fluxo Astral)
    {"id": "astral_reservoir", "branch": "ARCANE", "tier": 1, "maxRank": 5, "req": 0, "name": "Reservatório Astral", "bonus": "+20 Mana Máx / rank", "desc": "Expande a reserva de mana máxima."},
    {"id": "ethereal_meditation", "branch": "ARCANE", "tier": 2, "maxRank": 5, "req": 2, "name": "Meditação Etérea", "bonus": "+15% regen mana / rank", "desc": "Acelera a regeneração contínua de mana."},
    {"id": "mystic_power", "branch": "ARCANE", "tier": 3, "maxRank": 5, "req": 5, "name": "Poder Místico", "bonus": "+6% dano skills/cajados / rank", "desc": "Potencializa magias, cajados, varinhas e liras."},
    {"id": "runic_haste", "branch": "ARCANE", "tier": 4, "maxRank": 3, "req": 8, "name": "Pressa Rúnica", "bonus": "-7% recarga / rank", "desc": "Reduz cooldown das 24 habilidades."},
    {"id": "arcane_economy", "branch": "ARCANE", "tier": 5, "maxRank": 3, "req": 11, "name": "Economia Arcana", "bonus": "-8% custo mana / rank", "desc": "Reduz gasto de mana em skills e cajados."},
    {"id": "cosmic_resonance", "branch": "ARCANE", "tier": 6, "maxRank": 1, "req": 14, "name": "Ressonância Cósmica", "bonus": "★ 30% reembolsa 50% MP + Nova", "desc": "Chance de reembolsar metade da mana e disparar Nova Arcana."},
    # GUARDIAN (Bastião Imortal)
    {"id": "titan_blood", "branch": "GUARDIAN", "tier": 1, "maxRank": 5, "req": 0, "name": "Sangue de Titã", "bonus": "+4 HP Máx / rank", "desc": "Aumenta a vida máxima do herói."},
    {"id": "adamant_skin", "branch": "GUARDIAN", "tier": 2, "maxRank": 5, "req": 2, "name": "Pele de Adamante", "bonus": "+1.5 Arm. & +0.5 Tough / rank", "desc": "Defesa e dureza adicionais permanentes."},
    {"id": "elemental_shield", "branch": "GUARDIAN", "tier": 3, "maxRank": 3, "req": 5, "name": "Escudo Elemental", "bonus": "-10% dano fogo/magia/wither / rank", "desc": "Mitiga dano elemental e explosões."},
    {"id": "vital_regen", "branch": "GUARDIAN", "tier": 4, "maxRank": 3, "req": 8, "name": "Regeneração Vital", "bonus": "+0.5 HP/2.5s / rank", "desc": "Cura passiva contínua em batalha."},
    {"id": "runic_thorns", "branch": "GUARDIAN", "tier": 5, "maxRank": 3, "req": 11, "name": "Espinhos Rúnicos", "bonus": "Reflete 12% melee / rank", "desc": "Devolve dano aos atacantes corpo-a-corpo."},
    {"id": "phoenix_aegis", "branch": "GUARDIAN", "tier": 6, "maxRank": 1, "req": 14, "name": "Égide da Fênix", "bonus": "★ Evita morte (180s) · 40% HP", "desc": "Restaura 40% HP + Absorção IV + explosão dourada."},
    # HUNTER (Senda do Caçador)
    {"id": "wind_steps", "branch": "HUNTER", "tier": 1, "maxRank": 5, "req": 0, "name": "Passos do Vento", "bonus": "+4% vel. movimento / rank", "desc": "Maior mobilidade no campo de batalha."},
    {"id": "shadow_reflex", "branch": "HUNTER", "tier": 2, "maxRank": 3, "req": 2, "name": "Reflexo Sombrio", "bonus": "+5% esquiva / rank", "desc": "Chance de desviar completamente de golpes."},
    {"id": "master_hunter", "branch": "HUNTER", "tier": 3, "maxRank": 3, "req": 5, "name": "Caçador Mestre", "bonus": "+15% XP RPG / rank", "desc": "Acelera a evolução de nível."},
    {"id": "explorer_fortune", "branch": "HUNTER", "tier": 4, "maxRank": 3, "req": 8, "name": "Fortuna Explorador", "bonus": "+12% drops bônus / rank", "desc": "Aumenta chance de saques extras."},
    {"id": "runesmith_blessing", "branch": "HUNTER", "tier": 5, "maxRank": 3, "req": 11, "name": "Bênção do Ferreiro", "bonus": "+4% chance Martelo Rúnico / rank", "desc": "Soma +4/+8/+12% na chance real de reforja!"},
    {"id": "realm_sovereign", "branch": "HUNTER", "tier": 6, "maxRank": 1, "req": 14, "name": "Soberano dos Reinos", "bonus": "★ -50% queda + NV + -1 peça Set", "desc": "Visão Noturna, -50% dano queda e -1 peça p/ conjunto completo (mín. 2)."},
]

# Exatamente a tabela de ReforgeSystem.java (v4.2/v4.3)
REFORGE_TABLE = [
    {"from": 0, "to": 1, "title": "Incomum", "color": "#4ade80", "chance": 95, "xp": 100, "mat1": "2× Âmbar", "mat2": "2× Carne Podre", "origin": "Overworld"},
    {"from": 1, "to": 2, "title": "Raro", "color": "#60a5fa", "chance": 80, "xp": 200, "mat1": "2× Lingote de Aço", "mat2": "2× Osso", "origin": "Overworld"},
    {"from": 2, "to": 3, "title": "Épico", "color": "#c084fc", "chance": 65, "xp": 350, "mat1": "2× Lingote de Mithril", "mat2": "2× Estilhaço de Ignis", "origin": "Umbra Pyra"},
    {"from": 3, "to": 4, "title": "Lendário", "color": "#fbbf24", "chance": 45, "xp": 550, "mat1": "2× Lingote de Adamantita", "mat2": "2× Essência de Éter", "origin": "Éter Celeste"},
    {"from": 4, "to": 5, "title": "MÍTICO", "color": "#f472b6", "chance": 28, "xp": 850, "mat1": "2× Lingote de Ignis", "mat2": "1× Selo do Eclipse", "origin": "Drop de Chefe"},
]

ARMOR_SETS_JSON = json.dumps(ARMOR_SETS, ensure_ascii=False)
ARMOR_META_JSON = json.dumps(ARMOR_META, ensure_ascii=False)
WEP_ICONS_JSON = json.dumps(WEP_ICONS, ensure_ascii=False)
WEP_META_JSON = json.dumps(WEP_META, ensure_ascii=False)
SKILLS_24_JSON = json.dumps(SKILLS_24, ensure_ascii=False)
TREE_BRANCHES_JSON = json.dumps(TREE_BRANCHES, ensure_ascii=False)
TREE_NODES_JSON = json.dumps(TREE_NODES, ensure_ascii=False)
REFORGE_TABLE_JSON = json.dumps(REFORGE_TABLE, ensure_ascii=False)

HTML = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Aetheria RPG v4.0.1 — Umbra Pyra, Bosses 3D &amp; Quick-Cast Nativo | Companion App</title>
<style>
:root{--bg:#080c1a;--card:#12182d;--card2:#18203c;--line:#2a3a68;--txt:#eef3ff;--dim:#9fb2d4;--gold:#ffd23c;--cyan:#6ee7ff;--violet:#c084fc;--green:#4ade80;--red:#fb7185;--orange:#fb923c}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font:15.5px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:radial-gradient(1200px 650px at 50% -10%,#203060,var(--bg));color:var(--txt)}
.wrap{max-width:1140px;margin:auto;padding:0 16px 72px}
nav{position:sticky;top:0;z-index:20;background:rgba(8,12,26,.92);backdrop-filter:blur(10px);border-bottom:1px solid var(--line);display:flex;gap:6px;flex-wrap:wrap;align-items:center;padding:10px 16px}
nav a{color:var(--dim);text-decoration:none;padding:5px 10px;border-radius:8px;font-size:.9em;font-weight:500}
nav a:hover{background:#1b264b;color:#fff}
nav input{margin-left:auto;background:#0b1022;color:var(--txt);border:1px solid var(--line);border-radius:9px;padding:7px 12px;min-width:185px}
header{text-align:center;padding:32px 0 10px}
header img{width:132px;height:132px;image-rendering:pixelated;border-radius:18px;border:2px solid var(--gold);box-shadow:0 0 32px rgba(255,210,60,.22)}
.badge-hero{display:inline-block;margin-top:10px;background:linear-gradient(90deg,#7c3aed,#0ea5e9,#f97316);color:#fff;padding:4px 14px;border-radius:999px;font-size:.82em;font-weight:700;letter-spacing:.05em}
h1{margin:.35em 0 .1em;font-size:2.35em;letter-spacing:.05em}
h2{margin:2.1em 0 .65em;border-bottom:1px solid var(--line);padding-bottom:.32em;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.sub{color:var(--dim)}
.stats{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin:16px 0}
.stat{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:9px 16px;min-width:100px}
.stat b{display:block;font-size:1.5em;color:var(--cyan)}
.grid-feat{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:14px 0}
.feat{background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:14px;padding:15px}
.feat h3{margin:0 0 6px;color:var(--gold);font-size:1.05em}
.ios-box{background:linear-gradient(180deg,#162044,#101730);border:1px solid var(--cyan);border-radius:16px;padding:18px;margin:14px 0}
.realm-box{background:linear-gradient(180deg,#171a3a,#0e1328);border:1px solid var(--violet);border-radius:16px;padding:18px;margin:14px 0}
.realm-card{display:grid;grid-template-columns:1.2fr 1fr;gap:16px;align-items:start}
@media(max-width:740px){.realm-card{grid-template-columns:1fr}}
.realm-pill{display:inline-block;padding:2px 10px;border-radius:999px;font-size:.8em;font-weight:700;margin-right:6px;background:#0b1022;border:1px solid var(--line);color:var(--cyan)}
.realm-meta{background:#0b1022;border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.realm-meta ul{margin:6px 0 0;padding-left:18px}
.mobile-box{background:linear-gradient(180deg,#13233b,#0d1528);border:1px solid var(--green);border-radius:16px;padding:18px;margin:14px 0}
.hud-mock{background:#090d1c;border:2px solid var(--cyan);border-radius:12px;padding:12px 14px;font-family:ui-monospace,Consolas,monospace;font-size:.86em;max-width:340px;box-shadow:0 8px 24px rgba(0,0,0,.4)}
.hud-mock .bar{height:8px;border-radius:99px;background:#1c2544;overflow:hidden;margin:4px 0 7px}
.hud-mock .bar i{display:block;height:100%}
.alert-fix{background:rgba(74,222,128,.1);border-left:4px solid var(--green);padding:12px 14px;border-radius:8px;margin:10px 0}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}
.chip{background:#0b1022;color:var(--dim);border:1px solid var(--line);border-radius:999px;padding:6px 14px;cursor:pointer;font-size:.9em}
.chip.on{background:var(--cyan);color:#041b29;font-weight:700;border-color:var(--cyan)}
.panel{display:none;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}.panel.on{display:block}
.sim-grid{display:grid;grid-template-columns:300px 1fr;gap:18px;background:var(--card);border:1px solid var(--violet);border-radius:16px;padding:18px}
@media(max-width:860px){.sim-grid{grid-template-columns:1fr}}
.sim-preview{background:radial-gradient(circle at 50% 32%,#2c2258,#090e1f 78%);border:1px solid var(--line);border-radius:14px;padding:14px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:8px}
.sim-stage{position:relative;width:100%;max-width:268px;aspect-ratio:180/220;border-radius:12px;border:1px solid #2b3b6e;background:radial-gradient(ellipse at 50% 82%,rgba(110,231,255,.16),transparent 62%),linear-gradient(180deg,#0c1328,#141d3c);overflow:hidden;touch-action:none;cursor:grab}
.sim-stage:active{cursor:grabbing}
.sim-stage canvas{width:100%;height:100%;image-rendering:pixelated;display:block}
.sim-stage-hint{position:absolute;bottom:6px;left:0;right:0;font-size:.72em;color:rgba(238,243,255,.68);pointer-events:none;text-shadow:0 1px 3px #000}
.sim-rot-bar{display:flex;align-items:center;gap:8px;width:100%;font-size:.8em;color:var(--dim)}
.sim-rot-bar input[type=range]{flex:1;accent-color:var(--cyan)}
.sim-mini-btn{background:#121b38;color:var(--cyan);border:1px solid var(--line);border-radius:8px;padding:4px 9px;font-size:.82em;cursor:pointer;font-weight:600;white-space:nowrap}
.sim-mini-btn.on,.sim-mini-btn:hover{background:var(--cyan);color:#041b29;border-color:var(--cyan)}
.qc-row{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;width:100%;margin-top:4px}
.qc-badge{background:#0b1022;border:2px solid var(--gold);border-radius:10px;padding:6px 5px;text-align:center;box-shadow:0 4px 14px rgba(0,0,0,.35);min-width:0}
.qc-badge.q2{border-color:var(--violet)}
.qc-badge.q3{border-color:var(--red);background:linear-gradient(180deg,#2a1020,#0b1022)}
.qc-badge .qc-top{font-size:.69em;font-weight:800;color:var(--gold);display:flex;justify-content:space-between;align-items:center}
.qc-badge.q2 .qc-top{color:var(--violet)}
.qc-badge.q3 .qc-top{color:var(--red)}
.qc-badge .qc-name{font-size:.76em;font-weight:700;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:2px 0}
.qc-badge .qc-meta{font-size:.66em;color:var(--dim)}
.tree-box{background:linear-gradient(180deg,#121a36,#090e1f);border:1px solid var(--cyan);border-radius:12px;padding:12px 14px;margin:12px 0}
.tree-head{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:8px}
.tree-pts{display:inline-flex;align-items:center;gap:6px;padding:4px 11px;border-radius:999px;background:#0b1022;border:1px solid var(--gold);color:var(--gold);font-weight:800;font-size:.86em}
.tree-pts.over{border-color:var(--red);color:var(--red)}
.tree-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
@media(max-width:740px){.tree-grid{grid-template-columns:repeat(2,1fr)}}
.tree-col{background:#0b1022;border:1px solid var(--line);border-radius:10px;padding:8px;display:flex;flex-direction:column;gap:5px}
.tree-col-hdr{font-size:.78em;font-weight:800;text-align:center;padding:3px 6px;border-radius:6px;background:#131b35;display:flex;justify-content:space-between;align-items:center}
.tree-node{border:1px solid #2a3458;border-radius:8px;padding:6px 7px;background:#10172d;color:var(--dim);text-align:left;cursor:pointer;transition:transform .1s,border-color .15s,background .15s;position:relative;font-family:inherit;font-size:.74em;line-height:1.25}
.tree-node:hover{transform:translateY(-1px);border-color:var(--cyan)}
.tree-node.avail{border-color:rgba(110,231,255,.55);color:var(--txt);background:#12203b}
.tree-node.invested{border-color:var(--cyan);color:#fff;background:rgba(14,165,233,.16)}
.tree-node.maxed{border-color:var(--gold);color:#fff;background:rgba(255,210,60,.14);box-shadow:0 0 10px rgba(255,210,60,.16)}
.tree-node.keystone{border-width:2px;margin-top:2px}
.tree-node.locked{opacity:.56}
.tree-node .tn-top{display:flex;justify-content:space-between;gap:4px;font-weight:700}
.tree-node .tn-rank{font-size:.9em;color:var(--gold);white-space:nowrap}
.tree-node .tn-bonus{font-size:.86em;color:var(--cyan);margin-top:2px}
.tree-node .tn-req{font-size:.78em;color:var(--dim);margin-top:2px}
.sim-controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px;margin-bottom:12px}
.sim-controls label{display:flex;flex-direction:column;gap:4px;font-size:.84em;color:var(--dim)}
.sim-controls select,.sim-controls input[type=range]{background:#0b1022;color:var(--txt);border:1px solid var(--line);border-radius:8px;padding:7px 10px;font-size:.96em}
.sim-armor-traits{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0}
@media(max-width:600px){.sim-armor-traits{grid-template-columns:1fr}}
.trait-box{border-radius:10px;padding:9px 11px;font-size:.88em;border:1px solid var(--line);background:#0b1022}
.trait-box.buff{border-color:rgba(74,222,128,.5);background:rgba(74,222,128,.07)}
.trait-box.debuff{border-color:rgba(251,113,133,.5);background:rgba(251,113,133,.07)}
.trait-box b{display:block;font-size:.8em;margin-bottom:2px}
.trait-box.buff b{color:var(--green)}
.trait-box.debuff b{color:var(--red)}
.trait-full{font-size:.82em;color:var(--gold);margin:-4px 0 10px}
.sim-kpis{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}
.kpi{background:#0b1022;border:1px solid var(--line);border-radius:10px;padding:8px 11px;flex:1;min-width:110px}
.kpi span{display:block;font-size:.76em;color:var(--dim)}
.kpi strong{font-size:1.12em;color:var(--gold)}
.reforge-box{background:linear-gradient(180deg,#161b36,#0c1022);border:1px solid var(--orange);border-radius:12px;padding:12px 14px;margin:12px 0}
.reforge-head{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:8px}
.reforge-actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.btn-reforge{background:linear-gradient(90deg,#f59e0b,#f97316);color:#1a0d00;border:none;border-radius:9px;padding:8px 14px;font-weight:800;cursor:pointer;font-size:.9em;transition:transform .12s}
.btn-reforge:hover{transform:translateY(-1px)}
.btn-reforge:disabled{opacity:.45;cursor:not-allowed;transform:none}
.btn-reset{background:#18203c;color:var(--dim);border:1px solid var(--line);border-radius:9px;padding:7px 12px;font-weight:600;cursor:pointer;font-size:.85em}
.btn-reset:hover{color:#fff;border-color:var(--cyan)}
.reforge-msg{margin:8px 0;padding:8px 10px;border-radius:8px;font-size:.86em;background:#090d1c;border-left:4px solid var(--line);min-height:36px;display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
.reforge-msg.ok{border-color:var(--green);background:rgba(74,222,128,.11);color:#bbf7d0;animation:rfPulse .45s ease}
.reforge-msg.fail{border-color:var(--red);background:rgba(251,113,133,.12);color:#fecdd3;animation:rfShake .35s ease}
@keyframes rfPulse{0%{transform:scale(.98);box-shadow:0 0 0 0 rgba(74,222,128,.6)}50%{transform:scale(1.01);box-shadow:0 0 18px rgba(74,222,128,.35)}100%{transform:scale(1)}}
@keyframes rfShake{0%,100%{transform:translateX(0)}25%{transform:translateX(-5px)}50%{transform:translateX(5px)}75%{transform:translateX(-3px)}}
.reforge-tbl{font-size:.82em;margin-top:6px}
.reforge-tbl tr.rf-cur{background:rgba(251,146,60,.16);outline:1px solid var(--orange)}
.reforge-tbl tr.rf-done td{opacity:.6}
.skill-tag{display:inline-block;padding:1px 7px;border-radius:999px;font-size:.74em;font-weight:800;margin-left:4px;background:#1a2444;border:1px solid var(--line);color:var(--cyan)}
.skill-tag.r1{background:rgba(255,210,60,.18);border-color:var(--gold);color:var(--gold)}
.skill-tag.r2{background:rgba(192,132,252,.18);border-color:var(--violet);color:var(--violet)}
.skill-tag.r3{background:rgba(251,113,133,.20);border-color:var(--red);color:var(--red)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(154px,1fr));gap:12px}
.card,.card2{background:var(--card);border:1px solid var(--line);border-radius:13px;color:var(--txt)}
.card{padding:14px 10px;display:flex;flex-direction:column;gap:5px;align-items:center;cursor:pointer;text-align:center;transition:transform .14s,border-color .14s}
.card:hover{border-color:var(--cyan);transform:translateY(-2px)}
.card img{width:72px;height:72px;image-rendering:pixelated;object-fit:contain}
.card span{color:var(--dim);font-size:.76em;word-break:break-all}
.card2{display:flex;gap:16px;padding:16px;margin:12px 0;align-items:flex-start}
@media(max-width:600px){.card2{flex-direction:column;align-items:center}}
.card2 img{width:146px;height:146px;image-rendering:pixelated;object-fit:contain}
.boss{border-color:#9333ea;background:linear-gradient(180deg,#231338,var(--card))}
table{border-collapse:collapse;margin:8px 0;width:100%}td,th{border:1px solid var(--line);padding:6px 10px;text-align:left}th{background:#0b1022}
.ult{background:var(--gold);color:#2c1d00;border-radius:999px;padding:1px 9px;font-size:.78em;font-weight:800}
.recipe{display:flex;gap:14px;align-items:flex-start;margin-top:10px;flex-wrap:wrap}
.pat{display:grid;gap:2px;font-family:monospace}.pat span{background:#0b1022;border:1px solid var(--line);border-radius:4px;padding:2px 8px;white-space:pre}
.hotmap{position:relative;max-width:540px;margin:auto}
.hotmap img{width:100%;image-rendering:pixelated;border-radius:12px;border:1px solid var(--line)}
.hot{position:absolute;width:28px;height:28px;border-radius:50%;border:2px solid #fff;background:#e03131;color:#fff;font-weight:700;cursor:pointer;transform:translate(-50%,-50%)}
.hot.gold{background:#d9a400}.hot.cyan{background:#1593b8}.hot.violet{background:#8b5cf6}
dialog{background:var(--card);color:var(--txt);border:1px solid var(--cyan);border-radius:16px;max-width:560px;width:92vw;padding:20px}
dialog::backdrop{background:rgba(0,0,0,.74)}
dialog img{width:124px;height:124px;image-rendering:pixelated;display:block;margin:auto}
dialog .x{float:right;background:none;border:1px solid var(--line);color:var(--txt);border-radius:8px;cursor:pointer;padding:5px 12px}
code,pre{background:#0b1022;border:1px solid var(--line);border-radius:6px;font-family:ui-monospace,Consolas,monospace}
code{padding:1px 6px}pre{padding:10px 12px;overflow-x:auto;font-size:.88em}
footer{color:var(--dim);text-align:center;margin-top:3em;font-size:.88em}
.hidden{display:none!important}
img{image-rendering:pixelated}
</style></head><body>
<nav>
  <a href="#reinos">🌌 4 Reinos</a>
  <a href="#mobile-v4">📱 Mobile v4.0</a>
  <a href="#android">📱 Android</a>
  <a href="#ios">📲 iOS</a>
  <a href="#java">☕ Java (Fabric)</a>
  <a href="#simulador">🧪 Simulador 3D</a>
  <a href="#sistemas">🎓 Sistemas &amp; Árvore</a>
  <a href="#creditos">📚 Créditos</a>
  <a href="#java">☕ Java/Fabric</a>
  <a href="#chefes">🏆 4 Bosses 3D</a>
  <a href="#catalogo">🎒 Catálogo</a>
  <a href="#mapa">🧭 Mapa</a>
  <input id="busca" type="search" placeholder="Buscar item, dimensão, chefe...">
</nav>
<div class="wrap">
<header>
  <img src="%%POSTER%%" alt="Ícone Aetheria RPG v4.0.1">
  <div><span class="badge-hero">v4.0.1 — UMBRA PYRA · 4 BOSSES 3D · ITENS 3D 32×32 · QUICK-CAST NATIVO</span></div>
  <h1>AETHERIA RPG v4.0.1</h1>
  <p class="sub">Addon completo para Minecraft Bedrock 1.21.90+ — Script API 2.0.0 estável (zero Beta APIs, zero <code>runCommandAsync</code>), com Remake do Nether <b>Umbra Pyra</b> (8 blocos, 4 features naturais, 3 monstros nativos, catedral abobadada), Éter Celeste &amp; Abismo Estelar em <code>BlockVolume</code>, 4 Bosses 3D não-humanoides (34–37 cubos, 256×256 + poderes telegrafados), 19 itens 3D handheld 32×32 e botões Quick-Cast nativos compactos empilhados na vertical no canto inferior direito, sem Cheats.</p>
  <div class="stats">
    <div class="stat"><b data-count="%%NITEMS%%">0</b>itens</div>
    <div class="stat"><b data-count="%%NBLOCKS%%">0</b>blocos</div>
    <div class="stat"><b data-count="24">0</b>sets 3D</div>
    <div class="stat"><b data-count="%%NENTS%%">0</b>entidades</div>
    <div class="stat"><b data-count="%%NRECS%%">0</b>receitas</div>
    <div class="stat"><b data-count="4">0</b>reinos</div>
    <div class="stat"><b data-count="%%NBOSSES%%">0</b>chefões</div>
  </div>
</header>

<h2 id="reinos">🌌 Explorador dos 4 Reinos &amp; Dimensões</h2>
<div class="realm-box">
  <p class="sub" style="margin-top:0">Viaje instantaneamente entre os 4 Reinos usando o <b>Orbe dos Reinos</b> (<code>aetheria:dimensional_compass</code>) ou interagindo com um <b>Núcleo de Portal Dimensional</b> físico (<code>aetheria:portal_core_block</code>) colocado na sua base!</p>
  <div class="chips" id="realmTabs">
    <button class="chip on" data-realm="0">🌍 Reino de Aetheria (Nv 1+)</button>
    <button class="chip" data-realm="1">🔥 Umbra Pyra — Nether Remake (Nv 5+)</button>
    <button class="chip" data-realm="2">☁✨ Éter Celeste (Nv 8+)</button>
    <button class="chip" data-realm="3">🌌 Abismo Estelar (Nv 12+)</button>
  </div>

  <div class="panel on" data-realmpanel="0">
    <div class="realm-card">
      <div>
        <h3 style="margin:0 0 8px;color:var(--green)">🌍 Reino de Aetheria (Overworld — Nv 1+)</h3>
        <span class="realm-pill">Dimensão: Overworld</span><span class="realm-pill">Nível 1+</span>
        <p>O ponto de partida da sua jornada. Explore a <b>Vila Inicial</b> com o Ancião Rowan, a Mercadora Mira e o Treinador Kael, minere <b>Âmbar</b>, <b>Aço Rochoso</b>, <b>Mithril</b> e <b>Adamantita</b>, abra <b>Fendas Arcanas</b> de 5 ondas e enfrente os primeiros guardiões do mundo.</p>
      </div>
      <div class="realm-meta">
        <b>Destaques do Reino</b>
        <ul>
          <li><b>Minérios:</b> Âmbar, Aço Rochoso, Mithril e Adamantita</li>
          <li><b>Eventos:</b> Fenda Arcana (5 ondas) &amp; Lua Sangrenta</li>
          <li><b>Chefões:</b> Golem Ancestral (Nv 3+) e Rainha Sombria (Nv 8+)</li>
          <li><b>Acesso:</b> Spawn natural / Mapa de Aetheria / Orbe dos Reinos</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="panel" data-realmpanel="1">
    <div class="realm-card">
      <div>
        <h3 style="margin:0 0 8px;color:var(--orange)">🔥 Umbra Pyra — Remake Completo do Nether (Nv 5+)</h3>
        <span class="realm-pill">Dimensão: Nether</span><span class="realm-pill">BlockVolume Catedral</span><span class="realm-pill">Nível 5+</span>
        <p>O Nether foi completamente remodelado em <b>Umbra Pyra</b>! Geração natural com <b>4 features &amp; feature_rules</b> (<code>ash_crust</code>, <code>soul_magma_crystal</code>, <code>ignis_ore</code>, <code>pyra_obsidian</code>), <b>3 monstros com spawn natural</b> na superfície e subsolo, e uma <b>Catedral Abobadada à prova de subsolo</b> escavada com <code>BlockVolume</code> + <code>fillBlocks</code> (8 pilares, braseiros de fogo azul das almas, altar central e 4 corredores de saída) onde aguarda <b>Ignaroth, Balrog Dracônico das Cinzas (37 cubos 3D, 650 HP)</b>!</p>
      </div>
      <div class="realm-meta">
        <b>Destaques de Umbra Pyra (v4.0)</b>
        <ul>
          <li><b>Blocos &amp; Features Naturais (4):</b> Crosta de Cinzas, Cristal de Magma das Almas, Minério de Ignis e Obsidiana de Pyra</li>
          <li><b>Monstros Nativos (3 spawn_rules):</b> Demônio das Brasas, <b>Rastejador de Magma</b> (6 patas) e <b>Ceifador de Almas</b> (flutuante)</li>
          <li><b>Estrutura:</b> Catedral Abobadada via <code>BlockVolume</code> (zero <code>runCommandAsync</code>)</li>
          <li><b>Chefão 3D (37 cubos · 650 HP):</b> Ignaroth — dropa a <b>Espada Infernal de Ignis 3D</b>!</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="panel" data-realmpanel="2">
    <div class="realm-card">
      <div>
        <h3 style="margin:0 0 8px;color:var(--cyan)">☁✨ Éter Celeste — Arquipélago Flutuante BlockVolume (Nv 8+)</h3>
        <span class="realm-pill">4 Ilhas Cônicas Invertidas</span><span class="realm-pill">BlockVolume</span><span class="realm-pill">Nível 8+</span>
        <p>Reconstruído com <b><code>BlockVolume</code> + <code>dim.fillBlocks</code> fatiado por tick</b> para gerar sem travamentos! Explore <b>4 ilhas flutuantes cônicas invertidas</b> conectadas por <b>pontes em arco</b>, dominadas pela <b>Árvore Gigante de Cristal Âmbar</b> e pilares cristalinos, com gravidade etérea leve, resgate automático anti-queda e <b>Sentinelas Celestes</b>.</p>
      </div>
      <div class="realm-meta">
        <b>Destaques do Éter Celeste (v4.0)</b>
        <ul>
          <li><b>Geografia:</b> 4 ilhas cônicas invertidas, pontes em arco, Árvore de Cristal Âmbar e pilares</li>
          <li><b>Minério exclusivo:</b> Minério de Éter → Essência de Éter</li>
          <li><b>Guardiãs:</b> Sentinelas Celestes (<code>aether_valkyrie</code>) com spawn seguro <code>findOpenSpot</code></li>
          <li><b>Relíquias:</b> <b>Lança Astral 3D</b> &amp; <b>Manto Alado</b> (planagem suave!)</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="panel" data-realmpanel="3">
    <div class="realm-card">
      <div>
        <h3 style="margin:0 0 8px;color:var(--violet)">🌌 Abismo Estelar — Cidadela Estelar do Vazio (Nv 12+)</h3>
        <span class="realm-pill">Dimensão: End Exterior</span><span class="realm-pill">BlockVolume</span><span class="realm-pill">Nível 12+</span>
        <p>O endgame absoluto de Aetheria RPG v4.0.1! A <b>Cidadela Estelar do Vazio</b> é construída via <code>BlockVolume</code> com <b>4 bastiões externos</b> em formato de estrela e arena central onde o <b>Ophanim do Eclipse (36 cubos 3D, 820 HP)</b> comanda anéis oculares contrarrotativos e poderes telegrafados pela lendária <b>Lâmina Celestial 3D</b>.</p>
      </div>
      <div class="realm-meta">
        <b>Destaques do Abismo Estelar (v4.0)</b>
        <ul>
          <li><b>Estrutura:</b> Cidadela Estelar do Vazio (4 bastiões + arena central)</li>
          <li><b>Inimigo:</b> Espectro do Vazio (<code>void_wraith</code>)</li>
          <li><b>Chefão Final 3D (36 cubos · 820 HP):</b> Ophanim do Eclipse (poderes telegrafados + céu sombrio)</li>
          <li><b>Recompensa Suprema:</b> <b>Lâmina Celestial 3D [MÍTICO]</b></li>
        </ul>
      </div>
    </div>
  </div>
</div>

<h2 id="mobile-v4">📱 Novidades v4.0.1: Quick-Cast Nativo, Itens 3D 32×32 &amp; Bosses 3D</h2>
<div class="mobile-box">
  <div class="grid-feat" style="margin-top:0">
    <div class="feat">
      <h3>⚡ Quick-Cast Nativo compacto no canto inferior direito (Zero Cheats!)</h3>
      <p>Os botões <b>⚡1</b> (ouro) e <b>⚡2</b> (ametista) em <code>hud_screen.json</code> têm <b>35×35px (−25%)</b> e ficam <b>empilhados na vertical</b> no canto inferior direito (<code>bottom_right</code>, ⚡2 sobre ⚡1) para poluir menos a tela. Usam binding nativo <b><code>hotbar_items</code></b> (slots 9 e 8) — zero <code>/scriptevent</code>! Ao tocar, <code>playerHotbarSelectedSlotChange</code> dispara a magia instantaneamente e <b>devolve sua arma à mão</b> no mesmo tick!</p>
      <p style="margin-bottom:0">Use <code>!aetheria qtokens</code> se quiser restaurar os emblemas nos slots 8/9.</p>
    </div>
    <div class="feat">
      <h3>🗡 21 Ícones 32×32 HD + 19 Itens 3D Handheld</h3>
      <p>Todas as <b>8 classes</b> agora iniciam com sua <b>arma 3D exclusiva Estágio 1</b> (<code>aetheria:&lt;classe&gt;_1_arma</code>) em vez de itens vanilla! São <b>19 attachables 3D voxel</b> (armas iniciais das 8 classes, relíquias iniciais e 3 armas míticas) com animações dedicadas em 1ª/3ª pessoa e rotação de cristal.</p>
    </div>
    <div class="feat">
      <h3>👹 4 Bosses 3D Não-Humanoides + Poderes Especiais</h3>
      <p>Todos os 4 chefões foram reconstruídos do zero com <b>34 a 37 cubos</b>, texturas <b>256×256 HD</b>, animações próprias (<code>bosses.animation.json</code>) e <b>2 poderes especiais telegrafados</b> cada via <code>tickBossPowers(tick)</code>.</p>
    </div>
    <div class="feat">
      <h3>🧭 HUD Card RPG Top-Left 9-Slice Fixo</h3>
      <p>Interface nativa via <b>JSON UI (<code>hud_screen.json</code>)</b> com margem segura para Dynamic Island / notch e <b>card fixo durante o combate</b> (alertas/combos aparecem dentro do card). 3 modos: <code>Completo</code>, <code>Compacto</code> e <code>Oculto</code>.</p>
    </div>
  </div>
  <div style="display:flex;gap:16px;flex-wrap:wrap;align-items:center;margin-top:10px">
    <div class="hud-mock">
      <div style="color:var(--gold);font-weight:700">⚔ Mago · Nv 18 · 🔥 Umbra Pyra</div>
      <div style="color:#fda4af">❤ HP 64/64</div>
      <div class="bar"><i style="width:92%;background:linear-gradient(90deg,#ef4444,#fb7185)"></i></div>
      <div style="color:var(--cyan)">💧 Mana 88/100 · ⚡1 OK · ⚡2 OK</div>
      <div class="bar"><i style="width:88%;background:linear-gradient(90deg,#0284c7,#6ee7ff)"></i></div>
      <div style="color:var(--dim);font-size:.82em">Top-Left Safe Area · Botões ⚡1/⚡2 verticais compactos no canto inferior direito</div>
    </div>
    <div style="flex:1;min-width:240px">
      <h3 style="margin:0 0 6px;color:var(--cyan)">Por que o Quick-Cast v4.0 funciona sem Cheats?</h3>
      <p class="sub" style="margin:0">Em vez de enviar <code>/scriptevent</code> pela UI (que exige Cheats ligados no mundo), os botões <b>⚡1</b> e <b>⚡2</b> selecionam os slots 9 e 8 da hotbar usando o binding nativo <code>hotbar_items</code> do Bedrock. O script detecta a seleção via <code>playerHotbarSelectedSlotChange</code>, dispara a habilidade na hora e restaura o slot anterior — sua arma nunca sai da mão!</p>
    </div>
  </div>
</div>

<h2 id="android">📱 Como Instalar e Atualizar no Android (v4.0.1)</h2>
<div class="panel on">
<p>Requer <b>Minecraft Bedrock 1.21.90+</b> (atualize na Play Store). A v4.0.1 usa Script API estável 2.0.0 — <b>sem Beta APIs e sem Cheats</b>.</p>
<ol>
<li>Baixe <code>AetheriaRPG.mcaddon</code> (ou os <code>.mcpack</code> separados desta pasta).</li>
<li>Toque no arquivo para importar com o Minecraft; se não abrir, use <b>Configurações → Armazenamento → Importar</b> dentro do jogo. Evite copiar à mão para <code>Android/data/...</code> (restrito no Android moderno).</li>
<li>No mundo, ative <b>Aetheria RPG v4.0.1 — Comportamento</b> (os Recursos ativam junto).</li>
<li>Comandos no chat (sem cheats): <code>!aetheria help · classes · skills · stats · tree · sub · emote · perf · diag · qtokens · boss · queen</code>. Com cheats: <code>/scriptevent aetheria:help</code>.</li>
<li><b>Performance:</b> Pingente de Performance → preset <b>Baixo</b> em aparelhos de 2–4 GB (sem partículas, HUD espaçado, scans fatiados), Médio ou Alto. No jogo: Renderização 6–8, “Fancy” desligado, Nuvens desligadas.</li>
<li><b>Atualizar da v3.x:</b> a v4.0.1 usa UUIDs v4 limpos (<code>aetheria-v4-</code>) para upgrade limpo no Android/iOS — desative o pack v3 antigo no mundo e ative o <b>v4.0.1</b>.</li>
<li>Problemas? <code>!aetheria diag</code> mostra o que a versão do seu jogo suporta (eventos, APIs, preset e entidades próximas).</li>
</ol>
</div>

<h2 id="ios">📲 Como Instalar no iPhone / iPad (iOS) — Solução Definitiva</h2>
<div class="ios-box">
  <div class="alert-fix">
    <b>🔍 Por que o pacote não aparecia antes no seu iOS?</b><br>
    Identificamos e corrigimos <b>4 causas técnicas</b>: (1) No iOS, jogar o arquivo <code>.mcaddon</code> fechado dentro da pasta <code>com.mojang</code> não funciona — lá o jogo só lê <b>pastas extraídas</b> com <code>manifest.json</code> na raiz; (2) O <code>AetheriaRPG.mcaddon</code> antigo continha pastas brutas em vez de dois arquivos <code>.mcpack</code> oficiais; (3) O <code>manifest.json</code> tinha uma chave inválida (<code>capabilities: ["script_eval"]</code>) dentro de <code>modules</code> e UUIDs v5 em vez de UUIDv4; e (4) os itens usavam schemas antigos (<code>format_version</code> em array e <code>icon.texture</code>). <b>Tudo foi 100% corrigido desde a v2.0 e atualizado na v4.0.1 com UUIDv4 limpos (<code>aetheria-v4-</code>)!</b>
  </div>
  <div class="chips" id="iosTabs">
    <button class="chip on" data-ios="0">⭐ Método 1: Importar com 1 Toque (.mcaddon)</button>
    <button class="chip" data-ios="1">📝 Método 2: Truque do App Notas (se não abrir)</button>
    <button class="chip" data-ios="2">📁 Método 3: Pastas Manuais (com.mojang)</button>
  </div>
  <div class="panel on" data-iospanel="0">
    <ol>
      <li>Envie <code>AetheriaRPG.mcaddon</code> para o iPhone (AirDrop, iCloud Drive, WhatsApp ou Safari) e abra o app <b>Arquivos (Files)</b>.</li>
      <li><b>Atenção ao ".zip" invisível do Safari:</b> segure o dedo no arquivo → <b>Renomear</b> e confirme que termina exatamente em <code>.mcaddon</code> (se estiver <code>AetheriaRPG.mcaddon.zip</code>, apague o <code>.zip</code>).</li>
      <li>Segure o dedo sobre <code>AetheriaRPG.mcaddon</code> → toque em <b>Compartilhar</b> → escolha <b>Minecraft</b>.</li>
      <li>O Minecraft abrirá mostrando <b>"Importação iniciada"</b> para os dois pacotes! Ao criar/editar o mundo, basta ativar <b>Aetheria RPG v4.0.1 — Comportamento</b> (ele já ativa o pacote de Recursos automaticamente, sem precisar de Beta APIs nem Cheats!).</li>
    </ol>
  </div>
  <div class="panel" data-iospanel="1">
    <p>Se o iOS não mostrar o ícone do Minecraft ao tocar no arquivo dentro do app Arquivos, use este atalho oficial da comunidade iOS (ou importe os arquivos separados <code>AetheriaRPG_BP.mcpack</code> e <code>AetheriaRPG_RP.mcpack</code>):</p>
    <ol>
      <li>No app <b>Arquivos</b>, segure o dedo em <code>AetheriaRPG.mcaddon</code> e toque em <b>Copiar</b>.</li>
      <li>Abra o app nativo <b>Notas (Apple Notes)</b>, crie uma nota nova, toque na tela e escolha <b>Colar</b>.</li>
      <li>Toque sobre o cartão do arquivo colado na nota → botão <b>Compartilhar</b> → <b>Minecraft</b>!</li>
    </ol>
  </div>
  <div class="panel" data-iospanel="2">
    <p>Se preferir instalar direto nas pastas internas do Minecraft no iOS, <b>não coloque o arquivo <code>.mcaddon</code> lá dentro</b> — coloque as duas pastas descompactadas exatamente assim:</p>
    <pre>No Meu iPhone/Minecraft/games/com.mojang/
├── behavior_packs/
│   └── AetheriaRPG_BP/
│       └── manifest.json   &lt;-- tem que ficar direto aqui!
└── resource_packs/
    └── AetheriaRPG_RP/
        └── manifest.json   &lt;-- tem que ficar direto aqui!</pre>
    <p class="sub">Feche o Minecraft completamente (arrastando para cima no seletor de apps) e abra novamente.</p>
  </div>
</div>

<h2 id="java">☕ Java Edition — Fabric 1.21.4 (Port Nativo, Zero GeckoLib)</h2>
<div class="realm-box">
  <div class="alert-fix" style="margin-top:0">
    <b>📦 Download:</b> <code>AetheriaRPG-4.0.0-fabric-1.21.4.jar</code> (%%JAVA_SIZE%%) — mod único para <b>Minecraft Java Edition 1.21.4</b> com <b>Fabric Loader 0.16.14+</b>. Única dependência: <b>Fabric API</b> (<code>fabric-api</code>). <b>Zero GeckoLib</b>: os 15 modelos 3D (incl. os 4 bosses de 34–37 cubos) usam <code>EntityModel</code> nativo do Minecraft. Requer <b>Java 21</b> (já incluído no launcher).
  </div>
  <div class="grid-feat">
    <div class="feat"><h3>🎒 Conteúdo portado (v4.4 Espadas 16×16 · Machados · Mochilas)</h3><p><b>%%JAVA_NITEMS%%</b> itens (PNGs <b><code>64×64</code> HD</b>, incl. <b>%%JAVA_NEGGS%%</b> ovos de spawn) em <b>4 abas criativas na Página 2 (▸)</b> · <b>%%JAVA_NBLOCKS%%</b> blocos (<b><code>32×32</code> HD</b>) · <b>15</b> entidades box-UV · <b>31 conjuntos de armadura customizados 1.21.4</b> (<b>62 camadas <code>256×128</code> Ultra-HD 4×</b>) · <b>8 Machados de Batalha <code>AxeItem</code></b> + <b>5 Mochilas Sophisticated + 3 Upgrades</b> · <b>24 habilidades</b> (16 base + <b>8 Ultimates Tier-3</b>) · <b>Árvore de Talentos 24 nós</b> · <b>17 armas à distância reais</b> · <b>%%JAVA_NRECS%%</b> receitas · 2 dimensões (Éter 256, Abismo 128).</p></div>
    <div class="feat"><h3>⌨ Controles &amp; HUD (teclado)</h3><table>
      <tr><td><code>R</code></td><td>⚡1 Quick-Cast — Magia Rápida 1</td></tr>
      <tr><td><code>G</code></td><td>⚡2 Quick-Cast — Magia Rápida 2</td></tr>
      <tr><td><code>V</code></td><td>⚡3 Quick-Cast — <b>Ultimate Tier-3</b></td></tr>
      <tr><td><code>B</code></td><td>🎒 <b>Abrir Mochila</b> (Sophisticated Backpacks · 5 tiers)</td></tr>
      <tr><td><code>J</code></td><td>🌳 <b>Árvore de Talentos</b> (4 ramos × 6 tiers = 24 nós)</td></tr>
      <tr><td><code>K</code></td><td>Menu RPG (classes, 24 magias livres, viagem aos 4 reinos)</td></tr>
      <tr><td><code>H</code></td><td>Modo do HUD: Completo → Compacto → Oculto (<b>−20%</b> em <code>(2,2)</code>)</td></tr>
    </table><p class="sub" style="margin:0">Comandos: <code>/aetheria help · class · skill · bind · skills · tree · respec · realm · stats · boss</code>.</p></div>
  </div>
  <div class="feat" style="margin-top:10px"><h3>✨ Novidades Java Fabric v4.4 (Espadas Full-Size · 8 Machados Reais · Sophisticated Backpacks)</h3>
    <ul>
      <li><b>v4.4 · Espadas Minecraft Reais Full-Size (grade <code>16×16</code> → <code>4× NEAREST</code>):</b> todas as espadas, adagas e a Lança Astral foram redesenhadas em grade pixel-art autêntica <b><code>16×16</code></b> (<code>100%</code> canto-a-canto <code>(0,63)→(63,0)</code>, contorno 1 texel, pomo <code>3×3</code>, guarda esculpida e lâmina em degraus — corrigindo os 35% menores da versão anterior!).</li>
      <li><b>v4.4 · 8 Machados de Batalha Reais (<code>AxeItem</code>) + Guarda Anti-Regressão:</b> <code>guerreiro_1_arma</code> (<i>Machado do Recruta</i>), <code>guerreiro_2_arma</code> (<i>Machado do Berserker</i>), <code>guerreiro_3_arma</code> (<i>Machado do Senhor da Guerra</i>) e <code>machado_do_guerreiro</code> agora são <b><code>AxeItem</code> reais</b> (nunca mais espadas!), acompanhados de <b>4 novos machados de progressão</b>: <code>aco_axe</code> (<i>Aço Rochoso</i>), <code>mithril_axe</code> (<i>Mithril</i>), <code>adamantita_axe</code> (<i>Adamantita</i>) e <code>ignis_battleaxe</code> (<i>Infernal de Ignis</i>). O gerador aplica <b>guarda geométrica permanente anti-regressão</b> verificando proporção de lâmina vs. cabo em todos os 8 machados (e também corrige os 5 martelos do Paladino!).</li>
      <li><b>v4.4 · Sophisticated Backpacks (<code>[B]</code> · <code>CreateSophBackpacks.zip</code>):</b> <b>5 tiers de mochilas</b> (<i>Couro</i> 27 · <i>Ferro</i> 36 · <i>Ouro</i> 45 · <i>Diamante</i> 54 · <i>Netherita</i> 54 à prova de fogo + Ímã embutido), <b>3 upgrades funcionais</b> (<i>Ímã</i>, <i>Auto-Alimentação</i> e <i>Bancada Portátil</i>), <b>mochila 3D vestida nas costas</b> (<code>BackpackFeatureRenderer</code>) e texturas extraídas do resource pack <b><code>CreateSophBackpacks.zip</code></b> — sincronizadas com o Bedrock (armazenamento portátil rápido em toque!).</li>
      <li><b>v4.3 preservado:</b> Gráficos Ultra-HD Sodium mipmap-clean (<code>64×64</code> / <code>256×128</code> / <code>32×32</code>), Árvore de Talentos 24 nós (<code>[J]</code>), 8 Ultimates Tier-3 (<code>[V]</code>) e integrações opcionais (<b>PlayerAnimator 2.0.5</b>, <b>Sodium 0.6.13</b>, <b>ParticleEffects 1.4.0</b>, <b>DamageTint 3.7.4</b> + Floating Hit-Damage).</li>
      <li><b>Base v4.2 preservada:</b> Martelo Rúnico progressivo (<code>+0 → +5</code> com brilho mítico em <code>+4/+5</code>), <code>minecraft:item/handheld</code> clássico, tags <code>#minecraft:axes</code> e <code>#minecraft:swords</code>, 15 mobs/bosses box-UV (293 cubos) e 17 armas à distância reais.</li>
    </ul>
  </div>
  <h3 style="color:var(--gold)">🛠 Guia de Instalação Java (passo a passo)</h3>
  <p class="sub">Requer uma <b>conta Microsoft com o Minecraft: Java Edition licenciado</b>. Escolha um dos dois caminhos:</p>
  <div class="chips" id="javaTabs">
    <button class="chip on" data-java="0">🟩 Launcher Oficial + Instalador Fabric</button>
    <button class="chip" data-java="1">🟪 Prism Launcher (grátis, open-source)</button>
  </div>
  <div class="panel on" data-javapanel="0">
    <ol>
      <li>Abra o <b>Minecraft Launcher oficial</b>, entre com sua conta Microsoft e rode a versão <b>1.21.4</b> uma vez (cria a pasta <code>.minecraft</code>). Feche o jogo.</li>
      <li>Baixe o instalador em <code>fabricmc.net/use/installer</code> e execute-o → aba <b>Client</b> → <i>Minecraft Version</i> <b>1.21.4</b> → <i>Loader Version</i> <b>0.16.14</b> ou mais novo → <b>Install</b>.</li>
      <li>Baixe a <b>Fabric API</b> para <b>1.21.4</b> (Modrinth ou CurseForge — ex.: <code>fabric-api-0.119.4+1.21.4.jar</code>).</li>
      <li>Abra a pasta de mods: Windows <code>%APPDATA%\.minecraft\mods</code> · Linux <code>~/.minecraft/mods</code> · macOS <code>~/Library/Application Support/minecraft/mods</code> (crie <code>mods</code> se não existir).</li>
      <li>Copie para lá <code>AetheriaRPG-4.0.0-fabric-1.21.4.jar</code> e o JAR da Fabric API. <b>Não</b> é preciso GeckoLib.</li>
      <li>No Launcher, selecione o perfil <b>fabric-loader-1.21.4</b> → <b>Jogar</b>. Confira em <i>Mods</i> / no log que “Aetheria RPG 4.0.0” carregou.</li>
      <li>Em um mundo novo, pressione <code>K</code> para escolher a classe; os emblemas ⚡1/⚡2 ficam nos slots 8/9.</li>
    </ol>
  </div>
  <div class="panel" data-javapanel="1">
    <ol>
      <li>Instale o <b>Prism Launcher</b> (<code>prismlauncher.org</code>, gratuito e open-source; Windows/macOS/Linux, Flatpak no Linux).</li>
      <li>Em <b>Contas</b>, adicione sua <b>conta Microsoft</b> que possui o Minecraft: Java Edition.</li>
      <li><b>Adicionar Instância</b> → versão <b>1.21.4</b> → <i>Mod Loader</i>: <b>Fabric</b> (0.16.14+) → OK.</li>
      <li>Selecione a instância → <b>Editar</b> → <b>Mods</b> → <b>Baixar mods</b> → procure <b>Fabric API</b> (1.21.4) e instale.</li>
      <li>Ainda em <b>Mods</b>, clique em <b>Adicionar arquivo</b> (ou arraste) <code>AetheriaRPG-4.0.0-fabric-1.21.4.jar</code>.</li>
      <li>Garanta <b>Java 21</b> em <i>Configurações → Java</i> (o Prism pode baixá-lo automaticamente) e clique em <b>Iniciar</b>.</li>
    </ol>
  </div>
  <p class="sub" style="margin-bottom:0">⚠ Mundos Bedrock e Java não são compatíveis entre si: o port Java usa a mesma progressão (8 classes, 4 bosses, Umbra Pyra, Éter Celeste e Abismo Estelar), mas com saves próprios. Rebuild: <code>python3 tools/build_java_fabric.py</code> → <code>python3 tools/validate_java_fabric.py</code>.</p>
</div>

<h2 id="simulador">🧪 Simulador Interativo de Build 3D <span class="ult">v4.4 · JAVA FABRIC 1.21.4</span></h2>
<p class="sub" style="margin-top:-6px">Espelho exato de <code>ArmorSetEffects.java</code>, <code>SkillTree.java</code> (24 nós), <code>ReforgeSystem.java</code>, <code>RpgSkill.java</code> (24 skills) e das texturas reais <b>Ultra-HD <code>256×128</code></b> vestidas dos <b>31 conjuntos</b> + ícones clássicos <b><code>64×64</code></b> <code>minecraft:item/handheld</code>.</p>
<div class="sim-grid">
  <div class="sim-preview">
    <div class="sim-stage" id="simStage" title="Arraste para girar o herói 3D">
      <canvas id="simCanvas" width="240" height="294"></canvas>
      <div class="sim-stage-hint">Arraste para girar 360° · Ultra-HD</div>
    </div>
    <div class="sim-rot-bar">
      <button type="button" class="sim-mini-btn on" id="btnSpin">⟳ Girar</button>
      <input id="simYaw" type="range" min="-180" max="180" value="24" aria-label="Ângulo horizontal 3D">
      <span id="simYawVal">24°</span>
    </div>
    <strong id="simTitle" style="color:var(--cyan);font-size:.98em">Guerreiro — Tier 3</strong>
    <span id="simArmorSub" class="sub" style="font-size:.78em"></span>
    <span id="simWepSub" class="sub" style="font-size:.76em"></span>
    <div class="qc-row" aria-label="Prévia ao vivo dos 3 badges Quick-Cast do HUD">
      <div class="qc-badge q1">
        <div class="qc-top"><span>⚡1</span><span>[R]</span></div>
        <div class="qc-name" id="qc1Name">Girar</div>
        <div class="qc-meta" id="qc1Meta">20 MP · 5.0s</div>
      </div>
      <div class="qc-badge q2">
        <div class="qc-top"><span>⚡2</span><span>[G]</span></div>
        <div class="qc-name" id="qc2Name">Terrem.</div>
        <div class="qc-meta" id="qc2Meta">40 MP · 11.0s</div>
      </div>
      <div class="qc-badge q3">
        <div class="qc-top"><span>⚡3</span><span>[V]</span></div>
        <div class="qc-name" id="qc3Name">Colosso</div>
        <div class="qc-meta" id="qc3Meta">70 MP · 20.0s</div>
      </div>
    </div>
    <span id="simUltStatus" class="sub" style="font-size:.73em"></span>
  </div>
  <div>
    <div class="sim-controls">
      <label>Classe (8 estilos)<select id="sCls"></select></label>
      <label>Tier da Classe
        <select id="sTier">
          <option value="1">Tier I — Iniciante (Nv 1+)</option>
          <option value="2">Tier II — Veterano (Nv 10+)</option>
          <option value="3" selected>Tier III — Mestre (Nv 20+)</option>
        </select>
      </label>
      <label>Conjunto de Armadura (31 reais)
        <select id="sArmorSet"></select>
      </label>
      <label>Arma Equipada (classic handheld)
        <select id="sWep"></select>
      </label>
      <label>⚡1 [R] — Habilidade Livre (24)
        <select id="sSkill1"></select>
      </label>
      <label>⚡2 [G] — Habilidade Livre (24)
        <select id="sSkill2"></select>
      </label>
      <label>⚡3 [V] — Ultimate / Livre (24)
        <select id="sSkill3"></select>
      </label>
      <label>Forja Rúnica (atual)
        <select id="sForge">
          <option value="0" selected>+0 Comum</option>
          <option value="1">+1 Incomum</option>
          <option value="2">+2 Raro</option>
          <option value="3">+3 Épico</option>
          <option value="4">+4 Lendário</option>
          <option value="5">✦ +5 MÍTICO</option>
        </select>
      </label>
      <label>Nível do Herói: <b id="sLvlVal">20</b><input id="sLvl" type="range" min="1" max="30" value="20"></label>
      <label>Ramo Bedrock Poder (0–3): <b id="sPowVal">0</b><input id="sPow" type="range" min="0" max="3" value="0"></label>
      <label>Ramo Bedrock Vital. (0–3): <b id="sVitVal">0</b><input id="sVit" type="range" min="0" max="3" value="0"></label>
      <label>Ramo Bedrock Arcano (0–3): <b id="sArcVal">0</b><input id="sArc" type="range" min="0" max="3" value="0"></label>
    </div>

    <div class="sim-armor-traits">
      <div class="trait-box buff"><b>▲ Bônus Exclusivos</b><span id="simBuffs">—</span></div>
      <div class="trait-box debuff"><b>▼ Desvantagens</b><span id="simDebuffs">—</span></div>
    </div>
    <div class="trait-full" id="simFullSet"></div>

    <div class="sim-kpis">
      <div class="kpi"><span>🛡 Armadura / Tough</span><strong id="kArmor">18</strong></div>
      <div class="kpi"><span>⚔ Dano da Arma</span><strong id="kWepDmg">14</strong></div>
      <div class="kpi"><span>🎯 Crítico / Dano%</span><strong id="kCrit">5% · +0%</strong></div>
      <div class="kpi"><span>❤ Vida Máxima</span><strong id="kHp">80</strong></div>
      <div class="kpi"><span>💧 Mana Máx / Regen</span><strong id="kMana">195 · +9/s</strong></div>
      <div class="kpi"><span>✦ Skill / CDR / Custo</span><strong id="kMult">×2.14 · -0%</strong></div>
    </div>

    <div class="tree-box">
      <div class="tree-head">
        <div>
          <strong style="color:var(--cyan)">🌳 Árvore de Talentos — 24 Nós (<code>[J]</code> · <code>SkillTree.java</code>)</strong>
          <div class="sub" style="font-size:.76em">Clique p/ investir (+1) · <b>Shift+Clique</b> ou botão direito p/ remover (-1) · Requisitos do ramo: <b>0 / 2 / 5 / 8 / 11 / 14 pts</b></div>
        </div>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
          <span class="tree-pts" id="treePtsBadge">SP: 28 / 28</span>
          <button type="button" class="btn-reset" id="btnTreeReset">↺ Resetar Talentos</button>
        </div>
      </div>
      <div class="tree-grid" id="treeGrid"></div>
    </div>

    <div class="reforge-box">
      <div class="reforge-head">
        <div>
          <strong style="color:var(--orange)">⚒ Martelo Rúnico — Simulador de Reforja (+0 → +5)</strong>
          <div class="sub" style="font-size:.78em"><code>ReforgeSystem.java</code> · Falha consome XP/materiais, mas <b>nunca destrói seu item</b>. <span id="rfBlessNote"></span></div>
        </div>
        <div class="reforge-actions">
          <button type="button" class="btn-reforge" id="btnReforge">⚒ Tentar Melhorar (+0 → +1)</button>
          <button type="button" class="btn-reset" id="btnReforgeReset">↺ Resetar +0</button>
        </div>
      </div>
      <div class="reforge-msg" id="reforgeMsg">
        <span>Clique em <b>Tentar Melhorar</b> para rolar o RNG real de forja.</span>
        <span class="sub" id="reforgeStats">Tentativas: 0 · XP gasto: 0</span>
      </div>
      <div style="overflow-x:auto"><table class="reforge-tbl" id="reforgeTbl"></table></div>
    </div>

    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-top:10px">
      <strong style="color:var(--cyan);font-size:.92em">⚡ Habilidades &amp; Escalonamento Real (<code>RpgEvents.java</code>)</strong>
      <div>
        <button type="button" class="sim-mini-btn on" id="btnShowClassSkills">Equipadas + Classe</button>
        <button type="button" class="sim-mini-btn" id="btnShowAllSkills">Todas as 24</button>
      </div>
    </div>
    <div style="overflow-x:auto"><table id="simSkills"></table></div>
  </div>
</div>

<h2 id="conjuntos">👑 Galeria dos 24 Conjuntos 3D Exclusivos de Classe</h2>
<p class="sub">Linhas: Estágio 1 (Nv 1), Estágio 2 (Nv 10) e Estágio 3 (Nv 20). Colunas: Guerreiro, Bruxo, Mago, Paladino, Vampiro, Bardo, Arqueiro e Assassino.</p>
<div style="overflow-x:auto"><img src="%%SETS%%" alt="Os 24 conjuntos 3D" style="width:100%;min-width:640px;border-radius:12px;border:1px solid var(--line)"></div>

<h2 id="sistemas">🎓 Subclasses, 🌳 Árvore de Habilidades e 🔒 Equipamentos por Nível</h2>
<p class="sub">Atualizado para a <b>v4.0.1</b>. Qualquer classe pode ter qualquer subclasse (escolha com o Treinador Kael); equipamentos abaixo do nível mínimo voltam ao inventário automaticamente. <b>Armadura de classe VIRTUAL:</b> automática ao escolher a classe (que também entrega sua <b>arma 3D inicial 32×32</b>), evoluindo nos Nv 10 e 20. <b>Quick-Cast Nativo:</b> botões <b>⚡1/⚡2</b> compactos (35px, −25%) empilhados na vertical no canto inferior direito disparam Magias Rápidas sem Cheats via <code>hotbar_items</code> + snap-back instantâneo.</p>
<div class="grid">
<div class="feat"><h3>⛏ Minerador</h3><p>Detectar Minérios (varredura fatiada dos 4 minérios) · Pele de Pedra</p><p><i>Passiva: resistência no subsolo (Y&lt;20)</i></p></div>
<div class="feat"><h3>🌲 Lenhador</h3><p>Fúria da Floresta · Chamada da Natureza (cura)</p><p><i>Passiva: regeneração na superfície</i></p></div>
<div class="feat"><h3>🧭 Explorador</h3><p>Passo do Viajante (velocidade + salto) · Marcar Tesouro</p><p><i>Passiva: velocidade sempre</i></p></div>
<div class="feat"><h3>👊 Lutador</h3><p>Punho de Aço (dano em área) · Postura (resistência)</p><p><i>Passiva: força sempre</i></p></div>
<div class="feat"><h3>🪙 Comerciante</h3><p>Sorte do Mercado (esmeraldas) · Pechincha</p><p><i>Passiva: −1 no preço de tudo na Mira</i></p></div>
</div>
<h3>🌳 Árvore de Habilidades — 1 ponto por nível</h3>
<table><tr><th>Ramo</th><th>Efeito por nível (máx. 3)</th></tr>
<tr><td>⚔ Poder</td><td>+8% de dano das habilidades</td></tr>
<tr><td>❤ Vitalidade</td><td>+4 de vida máxima</td></tr>
<tr><td>🔮 Arcano</td><td>+1 de mana/s e recargas −6%</td></tr>
<tr><td>📚 Sabedoria</td><td>+15% de XP ganho</td></tr></table>
<p class="sub">Abra pelo Amuleto → “Árvore de Habilidades”, ou com <code>!aetheria tree</code>.</p>
<h3>🔒 Equipamentos por nível</h3>
<table><tr><th>Nível mín.</th><th>Tier / peças</th></tr>
<tr><td>5</td><td>Aço Rochoso (Espada &amp; Machado de Aço) + Cajado Arcano</td></tr>
<tr><td>10</td><td>Mithril (Espada &amp; Machado de Mithril) + armas de classe (Machado, Martelo, Punhal, Adaga, Cajado Sombrio)</td></tr>
<tr><td>12</td><td>Espada Infernal &amp; Machado Infernal de Ignis</td></tr>
<tr><td>14</td><td>Lança Astral + Manto Alado</td></tr>
<tr><td>15</td><td>Rúnico + Lâmina Celestial</td></tr>
<tr><td>20</td><td>Abismo + Conjuntos de Classe Estágio 3</td></tr>
<tr><td>25</td><td>Adamantita (Espada &amp; Machado de Adamantita — minério profundo)</td></tr></table>
<p class="sub">Toque numa carta do catálogo abaixo: a ficha mostra a linha “🔒 Nível mínimo” de cada peça.</p>
<h3>🩺 Diagnóstico, presets e comandos (Android &amp; iOS v4.0.1)</h3>
<ul>
<li><b>Presets de performance</b> (Pingente): Baixo = sem partículas, HUD espaçado e scans leves; Médio = partículas capadas; Alto = tudo ligado.</li>
<li><b><code>!aetheria diag</code></b> (chat, sem cheats): mostra APIs suportadas pela versão do jogo, preset atual, chefes rastreados e entidades próximas.</li>
<li>Comandos por chat: <code>!aetheria help · classes · skills · stats · tree · sub · emote · perf · diag · qtokens · boss · queen</code> — ou <code>/scriptevent aetheria:help</code> com cheats ligados.</li>
<li>Construção dos reinos agora usa <code>BlockVolume</code> + <code>dim.fillBlocks</code> fatiado por tick (zero <code>runCommandAsync</code>) e os chefes são rastreados por evento + poderes telegrafados <code>tickBossPowers(tick)</code>.</li>
</ul>

<h2 id="java-tabela">📊 Comparativo Java Edition (Fabric 1.21.4 v4.4) × Bedrock</h2>
<div class="panel on">
<p>Port completo para PC em <code>java-fabric/</code> — jar pronto: <code>AetheriaRPG-4.0.0-fabric-1.21.4.jar</code> (%%JAVA_SIZE%%). Solte em <code>mods/</code> do seu perfil Fabric (Launcher Oficial, Prism ou SKlauncher). Requisitos: Minecraft <b>1.21.4</b>, Fabric Loader <b>≥0.16.14</b>, Fabric API <b>0.119.4+1.21.4</b>, <b>Java 21</b>.</p>
<table>
<tr><th>Conteúdo</th><th>Java (Fabric v4.4)</th><th>Bedrock (v4.0.1)</th></tr>
<tr><td>Itens / Texturas HD</td><td><b>%%JAVA_NITEMS%%</b> (espadas <b><code>16×16</code> full-size</b>, <b>8 Machados <code>AxeItem</code></b>, <b>5 Mochilas + 3 Upgrades</b>, <b>%%JAVA_NEGGS%%</b> eggs) em <b>4 abas</b></td><td>Sinc. HD <code>64×64</code> (incl. 4 novos machados + 5 mochilas)</td></tr>
<tr><td>Mochilas Sophisticated</td><td><b>5 tiers</b> (27–54 slots) · <b>3 upgrades</b> · <b>3D vestida</b> · tecla <b>[B]</b> · <code>CreateSophBackpacks.zip</code></td><td>5 tiers portáteis (toque: Guardar Tudo / Retirar)</td></tr>
<tr><td>Armaduras customizadas</td><td><b>31 conjuntos</b> (62 camadas <b><code>256×128</code> Ultra-HD 4×</b> + buffs/debuffs)</td><td>Armadura virtual + 24 conjuntos 3D</td></tr>
<tr><td>Árvore de Talentos &amp; Skills</td><td><b>24 nós</b> (4 ramos × 6 tiers) + <b>24 skills</b> (16 base + <b>8 Ultimates [V]</b>)</td><td>4 ramos sincronizados (3 tiers) + Dual Quick-Cast</td></tr>
<tr><td>Animações / Integrações</td><td><b>PlayerAnimator 2.0.5</b> (12 anims) · <b>Sodium 0.6.13</b> · <b>ParticleEffects 1.4.0</b> · <b>DamageTint 3.7.4</b> + Hit-Damage</td><td>PlayerAnim Bedrock + Partículas</td></tr>
<tr><td>Entidades / chefes 3D</td><td><b>15 / 4</b> com atlas box-UV reempacotado (36/37/34/36 cubos)</td><td>15 / 4 (256×256)</td></tr>
<tr><td>Receitas / Dimensões</td><td colspan="2"><b>177 receitas</b> · Éter Celeste (altura 256) e Abismo Estelar (altura 128) são <b>dimensões reais</b> no Java; Umbra Pyra no Nether</td></tr>
<tr><td>HUD &amp; Controles</td><td>HUD <b>−20%</b> em (2,2) · <b>R/G/V</b> Quick-Cast · <b>J</b> Talentos · <b>K</b> Menu · <b>H</b> HUD</td><td>HUD Quick-Cast Nativo Touch</td></tr>
</table>
<p><b>Status v4.3:</b> gráficos Ultra-HD (<code>64×64</code> itens, <code>256×128</code> armaduras, <code>32×32</code> blocos), Árvore de Talentos de 24 nós + 8 Ultimates Tier-3 e integrações nativas opcionais com PlayerAnimator, Sodium, ParticleEffects e DamageTint + números flutuantes de dano.</p>
<p>Build &amp; SUPER-validação: <code>cd java-fabric && gradle build --no-daemon</code> (Gradle 9.6 + JDK 21) → <code>python3 tools/validate_java_fabric.py</code>.</p>
</div>

<h2 id="chefes">🏆 Os 4 Chefões 3D Não-Humanoides de Aetheria</h2>
%%BOSSES%%

<h2 id="catalogo">🎒 Catálogo Completo — Toque para Ficha Técnica e Receita</h2>
<div class="chips" id="filtros">%%CHIPS%%</div>
<div class="grid" id="grade">%%CARDS%%</div>
<p class="sub" id="semres" hidden>Nada encontrado — tente outro termo ou filtro.</p>

<h2 id="mapa">🧭 Mapa Interativo de Aetheria</h2>
<div class="hotmap"><img src="%%MAP%%" alt="Mapa de Aetheria">
<button class="hot gold" style="left:50%;top:52%" data-t="🏠 Vila Inicial" data-d="Seu spawn: Ancião Rowan, Mercadora Mira e Treinador Kael aguardam você aqui.">1</button>
<button class="hot cyan" style="left:34%;top:70%" data-t="⛏ Montanhas de Mithril" data-d="Destino +250/−180 do spawn. Mithril (Y −55..−8) e Adamantita (Y −55..−25) nas profundezas.">2</button>
<button class="hot" style="left:72%;top:22%" data-t="🏔 Arena dos Chefões" data-d="Destino +500/+320 do spawn. Enfrente o Golem Ancestral e a Rainha Sombria — ou use o Orbe dos Reinos para o Nether de Ignis, Éter Celeste e Abismo Estelar!">3</button>
<button class="hot violet" style="left:58%;top:78%" data-t="🌀 Fendas &amp; Portais Dimensionais" data-d="Ative o Cristal da Fenda para 5 ondas de combate, ou posicione um Núcleo de Portal Dimensional para viajar pelos 4 Reinos!">4</button></div>
<p id="mapinfo" class="sub" style="text-align:center">Toque nos marcadores numerados do mapa.</p>

<h2 id="creditos">📚 Créditos — mods e bibliotecas utilizadas</h2>
<p class="sub">Trabalho independente de fãs, sem afiliação com a Mojang/Microsoft. Licenças de cada projeto pertencem aos seus autores.</p>
<table>
<tr><th>Projeto</th><th>Uso</th></tr>
<tr><td><b>Fabric Loader</b> ≥0.16.14 (MIT)</td><td>Carregador de mods (Java) — obrigatório</td></tr>
<tr><td><b>Fabric API</b> 0.119.4+1.21.4 (Apache-2.0)</td><td>API obrigatória do port Java</td></tr>
<tr><td><b>Player Animation Library</b> 2.0.5</td><td>Integração opcional — animações/emotes do jogador</td></tr>
<tr><td><b>Sodium</b> 0.6.13</td><td>Sugerido — renderização performática</td></tr>
<tr><td><b>Particle Effects</b> 1.4.0</td><td>Opcional — partículas extras</td></tr>
<tr><td><b>DamageTint</b> 3.7.4 (+ Fabric Language Kotlin)</td><td>Opcional — variantes visuais de dano</td></tr>
<tr><td><b>OneConfig</b> 1.11.0 · <b>PolyCompose</b> 3.1.3</td><td>Pacote completo — telas/configuração</td></tr>
<tr><td><b>Sophisticated Backpacks</b></td><td>Compatibilidade — mochilas (tecla B) no pacote completo</td></tr>
<tr><td><b>Fabric Loom / Gradle / Yarn / Python+Pillow</b></td><td>Ferramentas de build (GeckoLib <b>não</b> é utilizado)</td></tr>
</table>
<p class="sub">Bedrock: nenhum mod de terceiros incluído — packs próprios (BP/RP + Script API); emotes são implementação própria inspirada em mods de animação de jogador.</p>

<footer>Aetheria RPG v4.0.1 — Umbra Pyra, Bosses 3D &amp; Quick-Cast Nativo · Validação Bedrock 1.21.90+ / iOS / Android 100% aprovada · Java Edition Fabric 1.21.4 (sem GeckoLib) · Rebuild: <code>python3 tools/build_addon.py</code> · <code>python3 tools/build_java_fabric.py</code></footer>
</div>

<dialog id="detalhe"><button class="x" id="fechar">✕ Fechar</button>
<img id="dimg" alt=""><h2 id="dnome" style="border:none;margin:.3em 0"></h2>
<p><code id="did"></code> <span id="dcat" class="ult"></span></p><p id="ddesc"></p>
<table id="dstats"></table><div id="drops"></div><div id="drec"></div></dialog>

<script>
const DATA = %%DATAJSON%%;
const SIM = %%SIMJSON%%;
const ARMOR_SETS = %%ARMORSETSJSON%%;
const ARMOR_META = %%ARMORMETAJSON%%;
const WEP_ICONS = %%WEPICONSJSON%%;
const WEP_META = %%WEPMETAJSON%%;
const SKILLS_24 = %%SKILLS24JSON%%;
const TREE_BRANCHES = %%TREEBRANCHESJSON%%;
const TREE_NODES = %%TREENODESJSON%%;
const REFORGE_TABLE = %%REFORGETABLEJSON%%;
const dlg = document.getElementById('detalhe');
function abrir(key){ const e = DATA[key]; if(!e) return;
  document.getElementById('dimg').src = e.img;
  document.getElementById('dnome').textContent = e.name;
  document.getElementById('did').textContent = e.id;
  document.getElementById('dcat').textContent = e.cat;
  document.getElementById('ddesc').textContent = e.desc || '';
  document.getElementById('dstats').innerHTML = e.statsHtml;
  document.getElementById('drops').innerHTML = e.drops ? '<p><b>Drops:</b> ' + e.drops + '</p>' : '';
  document.getElementById('drec').innerHTML = e.recipeHtml ? '<h3>Receita</h3>' + e.recipeHtml : '';
  if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open','');
}
document.getElementById('grade').addEventListener('click', ev => { const c = ev.target.closest('.card'); if(c) abrir(c.dataset.key); });
document.getElementById('fechar').onclick = () => dlg.close();
dlg.addEventListener('click', ev => { if (ev.target === dlg) dlg.close(); });

// Abas dos 4 Reinos
document.getElementById('realmTabs').addEventListener('click', ev => {
  const b = ev.target.closest('[data-realm]'); if(!b) return;
  document.querySelectorAll('#realmTabs .chip').forEach(x => x.classList.remove('on')); b.classList.add('on');
  document.querySelectorAll('[data-realmpanel]').forEach(p => p.classList.toggle('on', p.dataset.realmpanel === b.dataset.realm));
});

// Abas iOS
document.getElementById('iosTabs').addEventListener('click', ev => {
  const b = ev.target.closest('[data-ios]'); if(!b) return;
  document.querySelectorAll('#iosTabs .chip').forEach(x => x.classList.remove('on')); b.classList.add('on');
  document.querySelectorAll('[data-iospanel]').forEach(p => p.classList.toggle('on', p.dataset.iospanel === b.dataset.ios));
});

// Abas Java Edition
document.getElementById('javaTabs').addEventListener('click', ev => {
  const b = ev.target.closest('[data-java]'); if(!b) return;
  document.querySelectorAll('#javaTabs .chip').forEach(x => x.classList.remove('on')); b.classList.add('on');
  document.querySelectorAll('[data-javapanel]').forEach(p => p.classList.toggle('on', p.dataset.javapanel === b.dataset.java));
});

// =========================================================================
// Simulador Interativo de Build 3D v4.2 (Rasterizador Voxel Z-Buffer Real)
// =========================================================================
const sCls = document.getElementById('sCls');
const sTier = document.getElementById('sTier');
const sArmorSet = document.getElementById('sArmorSet');
const sWep = document.getElementById('sWep');
const sSkill1 = document.getElementById('sSkill1');
const sSkill2 = document.getElementById('sSkill2');
const sSkill3 = document.getElementById('sSkill3');
const sForge = document.getElementById('sForge');
const simCanvas = document.getElementById('simCanvas');
const simCtx = simCanvas.getContext('2d');
const simStage = document.getElementById('simStage');
const simYawInput = document.getElementById('simYaw');
const simYawVal = document.getElementById('simYawVal');
const btnSpin = document.getElementById('btnSpin');

// Popula seletores
SIM.forEach((c, i) => { const o = document.createElement('option'); o.value = i; o.textContent = c.id; sCls.appendChild(o); });

// 31 Conjuntos de Armadura (auto + 7 avulsos + 24 de classe)
{
  const oAuto = document.createElement('option');
  oAuto.value = 'auto';
  oAuto.textContent = '★ Automático da Classe + Tier';
  sArmorSet.appendChild(oAuto);
  const gStand = document.createElement('optgroup');
  gStand.label = 'Conjuntos Avulsos / Relíquias (7)';
  ['aco','mithril','runica','adamantita','aether_wings','abismo','manto_sombrio'].forEach(id => {
    const m = ARMOR_META[id]; if (!m) return;
    const o = document.createElement('option'); o.value = id;
    o.textContent = `${m.name} (${m.pieces}p · ${m.def} def)`;
    gStand.appendChild(o);
  });
  sArmorSet.appendChild(gStand);
  const gCls = document.createElement('optgroup');
  gCls.label = 'Conjuntos de Classe (24)';
  SIM.forEach(c => [1,2,3].forEach(t => {
    const id = `${c.slug}_${t}`, m = ARMOR_META[id]; if (!m) return;
    const o = document.createElement('option'); o.value = id;
    o.textContent = `${c.id} T${t} (${m.def} def)`;
    gCls.appendChild(o);
  }));
  sArmorSet.appendChild(gCls);
}

// Armas (classic handheld + auto classe)
WEP_META.forEach(w => {
  const o = document.createElement('option');
  o.value = w.id;
  o.textContent = w.id === 'class' ? w.name : `${w.name} (${w.baseDmg} dmg)`;
  if (w.id === 'celestial_blade') o.selected = true;
  sWep.appendChild(o);
});

// Seletor livre das 24 habilidades para [R], [G] e [V] (inclui 8 Ultimates Tier-3)
[sSkill1, sSkill2, sSkill3].forEach((sel, idx) => {
  const byCls = {};
  SKILLS_24.forEach(sk => { (byCls[sk.cls] = byCls[sk.cls] || []).push(sk); });
  Object.keys(byCls).forEach(clsName => {
    const g = document.createElement('optgroup'); g.label = clsName;
    byCls[clsName].forEach(sk => {
      const o = document.createElement('option');
      o.value = sk.id;
      o.textContent = `${sk.ult ? '★ ' : ''}${sk.n} (${sk.cost} MP · ${sk.cd.toFixed(1)}s)`;
      g.appendChild(o);
    });
    sel.appendChild(g);
  });
  sel.value = idx === 0 ? 'guerreiro_1' : (idx === 1 ? 'guerreiro_2' : 'guerreiro_3');
});

// Cache de imagens 64x32 / ícones decodificados para ImageData
const _imgCache = new Map();
let _currentArmorId = 'guerreiro_3';
let _currentWepId = 'celestial_blade';
let _yawDeg = 24;
let _pitchDeg = -8;
let _autoSpin = true;
let _dragging = false;
let _dragX = 0, _dragY = 0;
let _dirty3D = true;

function getPixelBuffer(uri) {
  if (!uri) return null;
  if (_imgCache.has(uri)) return _imgCache.get(uri);
  const entry = { ready: false, w: 0, h: 0, scaleX: 1, scaleY: 1, data: null };
  _imgCache.set(uri, entry);
  const img = new Image();
  img.onload = () => {
    const nw = img.naturalWidth || img.width;
    const nh = img.naturalHeight || img.height;
    const cv = document.createElement('canvas');
    cv.width = nw; cv.height = nh;
    const cx = cv.getContext('2d');
    cx.imageSmoothingEnabled = false;
    cx.drawImage(img, 0, 0, nw, nh);
    entry.w = nw; entry.h = nh;
    entry.scaleX = nw / 64;
    entry.scaleY = nh / 32;
    entry.data = cx.getImageData(0, 0, nw, nh).data;
    entry.ready = true;
    _dirty3D = true;
  };
  img.src = uri;
  return entry;
}

// Rasterizador 3D Voxel em Software (180x220 + Z-Buffer Float32)
const CW = simCanvas.width, CH = simCanvas.height;
const _frame = simCtx.createImageData(CW, CH);
const _pix = _frame.data;
const _zbuf = new Float32Array(CW * CH);

// Cores do manequim base estilo Minecraft por baixo da armadura
const BASE_PARTS = {
  head: { c: [214, 170, 134], shade: (u, v) => v < 2 ? [78, 52, 34] : ((v === 4 && (u === 1 || u === 2 || u === 5 || u === 6)) ? [44, 52, 108] : [214, 170, 134]) },
  body: { c: [46, 56, 86], shade: (u, v) => v >= 9 ? [38, 44, 68] : [50, 62, 92] },
  arm:  { c: [204, 160, 126], shade: (u, v) => v < 4 ? [52, 64, 96] : [204, 160, 126] },
  leg:  { c: [40, 48, 72], shade: (u, v) => v >= 9 ? [62, 50, 44] : [40, 48, 72] },
};

// Definições de faces Minecraft 64x32 (u0,v0,uw,vh) e vértices locais do cubo centrado em (cx,cy,cz)
function addBoxQuads(out, cx, cy, cz, sx, sy, sz, buf, uvBase, opts) {
  const inf = (opts && opts.inflate) || 0;
  const hx = sx / 2 + inf, hy = sy / 2 + inf, hz = sz / 2 + inf;
  const mirror = !!(opts && opts.mirror);
  const solidFn = opts && opts.solidFn;
  const rotArmX = (opts && opts.rotArmX) || 0;
  const rotArmZ = (opts && opts.rotArmZ) || 0;
  const pivY = (opts && opts.pivY !== undefined) ? opts.pivY : cy;
  const pivX = (opts && opts.pivX !== undefined) ? opts.pivX : cx;
  const pivZ = (opts && opts.pivZ !== undefined) ? opts.pivZ : cz;

  // Vértices locais (x direita, y cima, z frente)
  const corners = [
    [cx - hx, cy - hy, cz + hz], // 0 LBF
    [cx + hx, cy - hy, cz + hz], // 1 RBF
    [cx + hx, cy + hy, cz + hz], // 2 RTF
    [cx - hx, cy + hy, cz + hz], // 3 LTF
    [cx - hx, cy - hy, cz - hz], // 4 LBB
    [cx + hx, cy - hy, cz - hz], // 5 RBB
    [cx + hx, cy + hy, cz - hz], // 6 RTB
    [cx - hx, cy + hy, cz - hz], // 7 LTB
  ];
  if (rotArmX !== 0 || rotArmZ !== 0) {
    const cxA = Math.cos(rotArmX), sxA = Math.sin(rotArmX);
    const czA = Math.cos(rotArmZ), szA = Math.sin(rotArmZ);
    for (let i = 0; i < 8; i++) {
      let x = corners[i][0] - pivX, y = corners[i][1] - pivY, z = corners[i][2] - pivZ;
      const y1 = y * cxA - z * sxA, z1 = y * sxA + z * cxA;
      y = y1; z = z1;
      const x2 = x * czA - y * szA, y2 = x * szA + y * czA;
      x = x2; y = y2;
      corners[i] = [x + pivX, y + pivY, z + pivZ];
    }
  }

  const u0 = uvBase ? uvBase[0] : 0, v0 = uvBase ? uvBase[1] : 0;
  const du = Math.round(sx), dv = Math.round(sy), dz = Math.round(sz);
  // Faces: [i0(TL), i1(TR), i2(BR), i3(BL), texX, texY, texW, texH, shade]
  const faces = [
    [3, 2, 1, 0, u0 + dz,          v0 + dz, du, dv, 1.03], // front (+z)
    [6, 7, 4, 5, u0 + dz + du + dz, v0 + dz, du, dv, 0.78], // back (-z)
    [7, 3, 0, 4, u0,               v0 + dz, dz, dv, 0.88], // right (-x)
    [2, 6, 5, 1, u0 + dz + du,     v0 + dz, dz, dv, 0.90], // left (+x)
    [7, 6, 2, 3, u0 + dz,          v0,      du, dz, 1.12], // top (+y)
    [0, 1, 5, 4, u0 + dz + du,     v0,      du, dz, 0.70], // bottom (-y)
  ];
  for (let f = 0; f < 6; f++) {
    const fc = faces[f];
    out.push({
      p0: corners[fc[0]], p1: corners[fc[1]], p2: corners[fc[2]], p3: corners[fc[3]],
      tx: fc[4], ty: fc[5], tw: fc[6], th: fc[7], shade: fc[8],
      buf, mirror, solidFn,
    });
  }
}

function projectPoint(p, cosY, sinY, cosP, sinP) {
  // Rotação Yaw (em torno de Y) + Pitch (em torno de X)
  const x1 = p[0] * cosY + p[2] * sinY;
  const z1 = -p[0] * sinY + p[2] * cosY;
  const y2 = p[1] * cosP - z1 * sinP;
  const z2 = p[1] * sinP + z1 * cosP;
  const dist = 58.0;
  const persp = dist / (dist - z2);
  const scale = 4.95 * (CW / 180.0);
  return [CW * 0.5 + x1 * scale * persp, CH * 0.455 - y2 * scale * persp, z2];
}

function rasterizeQuad(q, cosY, sinY, cosP, sinP) {
  const a = projectPoint(q.p0, cosY, sinY, cosP, sinP);
  const b = projectPoint(q.p1, cosY, sinY, cosP, sinP);
  const c = projectPoint(q.p2, cosY, sinY, cosP, sinP);
  const d = projectPoint(q.p3, cosY, sinY, cosP, sinP);

  // Backface cull leve apenas para faces opacas do corpo base; armadura/hat usa 2 lados p/ asas e elmos!
  const cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  if (q.solidFn && cross < 0) return;

  // Rasterização bilinear/barycêntrica via 2 triângulos: (a,b,c) e (a,c,d)
  rasterTri(a, b, c, 0, 0, 1, 0, 1, 1, q);
  rasterTri(a, c, d, 0, 0, 1, 1, 0, 1, q);
}

function rasterTri(v0, v1, v2, u0, t0, u1, t1, u2, t2, q) {
  const denom = (v1[1] - v2[1]) * (v0[0] - v2[0]) + (v2[0] - v1[0]) * (v0[1] - v2[1]);
  if (Math.abs(denom) < 1e-4) return;
  const minX = Math.max(0, Math.floor(Math.min(v0[0], v1[0], v2[0])));
  const maxX = Math.min(CW - 1, Math.ceil(Math.max(v0[0], v1[0], v2[0])));
  const minY = Math.max(0, Math.floor(Math.min(v0[1], v1[1], v2[1])));
  const maxY = Math.min(CH - 1, Math.ceil(Math.max(v0[1], v1[1], v2[1])));
  const invD = 1.0 / denom;
  const shade = q.shade;
  const buf = q.buf;
  const solidFn = q.solidFn;
  const mirror = q.mirror;
  const tw = q.tw, th = q.th, tx = q.tx, ty = q.ty;

  for (let py = minY; py <= maxY; py++) {
    const sy = py + 0.5;
    for (let px = minX; px <= maxX; px++) {
      const sx = px + 0.5;
      const w0 = ((v1[1] - v2[1]) * (sx - v2[0]) + (v2[0] - v1[0]) * (sy - v2[1])) * invD;
      const w1 = ((v2[1] - v0[1]) * (sx - v2[0]) + (v0[0] - v2[0]) * (sy - v2[1])) * invD;
      const w2 = 1.0 - w0 - w1;
      if (w0 < -0.002 || w1 < -0.002 || w2 < -0.002) continue;
      const z = w0 * v0[2] + w1 * v1[2] + w2 * v2[2];
      const idx = py * CW + px;
      if (z <= _zbuf[idx]) continue;

      let u = w0 * u0 + w1 * u1 + w2 * u2;
      let v = w0 * t0 + w1 * t1 + w2 * t2;
      if (u < 0) u = 0; else if (u > 0.9999) u = 0.9999;
      if (v < 0) v = 0; else if (v > 0.9999) v = 0.9999;
      let iu = Math.floor(u * tw);
      let iv = Math.floor(v * th);
      if (mirror) iu = tw - 1 - iu;

      let r, g, bl;
      if (solidFn) {
        const col = solidFn(iu, iv);
        r = col[0]; g = col[1]; bl = col[2];
      } else {
        if (!buf || !buf.ready) continue;
        // Escala UV dinâmica (suporta 64x32 clássico E 256x128 Ultra-HD 4x + ícones 64x64 HD!)
        const texU = mirror ? (1.0 - u) : u;
        let sxTex, syTex;
        if (q.fullTex) {
          sxTex = Math.min(buf.w - 1, Math.floor(texU * buf.w));
          syTex = Math.min(buf.h - 1, Math.floor(v * buf.h));
        } else {
          const scaleX = buf.scaleX || (buf.w / 64);
          const scaleY = buf.scaleY || (buf.h / 32);
          sxTex = Math.min(buf.w - 1, Math.floor((tx + texU * tw) * scaleX));
          syTex = Math.min(buf.h - 1, Math.floor((ty + v * th) * scaleY));
        }
        if (sxTex < 0 || syTex < 0 || sxTex >= buf.w || syTex >= buf.h) continue;
        const ti = (syTex * buf.w + sxTex) * 4;
        if (buf.data[ti + 3] < 128) continue;
        r = buf.data[ti]; g = buf.data[ti + 1]; bl = buf.data[ti + 2];
      }

      _zbuf[idx] = z;
      const oi = idx * 4;
      _pix[oi]     = Math.min(255, Math.round(r * shade));
      _pix[oi + 1] = Math.min(255, Math.round(g * shade));
      _pix[oi + 2] = Math.min(255, Math.round(bl * shade));
      _pix[oi + 3] = 255;
    }
  }
}

// Renderiza a arma real em plano diagonal na mão direita (classic handheld 3rd-person!)
function addHeldWeaponQuad(out, wepBuf) {
  if (!wepBuf || !wepBuf.ready) return;
  // Ancora na mão direita do jogador (x=-6, y=-4..0, z=+2..+12) apontando pra frente e pra cima
  const pivX = -6.0, pivY = 4.0, pivZ = 0.0;
  const rotArmX = -0.32, rotArmZ = 0.08;
  const cxA = Math.cos(rotArmX), sxA = Math.sin(rotArmX);
  const czA = Math.cos(rotArmZ), szA = Math.sin(rotArmZ);
  const toWorld = (x, y, z) => {
    const lx = x - pivX, ly = y - pivY, lz = z - pivZ;
    const y1 = ly * cxA - lz * sxA, z1 = ly * sxA + lz * cxA;
    const x2 = lx * czA - y1 * szA, y2 = lx * szA + y1 * czA;
    return [x2 + pivX, y2 + pivY, z1 + pivZ];
  };
  // Cabo na mão (-6.2, -5.6, +1.6); como o PNG handheld já é diagonal a 45° (BL→TR),
  // alinhar u=+Z e v=+Y posiciona a lâmina exatamente como no Minecraft 3ª pessoa!
  const s = 11.2;
  const hx = -6.2, hy = -5.6, hz = 1.6;
  const pBL = toWorld(hx, hy - 1.6, hz - 1.4);
  const pBR = toWorld(hx, hy - 1.6, hz - 1.4 + s);
  const pTL = toWorld(hx, hy - 1.6 + s, hz - 1.4);
  const pTR = toWorld(hx, hy - 1.6 + s, hz - 1.4 + s);
  // Espessura sutil (3 lâminas paralelas em X)
  [-0.36, 0.0, 0.36].forEach((dx, i) => {
    const sh = (p) => [p[0] + dx, p[1], p[2]];
    out.push({
      p0: sh(pTL), p1: sh(pTR), p2: sh(pBR), p3: sh(pBL),
      tx: 0, ty: 0, tw: wepBuf.w, th: wepBuf.h,
      shade: i === 1 ? 0.92 : 1.05,
      buf: wepBuf, mirror: false, solidFn: null, fullTex: true,
    });
  });
}

function render3DPlayer() {
  _zbuf.fill(-1e9);
  for (let i = 0; i < _pix.length; i += 4) { _pix[i] = 0; _pix[i + 1] = 0; _pix[i + 2] = 0; _pix[i + 3] = 0; }

  const yawRad = (_yawDeg * Math.PI) / 180.0;
  const pitchRad = (_pitchDeg * Math.PI) / 180.0;
  const cosY = Math.cos(yawRad), sinY = Math.sin(yawRad);
  const cosP = Math.cos(pitchRad), sinP = Math.sin(pitchRad);

  const setObj = ARMOR_SETS[_currentArmorId] || { h: '', l: '' };
  const hBuf = getPixelBuffer(setObj.h);
  const lBuf = getPixelBuffer(setObj.l);
  const wBuf = getPixelBuffer(WEP_ICONS[_currentWepId] || '');

  const quads = [];
  // Pose heroica: braço direito levantado segurando arma clássica, braço esquerdo levemente afastado
  const rArm = { rotArmX: -0.32, rotArmZ: 0.08, pivX: -6, pivY: 4, pivZ: 0 };
  const lArm = { rotArmX: 0.14,  rotArmZ: -0.09, pivX: 6,  pivY: 4, pivZ: 0 };

  // 1) Corpo base estilo Minecraft (centrado em Y: cabeça +10, tronco 0, pernas -10)
  addBoxQuads(quads,  0, 10, 0, 8, 8, 8, null, null, { solidFn: BASE_PARTS.head.shade });
  addBoxQuads(quads,  0,  0, 0, 8, 12, 4, null, null, { solidFn: BASE_PARTS.body.shade });
  addBoxQuads(quads, -6,  0, 0, 4, 12, 4, null, null, { solidFn: BASE_PARTS.arm.shade, ...rArm });
  addBoxQuads(quads,  6,  0, 0, 4, 12, 4, null, null, { solidFn: BASE_PARTS.arm.shade, ...lArm });
  addBoxQuads(quads, -2, -12, 0, 4, 12, 4, null, null, { solidFn: BASE_PARTS.leg.shade });
  addBoxQuads(quads,  2, -12, 0, 4, 12, 4, null, null, { solidFn: BASE_PARTS.leg.shade, mirror: true });

  // 2) Camada 2: humanoid_leggings (inflate +0.45)
  if (lBuf && lBuf.ready) {
    addBoxQuads(quads,  0,   0, 0, 8, 12, 4, lBuf, [16, 16], { inflate: 0.45 });
    addBoxQuads(quads, -2, -12, 0, 4, 12, 4, lBuf, [0, 16],  { inflate: 0.45 });
    addBoxQuads(quads,  2, -12, 0, 4, 12, 4, lBuf, [0, 16],  { inflate: 0.45, mirror: true });
  }

  // 3) Camada 1: humanoid (elmo, peitoral, ombros/braços, botas inflate +0.85, hat overlay +1.35)
  if (hBuf && hBuf.ready) {
    addBoxQuads(quads,  0,  10, 0, 8, 8, 8, hBuf, [0, 0],   { inflate: 0.72 });
    addBoxQuads(quads,  0,  10, 0, 8, 8, 8, hBuf, [32, 0],  { inflate: 1.32 });
    addBoxQuads(quads,  0,   0, 0, 8, 12, 4, hBuf, [16, 16], { inflate: 0.88 });
    addBoxQuads(quads, -6,   0, 0, 4, 12, 4, hBuf, [40, 16], { inflate: 0.88, ...rArm });
    addBoxQuads(quads,  6,   0, 0, 4, 12, 4, hBuf, [40, 16], { inflate: 0.88, mirror: true, ...lArm });
    addBoxQuads(quads, -2, -12, 0, 4, 12, 4, hBuf, [0, 16],  { inflate: 0.88 });
    addBoxQuads(quads,  2, -12, 0, 4, 12, 4, hBuf, [0, 16],  { inflate: 0.88, mirror: true });
  }

  // 4) Arma clássica minecraft:item/handheld na mão direita
  addHeldWeaponQuad(quads, wBuf);

  for (let i = 0; i < quads.length; i++) {
    rasterizeQuad(quads[i], cosY, sinY, cosP, sinP);
  }
  simCtx.putImageData(_frame, 0, 0);
  _dirty3D = false;
}

// Controles de rotação (arraste mouse/touch + slider + auto-giro)
simStage.addEventListener('pointerdown', ev => {
  _dragging = true; _dragX = ev.clientX; _dragY = ev.clientY;
  simStage.setPointerCapture(ev.pointerId);
});
simStage.addEventListener('pointermove', ev => {
  if (!_dragging) return;
  const dx = ev.clientX - _dragX, dy = ev.clientY - _dragY;
  _dragX = ev.clientX; _dragY = ev.clientY;
  _yawDeg = (((_yawDeg + dx * 0.9 + 180) % 360) + 360) % 360 - 180;
  _pitchDeg = Math.max(-24, Math.min(24, _pitchDeg + dy * 0.35));
  simYawInput.value = Math.round(_yawDeg);
  simYawVal.textContent = `${Math.round(_yawDeg)}°`;
  _dirty3D = true;
});
simStage.addEventListener('pointerup', () => { _dragging = false; });
simStage.addEventListener('pointercancel', () => { _dragging = false; });
simYawInput.addEventListener('input', () => {
  _yawDeg = +simYawInput.value;
  simYawVal.textContent = `${Math.round(_yawDeg)}°`;
  _autoSpin = false; btnSpin.classList.remove('on');
  _dirty3D = true;
});
btnSpin.addEventListener('click', () => {
  _autoSpin = !_autoSpin;
  btnSpin.classList.toggle('on', _autoSpin);
});

let _lastAnim = 0;
function animateSim(ts) {
  if (_autoSpin && !_dragging && ts - _lastAnim > 33) {
    _lastAnim = ts;
    _yawDeg = (((_yawDeg + 0.9 + 180) % 360) + 360) % 360 - 180;
    simYawInput.value = Math.round(_yawDeg);
    simYawVal.textContent = `${Math.round(_yawDeg)}°`;
    _dirty3D = true;
  }
  if (_dirty3D) render3DPlayer();
  requestAnimationFrame(animateSim);
}
requestAnimationFrame(animateSim);

// Estado da Árvore de Talentos 24 nós (SkillTree.java)
const _treeRanks = {};
function treeRank(id) { return _treeRanks[id] || 0; }
function treeTotalPoints(lvl) { return 1 + (lvl - 1) + Math.floor(lvl / 5) * 2; }
function treeBranchPts(branchId) {
  let s = 0;
  for (let i = 0; i < TREE_NODES.length; i++) {
    if (TREE_NODES[i].branch === branchId) s += treeRank(TREE_NODES[i].id);
  }
  return s;
}
function treeSpentPts() {
  let s = 0;
  for (let i = 0; i < TREE_NODES.length; i++) s += treeRank(TREE_NODES[i].id);
  return s;
}
function treeCanInvest(node, unspent) {
  if (unspent < 1) return false;
  if (treeRank(node.id) >= node.maxRank) return false;
  return treeBranchPts(node.branch) >= node.req;
}
function treeCanRefund(node) {
  const cur = treeRank(node.id);
  if (cur <= 0) return false;
  const bpAfter = treeBranchPts(node.branch) - 1;
  // Só permite reduzir se nenhum nó superior no ramo perder o requisito
  for (let i = 0; i < TREE_NODES.length; i++) {
    const o = TREE_NODES[i];
    if (o.branch === node.branch && o.tier > node.tier && treeRank(o.id) > 0 && bpAfter < o.req) return false;
  }
  return true;
}
function renderSkillTree(lvl) {
  const total = treeTotalPoints(lvl);
  const spent = treeSpentPts();
  const unspent = total - spent;
  const badge = document.getElementById('treePtsBadge');
  badge.classList.toggle('over', unspent < 0);
  badge.textContent = unspent < 0
    ? `⚠ SP: ${unspent} (${spent}/${total})`
    : `SP: ${unspent} / ${total}`;

  const grid = document.getElementById('treeGrid');
  let html = '';
  TREE_BRANCHES.forEach(br => {
    const bp = treeBranchPts(br.id);
    html += `<div class="tree-col"><div class="tree-col-hdr" style="color:${br.color};border-left:3px solid ${br.color}"><span>${br.name}</span><span>${bp} pts</span></div>`;
    TREE_NODES.filter(n => n.branch === br.id).sort((a, b) => a.tier - b.tier).forEach(n => {
      const r = treeRank(n.id);
      const isMax = r >= n.maxRank;
      const isAvail = treeCanInvest(n, unspent);
      const locked = !isMax && r === 0 && bp < n.req;
      const cls = [
        'tree-node',
        n.tier === 6 ? 'keystone' : '',
        isMax ? 'maxed' : (r > 0 ? 'invested' : (isAvail ? 'avail' : (locked ? 'locked' : ''))),
      ].filter(Boolean).join(' ');
      html += `<button type="button" class="${cls}" data-node="${n.id}" title="${n.desc} (Requisito: ${n.req} pts no ramo · Clique +1, Shift/Botão Dir. -1)">` +
        `<div class="tn-top"><span>${n.tier === 6 ? '★ ' : 'T' + n.tier + ' '}${n.name}</span><span class="tn-rank">${r}/${n.maxRank}</span></div>` +
        `<div class="tn-bonus">${n.bonus}</div>` +
        (locked ? `<div class="tn-req">🔒 Req: ${n.req} pts no ramo</div>` : '') +
        `</button>`;
    });
    html += '</div>';
  });
  grid.innerHTML = html;
}
document.getElementById('treeGrid').addEventListener('click', ev => {
  const btn = ev.target.closest('[data-node]'); if (!btn) return;
  const node = TREE_NODES.find(n => n.id === btn.dataset.node); if (!node) return;
  const lvl = +document.getElementById('sLvl').value;
  const unspent = treeTotalPoints(lvl) - treeSpentPts();
  if (ev.shiftKey) {
    if (treeCanRefund(node)) { _treeRanks[node.id] = treeRank(node.id) - 1; updateSim(); }
    return;
  }
  if (treeCanInvest(node, unspent)) { _treeRanks[node.id] = treeRank(node.id) + 1; updateSim(); }
});
document.getElementById('treeGrid').addEventListener('contextmenu', ev => {
  const btn = ev.target.closest('[data-node]'); if (!btn) return;
  ev.preventDefault();
  const node = TREE_NODES.find(n => n.id === btn.dataset.node); if (!node) return;
  if (treeCanRefund(node)) { _treeRanks[node.id] = treeRank(node.id) - 1; updateSim(); }
});
document.getElementById('btnTreeReset').addEventListener('click', () => {
  Object.keys(_treeRanks).forEach(k => delete _treeRanks[k]);
  updateSim();
});

// Estado do simulador de reforja
let _rfAttempts = 0, _rfFails = 0, _rfXpSpent = 0;
let _rfMatSpent = {};
let _showAllSkills = false;

function addMatSpent(label) {
  const m = label.match(/^(\d+)×\s*(.+)$/);
  if (!m) return;
  const qty = +m[1], name = m[2];
  _rfMatSpent[name] = (_rfMatSpent[name] || 0) + qty;
}

function getReforgeBonusChance() {
  return treeRank('runesmith_blessing') * 4;
}

function renderReforgeUI(rank) {
  const tbl = document.getElementById('reforgeTbl');
  const btn = document.getElementById('btnReforge');
  const bonus = getReforgeBonusChance();
  document.getElementById('rfBlessNote').innerHTML = bonus > 0
    ? `· <b style="color:var(--green)">Bênção do Ferreiro: +${bonus}% chance</b>`
    : '';
  let html = '<tr><th>Evolução</th><th>Tier</th><th>Chance</th><th>XP</th><th>Minério / Lingote</th><th>Drop de Monstro / Reino</th></tr>';
  REFORGE_TABLE.forEach(step => {
    const effChance = Math.min(100, step.chance + bonus);
    const cls = step.from === rank ? 'rf-cur' : (step.to <= rank ? 'rf-done' : '');
    const chTxt = bonus > 0 ? `<b>${effChance}%</b> <span class="sub">(${step.chance}+${bonus})</span>` : `<b>${step.chance}%</b>`;
    html += `<tr class="${cls}"><td><b>+${step.from} → +${step.to}</b></td>` +
      `<td style="color:${step.color};font-weight:700">${step.title}</td>` +
      `<td>${chTxt}</td><td>${step.xp} XP</td>` +
      `<td>${step.mat1}</td><td>${step.mat2} <span class="sub">(${step.origin})</span></td></tr>`;
  });
  tbl.innerHTML = html;

  if (rank >= 5) {
    btn.disabled = true;
    btn.textContent = '✦ Máximo atingido (+5 MÍTICO)';
  } else {
    const step = REFORGE_TABLE[rank];
    const effChance = Math.min(100, step.chance + bonus);
    btn.disabled = false;
    btn.textContent = `⚒ Tentar Melhorar (+${step.from} → +${step.to} · ${effChance}%)`;
  }
  document.getElementById('reforgeStats').textContent =
    `Tentativas: ${_rfAttempts} (falhas: ${_rfFails}) · XP gasto: ${_rfXpSpent}`;
}

document.getElementById('btnReforge').addEventListener('click', () => {
  const rank = +sForge.value;
  if (rank >= 5) return;
  const step = REFORGE_TABLE[rank];
  const bonus = getReforgeBonusChance();
  const effChance = Math.min(100, step.chance + bonus);
  _rfAttempts++;
  _rfXpSpent += step.xp;
  addMatSpent(step.mat1);
  addMatSpent(step.mat2);
  const roll = Math.random() * 100;
  const msgEl = document.getElementById('reforgeMsg');
  msgEl.classList.remove('ok', 'fail');
  void msgEl.offsetWidth; // restart CSS animation

  if (roll < effChance) {
    sForge.value = String(step.to);
    msgEl.classList.add('ok');
    msgEl.innerHTML = `<span>✔ <b>SUCESSO!</b> +${step.from} → <b style="color:${step.color}">+${step.to} ${step.title}</b> (rolou ${roll.toFixed(1)}% &lt; ${effChance}%) · +2 Dano / +${step.to >= 3 ? '1 Arm. +0.5 Resist.' : '1 Arm.'}</span>` +
      `<span class="sub" id="reforgeStats"></span>`;
  } else {
    _rfFails++;
    msgEl.classList.add('fail');
    msgEl.innerHTML = `<span>✖ <b>Falha na forja!</b> (+${step.from} → +${step.to}, chance ${effChance}%, rolou ${roll.toFixed(1)}%). XP e materiais consumidos, mas <b>seu item está intacto!</b></span>` +
      `<span class="sub" id="reforgeStats"></span>`;
  }
  updateSim();
});

document.getElementById('btnReforgeReset').addEventListener('click', () => {
  sForge.value = '0';
  _rfAttempts = 0; _rfFails = 0; _rfXpSpent = 0; _rfMatSpent = {};
  const msgEl = document.getElementById('reforgeMsg');
  msgEl.classList.remove('ok', 'fail');
  msgEl.innerHTML = `<span>Reforja resetada para <b>+0 Comum</b>.</span><span class="sub" id="reforgeStats"></span>`;
  updateSim();
});

document.getElementById('btnShowClassSkills').addEventListener('click', () => {
  _showAllSkills = false;
  document.getElementById('btnShowClassSkills').classList.add('on');
  document.getElementById('btnShowAllSkills').classList.remove('on');
  updateSim();
});
document.getElementById('btnShowAllSkills').addEventListener('click', () => {
  _showAllSkills = true;
  document.getElementById('btnShowAllSkills').classList.add('on');
  document.getElementById('btnShowClassSkills').classList.remove('on');
  updateSim();
});

// Quando o usuário troca a classe, sincroniza os 3 atalhos padrão dela (ainda 100% livres depois!)
sCls.addEventListener('change', () => {
  const c = SIM[+sCls.value] || SIM[0];
  sSkill1.value = `${c.slug}_1`;
  sSkill2.value = `${c.slug}_2`;
  sSkill3.value = `${c.slug}_3`;
});

function updateSim() {
  if (!SIM.length) return;
  const c = SIM[+sCls.value] || SIM[0];
  const tier = +sTier.value;
  const forge = +sForge.value;
  const lvl = +document.getElementById('sLvl').value;
  const pow = +document.getElementById('sPow').value;
  const vit = +document.getElementById('sVit').value;
  const arc = +document.getElementById('sArc').value;
  document.getElementById('sLvlVal').textContent = lvl;
  document.getElementById('sPowVal').textContent = pow;
  document.getElementById('sVitVal').textContent = vit;
  document.getElementById('sArcVal').textContent = arc;

  // Renderiza Árvore de Talentos (24 nós)
  renderSkillTree(lvl);

  // Armadura selecionada (auto segue classe/tier, ou qualquer um dos 31 conjuntos)
  const armorId = sArmorSet.value === 'auto' ? `${c.slug}_${tier}` : sArmorSet.value;
  const am = ARMOR_META[armorId] || ARMOR_META['guerreiro_3'];
  _currentArmorId = armorId;

  // Talentos ativos
  const rSharp = treeRank('sharp_blade');
  const rCrit = treeRank('crit_chance');
  const rDev = treeRank('devastating_blow');
  const rUlt = treeRank('class_ultimate');
  const rRes = treeRank('astral_reservoir');
  const rMed = treeRank('ethereal_meditation');
  const rMyst = treeRank('mystic_power');
  const rHaste = treeRank('runic_haste');
  const rEcon = treeRank('arcane_economy');
  const rTitan = treeRank('titan_blood');
  const rAdam = treeRank('adamant_skin');
  const rSov = treeRank('realm_sovereign');

  // Arma selecionada (clássica handheld)
  const wepChoice = sWep.value;
  const resolvedWepId = wepChoice === 'class' ? `${c.slug}_${tier}_arma` : wepChoice;
  const wm = WEP_META.find(w => w.id === wepChoice) || WEP_META[0];
  const classWepBase = tier === 1 ? 7 : (tier === 2 ? 10 : 12);
  const wepBaseDmg = wepChoice === 'class' ? classWepBase : wm.baseDmg;
  const dmgBonusPct = rSharp * 4 + rUlt * 10;
  const finalWepDmg = (wepBaseDmg + forge * 2) * (1 + dmgBonusPct / 100);
  _currentWepId = resolvedWepId;
  _dirty3D = true;

  // Prévia título & specs
  const rfTitle = forge === 0 ? 'Comum' : REFORGE_TABLE[forge - 1].title;
  const totalTough = am.tough + (forge >= 3 ? (forge - 2) * 0.5 : 0) + rAdam * 0.5;
  const totalArmorDef = am.def + forge * am.pieces + rAdam * 1.5;
  document.getElementById('simTitle').textContent = am.name;
  document.getElementById('simArmorSub').textContent =
    `${am.pieces} peça(s) · ${totalArmorDef.toFixed(1)} def · Tough ${totalTough.toFixed(1)}${rSov ? ' · Set -1p' : ''}`;
  // Label amigável (Guerreiro usa Machados reais AxeItem — nunca espadas!)
  const GUERREIRO_AXE_NAMES = {
    1: '🪓 Machado do Recruta',
    2: '🪓 Machado do Berserker',
    3: '🪓 Machado do Senhor da Guerra'
  };
  const resolvedWepLabel = (wepChoice === 'class' && c.slug === 'guerreiro')
    ? `${GUERREIRO_AXE_NAMES[tier]} (${resolvedWepId})`
    : (wm.id === 'class' ? resolvedWepId : `${wm.name} (${resolvedWepId})`);
  document.getElementById('simWepSub').textContent =
    `Arma: ${resolvedWepLabel} ${forge > 0 ? `+${forge} [${rfTitle}]` : '[Comum]'} · ${finalWepDmg.toFixed(1)} dmg`;

  // Buffs (+) & Debuffs (−) reais (ArmorSetEffects.java)
  document.getElementById('simBuffs').textContent = am.buffs;
  document.getElementById('simDebuffs').textContent = am.debuffs;
  const reqSetPieces = rSov ? Math.max(2, am.pieces - 1) : am.pieces;
  document.getElementById('simFullSet').textContent = `★ Conjunto Completo (${reqSetPieces} peça${reqSetPieces > 1 ? 's' : ''}${rSov && am.pieces > 2 ? ' · Soberano' : ''}): ${am.full}`;

  // KPIs exatos conforme RpgEvents.java + ArmorSetEffects.java + SkillTree.java + ReforgeSystem.java
  const bonusHp = Math.min(60, 2 * (lvl - 1) + 4 * vit);
  const effectiveHp = 20 + Math.floor(bonusHp / 4) * 4 + rTitan * 4;
  const maxMana = 100 + Math.max(0, lvl - 1) * 5 + (am.manaMax || 0) + rRes * 20;
  const baseRegen = 5 + Math.floor(lvl / 5) + arc;
  const mithrilBonus = am.mithrilRegenPct ? Math.max(1, Math.round(baseRegen * 0.15)) : 0;
  const manaRegen = Math.round((baseRegen + (am.manaRegen || 0) + mithrilBonus) * (1 + 0.15 * rMed));
  const manaCostMult = (am.manaCostMult || 1.0) * Math.max(0.4, 1 - 0.08 * rEcon);
  const cdrPct = Math.min(70, arc * 6 + rHaste * 7);
  const critPct = 5 + rCrit * 5;

  // Escala de habilidades: RpgEvents.java powerScale = (1 + min(1.5, (lv-1)*0.06)) * (1 + 0.08*pow + 0.06*myst + 0.10*ult)
  const lvlScale = 1.0 + Math.min(1.5, (lvl - 1) * 0.06);
  const powMult = 1.0 + 0.08 * pow + 0.06 * rMyst + 0.10 * rUlt;
  const totalSkillMult = lvlScale * powMult;

  const kbPct = Math.round(((am.kb || 0) + rDev * 0.05) * 100);
  document.getElementById('kArmor').textContent = `${totalArmorDef.toFixed(totalArmorDef % 1 ? 1 : 0)} · T${totalTough.toFixed(1)}${kbPct ? ` · ${kbPct}%KB` : ''}`;
  document.getElementById('kWepDmg').textContent = `${finalWepDmg.toFixed(finalWepDmg % 1 ? 1 : 0)} dmg${forge ? ` (+${forge*2})` : ''}`;
  document.getElementById('kCrit').textContent = `${critPct}% · +${dmgBonusPct}%`;
  document.getElementById('kHp').textContent = `${effectiveHp} HP (${effectiveHp/2} ❤)`;
  document.getElementById('kMana').textContent = `${maxMana} MP · +${manaRegen}/s`;
  document.getElementById('kMult').textContent = `×${totalSkillMult.toFixed(2)} · -${cdrPct}% · ${Math.round(manaCostMult*100)}%`;

  // Status do Ultimate Tier-3
  document.getElementById('simUltStatus').innerHTML = rUlt > 0
    ? '<b style="color:var(--green)">✔ Ultimate de Classe liberado!</b> (sobrevivência + Criativo)'
    : '<span>🔒 Ultimate T3 requer <b>Ultimate de Classe</b> (Fúria Bélica T6) ou Criativo</span>';

  // Live Quick-Cast Badges [R], [G] e [V]
  const sk1 = SKILLS_24.find(s => s.id === sSkill1.value) || SKILLS_24[0];
  const sk2 = SKILLS_24.find(s => s.id === sSkill2.value) || SKILLS_24[1];
  const sk3 = SKILLS_24.find(s => s.id === sSkill3.value) || SKILLS_24[2];
  const cdrMult = 1 - cdrPct / 100;
  document.getElementById('qc1Name').textContent = sk1.short;
  document.getElementById('qc1Meta').textContent = `${Math.ceil(sk1.cost * manaCostMult)} MP · ${(sk1.cd * cdrMult).toFixed(1)}s`;
  document.getElementById('qc2Name').textContent = sk2.short;
  document.getElementById('qc2Meta').textContent = `${Math.ceil(sk2.cost * manaCostMult)} MP · ${(sk2.cd * cdrMult).toFixed(1)}s`;
  document.getElementById('qc3Name').textContent = sk3.short;
  document.getElementById('qc3Meta').textContent = `${Math.ceil(sk3.cost * manaCostMult)} MP · ${(sk3.cd * cdrMult).toFixed(1)}s`;

  // Atualiza tabela do Martelo Rúnico (com Bênção do Ferreiro!)
  renderReforgeUI(forge);

  // Tabela de habilidades (equipadas + classe, ou todas as 24!)
  const list = _showAllSkills
    ? SKILLS_24
    : SKILLS_24.filter(s => s.slug === c.slug || s.id === sk1.id || s.id === sk2.id || s.id === sk3.id);
  let rows = '<tr><th>Habilidade / ID</th><th>Classe</th><th>Dano / Efeito</th><th>Mana</th><th>Recarga</th></tr>';
  list.forEach(sk => {
    const isR1 = sk.id === sk1.id, isR2 = sk.id === sk2.id, isR3 = sk.id === sk3.id;
    const tags = (sk.ult ? '<span class="skill-tag r3">★ ULT</span>' : '') +
      (isR1 ? '<span class="skill-tag r1">⚡1 [R]</span>' : '') +
      (isR2 ? '<span class="skill-tag r2">⚡2 [G]</span>' : '') +
      (isR3 ? '<span class="skill-tag r3">⚡3 [V]</span>' : '');
    const effCost = Math.ceil(sk.cost * manaCostMult);
    const effCd = (sk.cd * cdrMult).toFixed(1);
    let valTxt;
    if (sk.dmg > 0 && sk.heal) {
      valTxt = `<b>${Math.round(sk.dmg * totalSkillMult)}</b> / <b>+${Math.round(sk.heal * totalSkillMult)} HP</b> <span class="sub">(${sk.type})</span>`;
    } else if (sk.dmg > 0) {
      valTxt = `<b>${Math.round(sk.dmg * totalSkillMult)}</b> <span class="sub">(${sk.type})</span>`;
    } else if (sk.heal) {
      valTxt = `<b>+${Math.round(sk.heal * totalSkillMult)} HP</b> <span class="sub">(${sk.type})</span>`;
    } else {
      valTxt = `<span class="sub">${sk.type}</span>`;
    }
    rows += `<tr><td><b>${sk.n}</b>${tags}<div class="sub" style="font-size:.74em"><code>${sk.id}</code> · anim: <code>${sk.anim}</code></div></td>` +
      `<td>${sk.cls}</td><td>${valTxt}</td><td>${effCost}${manaCostMult > 1.001 ? ' <span style="color:var(--red)">▲</span>' : (manaCostMult < 0.999 ? ' <span style="color:var(--green)">▼</span>' : '')}</td><td>${effCd}s</td></tr>`;
  });
  document.getElementById('simSkills').innerHTML = rows;
}
['sCls','sTier','sArmorSet','sWep','sSkill1','sSkill2','sSkill3','sForge','sLvl','sPow','sVit','sArc']
  .forEach(id => document.getElementById(id).addEventListener('input', updateSim));
updateSim();

// Catálogo
let filtro = 'todos', termo = '';
function filtrar(){ let vis = 0;
  document.querySelectorAll('#grade .card').forEach(c => {
    const ok = (filtro === 'todos' || c.dataset.cat === filtro) && (!termo || (c.dataset.search + ' ' + c.textContent).toLowerCase().includes(termo));
    c.classList.toggle('hidden', !ok); if (ok) vis++;
  });
  document.getElementById('semres').hidden = vis > 0;
}
document.getElementById('filtros').addEventListener('click', ev => { const b = ev.target.closest('.chip'); if(!b) return;
  document.querySelectorAll('#filtros .chip').forEach(x => x.classList.remove('on')); b.classList.add('on'); filtro = b.dataset.f; filtrar(); });
document.getElementById('busca').addEventListener('input', ev => { termo = ev.target.value.toLowerCase().trim(); filtrar(); const c = document.getElementById('catalogo'); if (termo && c) c.scrollIntoView({behavior:'smooth'}); });

document.querySelectorAll('.hot').forEach(h => h.addEventListener('click', () => {
  document.getElementById('mapinfo').innerHTML = '<b>' + h.dataset.t + '</b> — ' + h.dataset.d; }));

document.querySelectorAll('[data-count]').forEach(el => { const alvo = +el.dataset.count; let n = 0;
  const iv = setInterval(() => { n += Math.max(1, Math.ceil(alvo/25)); if (n >= alvo) { n = alvo; clearInterval(iv); } el.textContent = n; }, 25); });
</script></body></html>
"""

out = ROOT / "artefato-aetheria-rpg.html"
n_items = len(list((BP / "items").glob("*.json"))) if (BP / "items").is_dir() else 0
n_blocks = len(list((BP / "blocks").glob("*.json"))) if (BP / "blocks").is_dir() else 0
n_ents = len([p for p in (BP / "entities").glob("*.json") if p.stem != "player_anim"]) if (BP / "entities").is_dir() else 0
n_recs = len(list((BP / "recipes").glob("*.json"))) if (BP / "recipes").is_dir() else 0
html = (
    HTML.replace("%%SETS%%", SETS_URI)
    .replace("%%POSTER%%", POSTER)
    .replace("%%MAP%%", MAP)
    .replace("%%CARDS%%", CARDS)
    .replace("%%CHIPS%%", CHIPS)
    .replace("%%BOSSES%%", BOSSES)
    .replace("%%DATAJSON%%", DATA_JSON)
    .replace("%%SIMJSON%%", SIM_JSON)
    .replace("%%ARMORSETSJSON%%", ARMOR_SETS_JSON)
    .replace("%%ARMORMETAJSON%%", ARMOR_META_JSON)
    .replace("%%WEPICONSJSON%%", WEP_ICONS_JSON)
    .replace("%%WEPMETAJSON%%", WEP_META_JSON)
    .replace("%%SKILLS24JSON%%", SKILLS_24_JSON)
    .replace("%%TREEBRANCHESJSON%%", TREE_BRANCHES_JSON)
    .replace("%%TREENODESJSON%%", TREE_NODES_JSON)
    .replace("%%REFORGETABLEJSON%%", REFORGE_TABLE_JSON)
    .replace("%%NITEMS%%", str(n_items))
    .replace("%%NBLOCKS%%", str(n_blocks))
    .replace("%%NENTS%%", str(n_ents))
    .replace("%%NRECS%%", str(n_recs))
    .replace("%%NBOSSES%%", str(boss_count or 4))
    .replace("%%NFILES%%", str(N_FILES))
    .replace("%%JAVA_SIZE%%", JAVA_SIZE)
    .replace("%%JAVA_NITEMS%%", str(JAVA_NITEMS))
    .replace("%%JAVA_NEGGS%%", str(JAVA_NEGGS))
    .replace("%%JAVA_NBLOCKS%%", str(JAVA_NBLOCKS))
    .replace("%%JAVA_N3D%%", str(JAVA_N3D))
    .replace("%%JAVA_NRECS%%", str(JAVA_NRECS))
    .replace("%%JAVA_NFEATS%%", str(JAVA_NFEATS))
)
out.write_text(html, encoding="utf-8")
print(f"OK -> {out.name} ({out.stat().st_size/1024:.0f} KB) | catalogo={len(CATALOG)} chefes={boss_count} classes={len(CLASSES)} arquivos={N_FILES}")
