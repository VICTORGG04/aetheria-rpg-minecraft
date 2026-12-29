import json, glob, os, shutil

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B, R = 'AetheriaRPG_BP', 'AetheriaRPG_RP'
load = lambda f: json.load(open(f, encoding='utf-8-sig'))

def save(f, d):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, 'w', encoding='utf-8') as out:
        json.dump(d, out, indent=2, ensure_ascii=False)
        out.write('\n')

INTERACT_MAP = {
    'class_scroll': 'action.interact.aetheria_class',
    'ability_amulet': 'action.interact.aetheria_skills',
    'aetheria_map': 'action.interact.aetheria_map',
    'aetheria_guide': 'action.interact.aetheria_guide',
    'performance_charm': 'action.interact.aetheria_perf',
    'animator_orb': 'action.interact.aetheria_emote',
    'ancestral_totem': 'action.interact.aetheria_boss',
    'umbral_totem': 'action.interact.aetheria_boss',
    'eclipse_sigil': 'action.interact.aetheria_boss',
    'companion_charm': 'action.interact.aetheria_wolf',
    'rift_crystal': 'action.interact.aetheria_rift',
    'runic_hammer': 'action.interact.aetheria_forge',
    'dimensional_compass': 'action.interact.aetheria_portal',
    'celestial_blade': 'action.interact.aetheria_cast',
    'ignis_greatsword': 'action.interact.aetheria_cast',
    'aether_lance': 'action.interact.aetheria_cast',
    'mage_staff': 'action.interact.aetheria_cast',
    'varinha_simples': 'action.interact.aetheria_cast',
    'twilight_bow': 'action.interact.aetheria_cast',
    'cajado_sombrio': 'action.interact.aetheria_cast',
    'lira_do_bardo': 'action.interact.aetheria_cast',
    'machado_do_guerreiro': 'action.interact.aetheria_cast',
    'martelo_do_paladino': 'action.interact.aetheria_cast',
    'punhal_carmesim': 'action.interact.aetheria_cast',
    'adaga_do_assassino': 'action.interact.aetheria_cast',
}

# 1. Normaliza itens p/ schema 1.21.40 + icon.textures.default + botões touch mobile
for f in glob.glob(B + '/items/*.json'):
    d = load(f)
    d['format_version'] = '1.21.40'
    c = d['minecraft:item']['components']
    n = os.path.basename(f)[:-5]

    # Corrige minecraft:icon -> {"textures": {"default": ...}}
    ic = c.get('minecraft:icon')
    if isinstance(ic, str):
        c['minecraft:icon'] = {'textures': {'default': ic}}
    elif isinstance(ic, dict) and 'texture' in ic:
        c['minecraft:icon'] = {'textures': {'default': ic['texture']}}

    eq = c.pop('minecraft:equipable', None)
    df = c.pop('minecraft:defense', None)
    if eq:
        prot = df['value'] if isinstance(df, dict) else 2
        c['minecraft:wearable'] = {'slot': eq['slot'], 'protection': prot}
        c['minecraft:max_stack_size'] = 1
        c['minecraft:enchantable'] = {
            'slot': {
                'slot.armor.head': 'armor_head',
                'slot.armor.chest': 'armor_torso',
                'slot.armor.legs': 'armor_legs',
                'slot.armor.feet': 'armor_feet',
            }[eq['slot']],
            'value': 14,
        }
    if 'minecraft:damage' in c:
        c['minecraft:hand_equipped'] = True
        c['minecraft:max_stack_size'] = 1
        if 'minecraft:enchantable' in c:
            c['minecraft:enchantable']['slot'] = 'sword'

    # Botão touch nativo para iOS / Android
    if n in INTERACT_MAP:
        c['minecraft:interact_button'] = INTERACT_MAP[n]
    elif n.startswith('rune_'):
        c['minecraft:interact_button'] = 'action.interact.aetheria_rune'
    elif n.endswith('_arma'):
        c['minecraft:interact_button'] = 'action.interact.aetheria_cast'

    save(f, d)

# 2. Normaliza blocos (BP e RP/blocks.json)
for f in glob.glob(B + '/blocks/*.json'):
    d = load(f)
    d['format_version'] = '1.21.40'
    c = d['minecraft:block']['components']
    if isinstance(c.get('minecraft:light_emission'), dict):
        c['minecraft:light_emission'] = c['minecraft:light_emission']['light_level']
    if isinstance(c.get('minecraft:loot'), dict):
        c['minecraft:loot'] = c['minecraft:loot']['table']
    if isinstance(c.get('minecraft:display_name'), dict):
        c['minecraft:display_name'] = 'tile.' + d['minecraft:block']['description']['identifier'] + '.name'
    save(f, d)

if os.path.exists(R + '/blocks.json'):
    rb = load(R + '/blocks.json')
    new_rb = {'format_version': '1.1.0'}
    for k, v in rb.items():
        if k == 'format_version':
            continue
        nk = k if ':' in k else f'aetheria:{k}'
        new_rb[nk] = v
    save(R + '/blocks.json', new_rb)

# 3. Geração natural de minérios
for f in glob.glob(B + '/features/*.json'):
    d = load(f)
    o = d['minecraft:ore_feature']
    if 'replace_rules' in o:
        rr = o.pop('replace_rules')[0]
        o['places_block'] = rr['places_block']
        o['may_replace'] = [{'name': 'minecraft:stone'}, {'name': 'minecraft:deepslate'}]
    save(f, d)

for f in glob.glob(B + '/feature_rules/*.json'):
    d = load(f)
    d['format_version'] = '1.13.0'
    r = d['minecraft:feature_rules']
    cd = r['conditions']
    ds = cd.pop('minecraft:distribution', None)
    if ds:
        ax = lambda a, b: {'distribution': 'uniform', 'extent': [a, b]}
        y = ds['coordinate_range']['y']
        r['distribution'] = {
            'iterations': ds['iterations'],
            'scatter_chance': ds['scatter_chance'],
            'coordinate_eval_order': 'xzy',
            'x': ax(0, 16),
            'y': ax(y['min'], y['max']),
            'z': ax(0, 16),
        }
        cd['placement_pass'] = 'underground_pass'
    save(f, d)

# 4. Receitas (shaped, shapeless e furnace 100% válidas em 1.21.40)
for f in glob.glob(B + '/recipes/*.json'):
    d = load(f)
    if 'minecraft:recipe_furnace' in d:
        d['format_version'] = '1.20.10'
        rf = d['minecraft:recipe_furnace']
        rf['tags'] = ['furnace', 'blast_furnace']
        if isinstance(rf.get('output'), dict):
            rf['output'] = rf['output']['item']
        inp = rf['input'] if isinstance(rf['input'], str) else rf['input']['item']
        rf['unlock'] = [{'item': inp}]
    else:
        d['format_version'] = '1.21.40'
        for k, v in d.items():
            if k.startswith('minecraft:recipe_sh'):
                ing = list(v.get('key', {}).values()) or v.get('ingredients', [])
                items = [i for i in ing if i.get('item') != 'minecraft:stick'] or ing
                v.setdefault('unlock', [{'item': items[0]['item']}])
    save(f, d)

# 5. NPCs protegidos e persistentes
for f in glob.glob(B + '/entities/npc_*.json'):
    d = load(f)
    c = d['minecraft:entity']['components']
    c['minecraft:damage_sensor'] = {'triggers': [{'cause': 'all', 'deals_damage': False}]}
    c.pop('minecraft:behavior.random_stroll', None)
    c['minecraft:persistent'] = {}
    c['minecraft:pushable'] = {'is_pushable': False, 'is_pushable_by_piston': False}
    save(f, d)

# 6. Remove override destrutivo do player e corrige pasta animations/
if os.path.exists(B + '/entities/player_anim.json'):
    os.remove(B + '/entities/player_anim.json')
if os.path.exists(R + '/animation_controllers'):
    shutil.rmtree(R + '/animation_controllers')
if os.path.exists(R + '/animation'):
    if os.path.exists(R + '/animations'):
        shutil.rmtree(R + '/animations')
    os.rename(R + '/animation', R + '/animations')

# 7. Colisão e escala dos mobs e chefões
MOB_BOUNDS = (
    ('goblin_scout', 0.6, 1.5, None),
    ('crystal_golem', 1.1, 1.9, 1.15),
    ('ancient_golem', 1.3, 2.2, 1.5),
    ('shadow_queen', 0.7, 1.9, 1.2),
    ('eclipse_archon', 0.9, 2.3, 1.45),
    ('cinder_demon', 0.8, 2.0, None),
    ('ignis_overlord', 1.4, 2.6, 1.5),
    ('aether_valkyrie', 0.75, 2.0, None),
    ('void_wraith', 0.75, 2.05, None),
)
for n, w, ht, sc in MOB_BOUNDS:
    f = f'{B}/entities/{n}.json'
    if not os.path.exists(f):
        continue
    d = load(f)
    c = d['minecraft:entity']['components']
    c['minecraft:collision_box'] = {'width': w, 'height': ht}
    if sc:
        c['minecraft:scale'] = {'value': sc}
    save(f, d)

# 8. Textos de blocos e botões touch mobile
TOUCH_LABELS_PT = {
    'action.interact.aetheria_class': '⚔ Escolher Classe',
    'action.interact.aetheria_skills': '✨ Habilidades',
    'action.interact.aetheria_cast': '⚡ Conjurar / Menu',
    'action.interact.aetheria_map': '🗺 Viajar',
    'action.interact.aetheria_guide': '📖 Guia RPG',
    'action.interact.aetheria_perf': '⚡ Config / HUD',
    'action.interact.aetheria_emote': '🎬 Emotes',
    'action.interact.aetheria_boss': '⚠ Despertar Chefe',
    'action.interact.aetheria_wolf': '🐺 Invocar Lobo',
    'action.interact.aetheria_rift': '🌀 Fenda Arcana',
    'action.interact.aetheria_forge': '⚒ Forja Rúnica',
    'action.interact.aetheria_rune': '🔮 Usar Runa',
    'action.interact.aetheria_portal': '🌀 Portal dos Reinos',
}
TOUCH_LABELS_EN = {
    'action.interact.aetheria_class': '⚔ Choose Class',
    'action.interact.aetheria_skills': '✨ Abilities',
    'action.interact.aetheria_cast': '⚡ Cast / Menu',
    'action.interact.aetheria_map': '🗺 Fast Travel',
    'action.interact.aetheria_guide': '📖 RPG Guide',
    'action.interact.aetheria_perf': '⚡ Settings / HUD',
    'action.interact.aetheria_emote': '🎬 Emotes',
    'action.interact.aetheria_boss': '⚠ Awaken Boss',
    'action.interact.aetheria_wolf': '🐺 Summon Wolf',
    'action.interact.aetheria_rift': '🌀 Arcane Rift',
    'action.interact.aetheria_forge': '⚒ Runic Forge',
    'action.interact.aetheria_rune': '🔮 Use Rune',
    'action.interact.aetheria_portal': '🌀 Realm Portal',
}
BLOCK_PT = {
    'aco_ore': 'Minério de Aço Rochoso',
    'adamantita_ore': 'Minério de Adamantita',
    'ambar_ore': 'Minério de Âmbar',
    'mithril_ore': 'Minério de Mithril',
    'mithril_block': 'Bloco de Mithril',
    'runestone_block': 'Bloco de Runestone',
    'pyra_obsidian': 'Obsidiana de Pyra',
    'ash_crust': 'Crosta de Cinzas',
    'soul_magma_crystal': 'Cristal de Magma das Almas',
    'ignis_ore': 'Minério de Ignis Infernal',
    'aether_ore': 'Minério de Éter Celeste',
    'aether_stone': 'Pedra Etérea',
    'aether_crystal_block': 'Cristal de Éter',
    'portal_core_block': 'Núcleo de Portal Dimensional',
}
for f in glob.glob(R + '/texts/*.lang'):
    t = open(f, encoding='utf-8').read()
    is_en = f.endswith('en_US.lang')
    for bf in glob.glob(B + '/blocks/*.json'):
        i = load(bf)['minecraft:block']['description']['identifier']
        k = 'tile.' + i + '.name='
        if k not in t:
            short = i.split(':')[1]
            t = t.rstrip('\n') + '\n' + k + BLOCK_PT.get(short, short.replace('_', ' ').title()) + '\n'
    labels = TOUCH_LABELS_EN if is_en else TOUCH_LABELS_PT
    for lk, lv in labels.items():
        if (lk + '=') not in t:
            t = t.rstrip('\n') + f'\n{lk}={lv}\n'
    open(f, 'w', encoding='utf-8').write(t)
