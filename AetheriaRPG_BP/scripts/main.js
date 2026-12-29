// Aetheria RPG v4.0.1 — Mobile Touch Edition (Script API Estável 2.0.0+, zero Beta APIs)
import { world, system, ItemStack, BlockVolume, EntityComponentTypes, EntityDamageCause, EquipmentSlot } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";

const XP_TABLE = {
  "aetheria:goblin_scout": 35,
  "aetheria:shadow_skeleton": 55,
  "aetheria:crystal_golem": 90,
  "aetheria:magma_crawler": 95,
  "aetheria:cinder_demon": 110,
  "aetheria:soul_reaper": 135,
  "aetheria:aether_valkyrie": 130,
  "aetheria:void_wraith": 150,
  "aetheria:ancient_golem": 600,
  "aetheria:ignis_overlord": 1400,
  "aetheria:shadow_queen": 1000,
  "aetheria:eclipse_archon": 1800
};
const MOB_NAMES = {
  "aetheria:goblin_scout": "Batedor Goblin",
  "aetheria:shadow_skeleton": "Esqueleto Sombrio",
  "aetheria:crystal_golem": "Golem de Cristal",
  "aetheria:magma_crawler": "Rastejador de Magma",
  "aetheria:cinder_demon": "Demônio das Brasas",
  "aetheria:soul_reaper": "Ceifador de Almas",
  "aetheria:aether_valkyrie": "Sentinela Celeste",
  "aetheria:void_wraith": "Espectro do Vazio",
  "aetheria:ancient_golem": "GOLEM ANCESTRAL",
  "aetheria:ignis_overlord": "IGNAROTH — SENHOR DAS CINZAS",
  "aetheria:shadow_queen": "RAINHA SOMBRIA",
  "aetheria:eclipse_archon": "ARCONTE DO ECLIPSE"
};
const combos = new Map();
const gearWarn = new Map();
const hudAlerts = new Map(); const hudAlertShown = new Map();
const activeRifts = new Map();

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

// Nível mínimo por equipamento tierizado
const LEVEL_REQ = {
  "aco_sword": 5, "aco_axe": 5, "aco_helmet": 5, "aco_chestplate": 5, "aco_boots": 5, "mage_staff": 5,
  "mithril_sword": 10, "mithril_axe": 10, "mithril_helmet": 10, "mithril_chestplate": 10, "mithril_boots": 10,
  "ignis_greatsword": 12, "ignis_battleaxe": 12, "aether_lance": 14, "aether_wings_chestplate": 14,
  "runeblade": 15, "runica_helmet": 15, "runica_chestplate": 15, "runica_boots": 15, "celestial_blade": 15,
  "lamina_do_abismo": 20, "elmo_do_abismo": 20, "manto_sombrio": 20,
  "machado_do_guerreiro": 10, "martelo_do_paladino": 10, "punhal_carmesim": 10, "adaga_do_assassino": 10, "cajado_sombrio": 10,
  "adamantita_sword": 25, "adamantita_axe": 25, "adamantita_helmet": 25, "adamantita_chestplate": 25, "adamantita_boots": 25
};

const CLASS_KEY = {
  "Guerreiro": "guerreiro", "Bruxo": "bruxo", "Mago": "mago", "Paladino": "paladino",
  "Vampiro": "vampiro", "Bardo": "bardo", "Arqueiro": "arqueiro", "Assassino": "assassino"
};
for (const k of Object.values(CLASS_KEY)) {
  for (const [t, lv] of [[1, 1], [2, 10], [3, 20]]) {
    for (const s of ["capacete", "peitoral", "calcas", "botas", "arma"]) LEVEL_REQ[`${k}_${t}_${s}`] = lv;
  }
}

const OLD_WEAPONS = {
  "machado_do_guerreiro": ["guerreiro", 2],
  "martelo_do_paladino": ["paladino", 2],
  "punhal_carmesim": ["vampiro", 2],
  "adaga_do_assassino": ["assassino", 2],
  "cajado_sombrio": ["bruxo", 2],
  "mage_staff": ["mago", 1],
  "varinha_simples": ["mago", 1],
  "twilight_bow": ["arqueiro", 2],
  "lira_do_bardo": ["bardo", 2],
  "ignis_greatsword": ["*", 3],
  "ignis_battleaxe": ["*", 3],
  "aether_lance": ["*", 3],
  "celestial_blade": ["*", 4]
};
const SET_TEXT = {
  guerreiro: "Força e Resistência",
  bruxo: "Resistência e aura de decomposição",
  mago: "Mana extra e Regeneração",
  paladino: "Resistência e cura para aliados",
  vampiro: "Roubo de vida, Velocidade e visão noturna",
  bardo: "Velocidade e Regeneração em grupo",
  arqueiro: "Velocidade, Salto e dano de habilidade",
  assassino: "Velocidade e invisibilidade agachado"
};

const valid = (e) => { try { return typeof e?.isValid === "function" ? e.isValid() : Boolean(e?.isValid); } catch { return false; } };

function weaponInfo(id) {
  const n = id.split(":")[1] ?? "";
  const m = n.match(/^([a-z]+)_([123])_arma$/);
  return m ? [m[1], Number(m[2])] : OLD_WEAPONS[n];
}

function isForgeableWeapon(id) {
  if (!id || !id.startsWith("aetheria:")) return false;
  const n = id.split(":")[1];
  return Boolean(weaponInfo(id) || n.endsWith("_sword") || n.endsWith("_axe") || n === "runeblade" || n === "lamina_do_abismo" || n === "celestial_blade" || n === "ignis_greatsword" || n === "ignis_battleaxe" || n === "aether_lance");
}

function classStageOf(p) { const lvl = p.getDynamicProperty("aetheria_level") ?? 1; return lvl >= 20 ? 3 : lvl >= 10 ? 2 : 1; }
function gearOf(p) {
  const g = { pieces: 0, tier: 0, weapon: 0, foreign: 0 };
  const mine = CLASS_KEY[p.getDynamicProperty("aetheria_class")];
  try {
    const eq = p.getComponent(EntityComponentTypes.Equippable);
    if (mine) {
      // Armadura de classe VIRTUAL: automática, evolui com o nível e não ocupa inventário.
      // Estágio 1 (Nv 1-9) = conjunto parcial; Estágios 2-3 (Nv 10+/20+) = completo.
      const st = classStageOf(p);
      g.pieces = st >= 2 ? 4 : 2;
      g.tier = st;
    } else {
      const tiers = [];
      for (const slot of [EquipmentSlot.Head, EquipmentSlot.Chest, EquipmentSlot.Legs, EquipmentSlot.Feet]) {
        const m = eq.getEquipment(slot)?.typeId.match(/^aetheria:([a-z]+)_([123])_(capacete|peitoral|calcas|botas)$/);
        if (!m) continue;
        g.foreign++;
      }
      g.pieces = tiers.length;
    }
    const it = eq.getEquipment(EquipmentSlot.Mainhand);
    const w = it && weaponInfo(it.typeId);
    if (w) {
      if (w[0] === "*" || w[0] === mine) g.weapon = w[1];
      else g.foreign++;
    }
  } catch (e) {}
  return g;
}

const gearMult = (p) => {
  const g = gearOf(p);
  return 1 + (g.pieces >= 4 ? 0.1 : g.pieces >= 2 ? 0.05 : 0) * g.tier + 0.05 * g.weapon;
};

function buff(p, id, amp = 0) {
  try { p.addEffect(id, id === "night_vision" ? 300 : 100, { amplifier: amp, showParticles: false }); } catch (e) {}
}
function hostiles(p, r) {
  try { return p.dimension.getEntities({ location: p.location, maxDistance: r, families: ["monster"] }); } catch (e) { return []; }
}

function applySet(p) {
  try {
    const eq = p.getComponent(EntityComponentTypes.Equippable);
    if (eq?.getEquipment(EquipmentSlot.Mainhand)?.typeId === "aetheria:celestial_blade") {
      buff(p, "speed", 0);
      buff(p, "regeneration", 0);
    }
  } catch (e) {}
  const g = gearOf(p);
  if (g.pieces < 2) return;
  const k = CLASS_KEY[p.getDynamicProperty("aetheria_class")], full = g.pieces >= 4, a = full && g.tier >= 2 ? 1 : 0, max = full && g.tier === 3;
  const allies = () => world.getPlayers({ location: p.location, maxDistance: 8 + 2 * g.tier });
  if (k === "guerreiro") { buff(p, "strength", a); if (full) buff(p, "resistance"); if (max) buff(p, "absorption", 1); }
  else if (k === "bruxo") { buff(p, "resistance", a); if (full) for (const e of hostiles(p, 3 + g.tier)) { try { e.addEffect("wither", 60, { amplifier: a }); } catch (err) {} } if (max) buff(p, "fire_resistance"); }
  else if (k === "mago") { if (full) buff(p, "regeneration"); if (max) { buff(p, "fire_resistance"); buff(p, "slow_falling"); } }
  else if (k === "paladino") { buff(p, "resistance", a); if (full) for (const q of allies()) buff(q, "regeneration"); if (max) buff(p, "absorption", 1); }
  else if (k === "vampiro") { buff(p, "speed", a); if (full) buff(p, "night_vision"); if (max) buff(p, "jump_boost", 1); }
  else if (k === "bardo") { for (const q of allies()) { buff(q, "speed", a); if (full) buff(q, "regeneration"); if (max) buff(q, "strength"); } }
  else if (k === "arqueiro") { buff(p, "speed", a); if (full) buff(p, "jump_boost", a); if (max) { buff(p, "slow_falling"); buff(p, "night_vision"); } }
  else if (k === "assassino") { buff(p, "speed", a); if (full && p.isSneaking) buff(p, "invisibility"); if (max) buff(p, "strength"); }
  buff(p, "resistance", Math.max(0, (g.tier || 1) - 1));
  if (max) particles(p.dimension, { x: p.location.x, y: p.location.y + 2.3, z: p.location.z }, k === "vampiro" || k === "guerreiro" ? "minecraft:basic_flame_particle" : "minecraft:endrod", 2);
}

const cooldowns = new Map();
const bosses = new Set();
const bossCd = new Map();
const busy = new Set();
const perfPreset = () => { const v = world.getDynamicProperty("aetheria_perf_preset"); if (v === "low" || v === "med" || v === "high") return v; return world.getDynamicProperty("aetheria_perf") === true ? "low" : "med"; };
const perfPresetOf = (p) => { try { const v = p.getDynamicProperty("aetheria_perf_preset"); if (v === "low" || v === "med" || v === "high") return v; } catch (e) {} return perfPreset(); };
const perfMode = () => perfPreset() === "low";
const hudNext = new Map(); const hudLast = new Map(); const minerScans = new Map();
const hudOn = (p) => p.getDynamicProperty("aetheria_hud_off") !== true;

function skillTierSafe(p, k) { try { return p.getDynamicProperty("aetheria_skill_" + k) ?? 0; } catch (e) { return 0; } }
const ready = (p, key, ticks) => {
  const k = p.id + ":" + key;
  const now = system.currentTick;
  if ((cooldowns.get(k) ?? -1) > now) return Math.ceil((cooldowns.get(k) - now) / 20);
  const real = Math.round(ticks * (1 - 0.06 * skillTierSafe(p, "arcane")));
  cooldowns.set(k, now + real);
  return 0;
};
const left = (p, key) => Math.max(0, Math.ceil(((cooldowns.get(p.id + ":" + key) ?? 0) - system.currentTick) / 20));

function msg(p, t) { try { p.sendMessage(t); } catch (e) {} }
function bar(p, t, pauseTicks = 45) {
  // Alertas entram DENTRO do card do HUD (ele não some mais durante o combate).
  // Só usa a actionbar legada quando o HUD está desligado ou sem classe escolhida.
  try {
    const showInCard = hudModeOf(p) !== "off" && !!p.getDynamicProperty("aetheria_class");
    if (showInCard) hudAlerts.set(p.id, { text: t, until: system.currentTick + Math.max(30, pauseTicks) });
    else p.onScreenDisplay.setActionBar(t);
  } catch (e) {}
}
function title(p, main, sub = "") {
  try {
    p.onScreenDisplay.setTitle(main, { stayDuration: 45, fadeInDuration: 6, fadeOutDuration: 12, subtitle: sub });
  } catch (e) { msg(p, `${main} ${sub}`); }
}
function sound(dim, loc, id) { try { dim.playSound(id, loc, { volume: 0.75, pitch: 1 }); } catch (e) {} }
function particles(dim, loc, id, n = 1) { const pr = perfPreset(); if (pr === "low") return; if (pr === "med") n = Math.min(n, 3); for (let i = 0; i < n; i++) { try { dim.spawnParticle(id, loc); } catch (e) {} } }
function inv(p) { return p.getComponent(EntityComponentTypes.Inventory)?.container; }
function countItem(p, id) { const c = inv(p); if (!c) return 0; let n = 0; for (let i = 0; i < c.size; i++) { const s = c.getItem(i); if (s && s.typeId === id) n += s.amount; } return n; }
function addItem(p, id, amount = 1, customSetup = null) {
  const c = inv(p); if (!c) return;
  const st = new ItemStack(id, amount);
  if (customSetup) { try { customSetup(st); } catch (e) {} }
  const leftOver = c.addItem(st);
  if (leftOver) { try { p.dimension.spawnItem(leftOver, p.location); } catch (e) {} }
}
function takeItem(p, id, amount) {
  const c = inv(p); if (!c || countItem(p, id) < amount) return false;
  let need = amount;
  for (let i = 0; i < c.size && need > 0; i++) {
    const s = c.getItem(i);
    if (s && s.typeId === id) {
      const take = Math.min(need, s.amount);
      s.amount -= take; need -= take;
      c.setItem(i, s.amount > 0 ? s : undefined);
    }
  }
  return need === 0;
}
function surfaceY(dim, x, z) {
  try { const b = dim.getTopmostBlock({ x: Math.floor(x), z: Math.floor(z) }); if (b) return b.location.y + 1; } catch (e) {}
  return 80;
}
function applyMaxHealth(p) {
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
  const bonus = Math.min(60, 2 * (lvl - 1) + 4 * (p.getDynamicProperty("aetheria_skill_vital") ?? 0) + 4 * (classStageOf(p) - 1));
  if (bonus < 4) return;
  try { p.addEffect("health_boost", 20000000, { amplifier: Math.floor(bonus / 4) - 1, showParticles: false }); } catch (e) {}
}
function lookPoint(p, fallbackDist = 10) {
  try {
    const hit = p.getBlockFromViewDirection({ maxDistance: 32, includeLiquid: false });
    if (hit?.block) { const l = hit.block.location; return { x: l.x + 0.5, y: l.y + 0.5, z: l.z + 0.5 }; }
  } catch (e) {}
  const v = p.getViewDirection(), l = p.location;
  return { x: l.x + v.x * fallbackDist, y: l.y + v.y * fallbackDist + 1, z: l.z + v.z * fallbackDist };
}
function runeMult(p) { return 1 + 0.15 * (p.getDynamicProperty("aetheria_rune_stacks") ?? 0); }

function damageArea(p, center, radius, dmg, fx) {
  dmg = Math.round(dmg * gearMult(p) * runeMult(p) * (1 + 0.08 * skillTierSafe(p, "power")));
  let hit = 0;
  try {
    for (const e of p.dimension.getEntities({ location: center, maxDistance: radius })) {
      if (e.id === p.id || e.typeId.startsWith("aetheria:npc_") || e.typeId === "minecraft:player" || e.typeId === "minecraft:item" || e.hasTag("aetheria_companion")) continue;
      try { e.applyDamage(dmg, { cause: EntityDamageCause.entityAttack, damagingEntity: p }); hit++; } catch (err) {}
    }
  } catch (e) {}
  if (fx) { particles(p.dimension, center, fx, perfMode() ? 0 : 6); sound(p.dimension, center, "random.explode"); }
  return hit;
}

function spendMana(p, cost, label) {
  const cur = p.getDynamicProperty("aetheria_mana") ?? 100;
  if (cur < cost) { bar(p, `§cSem mana para ${label} (${cost} necessários, você tem ${cur}).`); return false; }
  p.setDynamicProperty("aetheria_mana", cur - cost);
  return true;
}

function awardXp(p, amount, why) {
  amount = Math.round(amount * (1 + 0.15 * skillTierSafe(p, "wise")));
  let lvl = p.getDynamicProperty("aetheria_level") ?? 1, xp = (p.getDynamicProperty("aetheria_xp") ?? 0) + amount;
  while (xp >= lvl * 100) {
    xp -= lvl * 100; const stBefore = lvl >= 20 ? 3 : lvl >= 10 ? 2 : 1; lvl++;
    const stAfter = lvl >= 20 ? 3 : lvl >= 10 ? 2 : 1;
    if (stAfter > stBefore && p.getDynamicProperty("aetheria_class")) { msg(p, `§6🛡 EVOLUÇÃO DE CLASSE! Sua armadura virtual subiu para o §eEstágio ${stAfter}§6 (Nv ${lvl}) — bônus progressivos aumentaram!`); particles(p.dimension, p.location, "minecraft:endrod", 16); }
    p.setDynamicProperty("aetheria_points", (p.getDynamicProperty("aetheria_points") ?? 0) + 1);
    try { p.addEffect("instant_health", 1, { amplifier: 3 }); } catch (e) {}
    particles(p.dimension, p.location, "minecraft:heart_particle", 8);
    sound(p.dimension, p.location, "random.levelup");
    title(p, `§a★ NÍVEL ${lvl}!`, "§d+1 Ponto de Habilidade · Vida Máxima ↑");
    msg(p, `§a★ NÍVEL ${lvl} ALCANÇADO! Vida máxima subiu e você ganhou §d1 ponto de habilidade§a — abra o Amuleto → Árvore de Habilidades.`);
  }
  if (lvl >= 5 && (p.getDynamicProperty("aetheria_m5") !== true)) {
    p.setDynamicProperty("aetheria_m5", true);
    msg(p, "§d👑 ULTIMATE DESBLOQUEADA! Abra o Amuleto e use a 4ª habilidade.");
    addItem(p, "aetheria:rune_power", 1);
  }
  if (lvl >= 10 && (p.getDynamicProperty("aetheria_m10") !== true)) {
    p.setDynamicProperty("aetheria_m10", true);
    addItem(p, "aetheria:mithril_ingot", 3);
    msg(p, "§aMarco de Nível 10: +3 barras de Mithril!");
  }
  p.setDynamicProperty("aetheria_level", lvl);
  p.setDynamicProperty("aetheria_xp", xp);
  applyMaxHealth(p);
  if (why) bar(p, `§e+${amount} XP §7(${why}) — Nível ${lvl}`);
}

function summary(p) {
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1, xp = p.getDynamicProperty("aetheria_xp") ?? 0;
  const mana = Math.round(p.getDynamicProperty("aetheria_mana") ?? 100);
  const cls = p.getDynamicProperty("aetheria_class") || "Sem classe";
  const st = p.getDynamicProperty("aetheria_rune_stacks") ?? 0;
  const armTxt = p.getDynamicProperty("aetheria_class") ? ` · Arm. Classe E${classStageOf(p)}` : "";
  return `Classe: ${cls} · Nv ${lvl} · XP ${xp}/${lvl * 100} · Mana ${mana}/100 · Forja +${st}${armTxt}`;
}

const CLASSES = [
  { id: "Guerreiro", desc: "Tanque melee. Girar Lâmina (área), Investida e Fúria.", weapon: "aetheria:guerreiro_1_arma",
    abilities: [{ k: "spin", n: "🌀 Girar Lâmina", cost: 20, cd: 100 }, { k: "dash", n: "⚔ Investida", cost: 10, cd: 120 }, { k: "fury", n: "🔥 Fúria", cost: 30, cd: 600 }, { k: "quake", n: "👑 Terremoto", cost: 50, cd: 1200, ult: true }] },
  { id: "Bruxo", desc: "Magia sombria de dreno e maldição. Rouba vida e enfraquece inimigos.", weapon: "aetheria:bruxo_1_arma",
    abilities: [{ k: "drain", n: "🧛 Dreno Sombrio", cost: 25, cd: 160 }, { k: "curse", n: "🕸 Maldição", cost: 30, cd: 220 }, { k: "portal", n: "🌀 Portal Sombrio", cost: 20, cd: 180 }, { k: "tentacles", n: "👑 Tentáculos do Abismo", cost: 50, cd: 1200, ult: true }] },
  { id: "Mago", desc: "Dano à distância. Bola de Fogo, Chuva Arcana e Teleporte.", weapon: "aetheria:mago_1_arma",
    abilities: [{ k: "fireball", n: "🔥 Bola de Fogo", cost: 35, cd: 140 }, { k: "rain", n: "☄ Chuva Arcana", cost: 40, cd: 240 }, { k: "blink", n: "✨ Teleporte Arcano", cost: 15, cd: 160 }, { k: "nova", n: "👑 Nova Arcana", cost: 50, cd: 1200, ult: true }] },
  { id: "Paladino", desc: "Suporte sagrado. Cura em Área, Julgamento e Égide.", weapon: "aetheria:paladino_1_arma",
    abilities: [{ k: "heal", n: "✚ Cura Sagrada", cost: 30, cd: 200 }, { k: "judgment", n: "⚖ Julgamento", cost: 25, cd: 180 }, { k: "aegis", n: "🛡 Égide Divina", cost: 30, cd: 600 }, { k: "ascension", n: "👑 Ascensão", cost: 50, cd: 1200, ult: true }] },
  { id: "Vampiro", desc: "Suga a vida dos inimigos. Forte à noite e em Lua Sangrenta.", weapon: "aetheria:vampiro_1_arma",
    abilities: [{ k: "leech", n: "🩸 Dreno de Vida", cost: 20, cd: 140 }, { k: "mist", n: "🌫 Névoa", cost: 20, cd: 300 }, { k: "bloodfury", n: "🩸 Fúria Sangrenta", cost: 30, cd: 600 }, { k: "crimson", n: "👑 Chuva Carmesim", cost: 50, cd: 1200, ult: true }] },
  { id: "Bardo", desc: "Música que cura e inspira aliados em área.", weapon: "aetheria:bardo_1_arma",
    abilities: [{ k: "songheal", n: "🎵 Canção Curadora", cost: 25, cd: 200 }, { k: "warsong", n: "🎶 Canção de Guerra", cost: 25, cd: 400 }, { k: "inspire", n: "✨ Solo Inspirador", cost: 20, cd: 300 }, { k: "symphony", n: "👑 Sinfonia Final", cost: 50, cd: 1200, ult: true }] },
  { id: "Arqueiro", desc: "Precisão e mobilidade. Chuva de Flechas, Passo Sombra e Foco.", weapon: "aetheria:arqueiro_1_arma",
    abilities: [{ k: "arrowrain", n: "🏹 Chuva de Flechas", cost: 30, cd: 200 }, { k: "shadowstep", n: "🌑 Passo Sombra", cost: 15, cd: 140 }, { k: "focus", n: "🎯 Foco Total", cost: 25, cd: 500 }, { k: "snipe", n: "👑 Tiro Final", cost: 45, cd: 1200, ult: true }] },
  { id: "Assassino", desc: "Golpes furtivos, veneno e invisibilidade.", weapon: "aetheria:assassino_1_arma",
    abilities: [{ k: "silentcut", n: "🗡 Corte Silencioso", cost: 25, cd: 180 }, { k: "venom", n: "☠ Peçonha", cost: 25, cd: 240 }, { k: "vanish", n: "🌑 Sumir", cost: 20, cd: 400 }, { k: "daggerstorm", n: "👑 Chuva de Adagas", cost: 50, cd: 1200, ult: true }] }
];
const COST = {};
for (const c of CLASSES) for (const a of c.abilities) COST[a.k] = a;

function getQuickAbility(p) {
  const cls = p.getDynamicProperty("aetheria_class") || "";
  const c = CLASSES.find(x => x.id === cls);
  if (!c) return null;
  const qk = p.getDynamicProperty("aetheria_quick_skill");
  return c.abilities.find(a => a.k === qk) || c.abilities[0];
}

function getQuickAbility2(p) {
  const cls = p.getDynamicProperty("aetheria_class") || "";
  const c = CLASSES.find(x => x.id === cls);
  if (!c) return null;
  const qk = p.getDynamicProperty("aetheria_quick_skill2");
  return c.abilities.find(a => a.k === qk) || c.abilities[3] || c.abilities[1] || c.abilities[0];
}

function giveQuickCastTokens(p, force = false) {
  try {
    const c = inv(p);
    if (!c) return;
    for (const [slot, id] of [[8, "aetheria:quick_cast_1"], [7, "aetheria:quick_cast_2"]]) {
      const cur = c.getItem(slot);
      if (cur?.typeId === id) continue;
      if (!cur || force) {
        if (cur && force) {
          const leftOver = c.addItem(cur.clone());
          if (leftOver) { try { p.dimension.spawnItem(leftOver, p.location); } catch (e) {} }
        }
        c.setItem(slot, new ItemStack(id, 1));
      }
    }
  } catch (e) {}
}

function castQuick(p, slot) {
  const qa = slot === 2 ? getQuickAbility2(p) : getQuickAbility(p);
  if (!qa) { bar(p, "§c⚡ Sem magia rápida — escolha uma classe primeiro."); return; }
  useAbility(p, qa.k);
}

async function openForm(p, build) {
  if (busy.has(p.id)) return;
  busy.add(p.id);
  try { const f = build(); const r = await f.show(p); return r; } catch (e) {} finally { busy.delete(p.id); }
}

const CLASS_ICONS = { "Guerreiro": "⚔", "Bruxo": "🔮", "Mago": "🔥", "Paladino": "⚖", "Vampiro": "🧛", "Bardo": "🎵", "Arqueiro": "🏹", "Assassino": "🗡" };

async function gearForm(p) {
  const cls = p.getDynamicProperty("aetheria_class"), k = CLASS_KEY[cls];
  if (!k) { msg(p, "§eEscolha uma classe primeiro."); return; }
  const g = gearOf(p), got = p.getDynamicProperty("aetheria_kit_" + k) === true;
  const f = new ActionFormData()
    .title(`🛡 Equipamento de ${cls}`)
    .body(`Armadura de classe: §eVIRTUAL automática§r (sem ocupar inventário)\nEstágio atual: §e${g.tier || "-"}§r (Nv 1-9 = E1 · Nv 10-19 = E2 · Nv 20+ = E3) · Arma: §e${g.weapon || "-"}§r\nBônus do conjunto: ${SET_TEXT[k]}.\n\nAs armaduras de minério (Aço/Mithril/Adamantita etc.) continuam equipáveis normalmente e somam com a virtual.`)
    .button(got ? "Conjunto visual Estágio 1 já recebido" : "🎁 Receber conjunto 3D VISUAL Estágio 1 (opcional)")
    .button("Fechar");
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection !== 0 || got || p.getDynamicProperty("aetheria_kit_" + k) === true) return;
  p.setDynamicProperty("aetheria_kit_" + k, true);
  for (const s of ["capacete", "peitoral", "calcas", "botas", "arma"]) addItem(p, `aetheria:${k}_1_${s}`, 1);
  msg(p, `§aConjunto 3D VISUAL de ${cls} recebido (cosmético — o bônus de classe já é virtual e automático).`);
  sound(p.dimension, p.location, "random.levelup");
}

async function classForm(p) {
  const r = await openForm(p, () => {
    const f = new ActionFormData()
      .title("⚔ Escolha sua Classe")
      .body(summary(p) + "\n\n8 classes! Atalhos sem abrir GUI: botões ⚡1/⚡2 na tela (abaixo do pular) ou Agache + Arma/Amuleto. Sua armadura de classe é VIRTUAL e evolui nos Nv 10/20.");
    for (const c of CLASSES) f.button(`${CLASS_ICONS[c.id] ?? "✨"} ${c.id}\n§8${c.desc}`, UI_ICONS["cls_" + CLASS_KEY[c.id]]);
    return f;
  });
  if (!r || r.canceled || r.selection === undefined) return;
  const c = CLASSES[r.selection];
  p.setDynamicProperty("aetheria_class", c.id);
  p.setDynamicProperty("aetheria_quick_skill", c.abilities[0].k);
  p.setDynamicProperty("aetheria_quick_skill2", (c.abilities[3] || c.abilities[1] || c.abilities[0]).k);
  const k = CLASS_KEY[c.id];
  addItem(p, c.weapon, 1);
  giveQuickCastTokens(p);
  msg(p, `§aVocê escolheu §e${c.id}§a! Arma 3D inicial entregue + §bArmadura de classe VIRTUAL (Estágio 1)§a — evolui nos Nv 10 e 20. Atalhos: botões ⚡1/⚡2 na tela (abaixo do pular) ou agachar + usar arma/amuleto.`);
  sound(p.dimension, p.location, "random.levelup");
}

function useAbility(p, key) {
  const a = COST[key]; if (!a) return;
  const wait = ready(p, key, a.cd); if (wait > 0) { bar(p, `§c${a.n} em recarga: ${wait}s`); return; }
  if (a.ult && (p.getDynamicProperty("aetheria_level") ?? 1) < 5) { cooldowns.delete(p.id + ":" + key); bar(p, "§d👑 Ultimate requer Nível 5."); return; }
  if (!spendMana(p, a.cost, a.n)) { cooldowns.delete(p.id + ":" + key); return; }
  const dim = p.dimension, loc = p.location, view = p.getViewDirection();
  bar(p, `§b⚡ ${a.n} §7(-${a.cost} mana)`);
  try {
    if (key === "spin") { damageArea(p, loc, 4, 9, "minecraft:basic_crit_particle"); p.applyImpulse({ x: view.x * 0.4, y: 0.25, z: view.z * 0.4 }); }
    else if (key === "dash" || key === "shadowstep") { p.applyImpulse({ x: view.x * 1.9, y: 0.35, z: view.z * 1.9 }); particles(dim, loc, key === "dash" ? "minecraft:basic_crit_particle" : "minecraft:endrod", 8); sound(dim, loc, "mob.player.jump"); }
    else if (key === "fury") { p.addEffect("strength", 400, { amplifier: 1 }); p.addEffect("speed", 400, { amplifier: 0 }); }
    else if (key === "focus") { p.addEffect("strength", 400, { amplifier: 0 }); p.addEffect("speed", 400, { amplifier: 1 }); }
    else if (key === "fireball") { const t = lookPoint(p); try { dim.createExplosion(t, 2, { breakBlocks: false, allowUnderwater: true }); } catch (e) {} damageArea(p, t, 5, 14, "minecraft:basic_flame_particle"); }
    else if (key === "rain") { const t = lookPoint(p); for (let i = 0; i < 5; i++) system.runTimeout(() => { const c2 = { x: t.x + (Math.random() - 0.5) * 6, y: t.y, z: t.z + (Math.random() - 0.5) * 6 }; damageArea(p, c2, 2.5, 8, "minecraft:basic_flame_particle"); }, i * 4); }
    else if (key === "arrowrain") { const t = lookPoint(p); for (let i = 0; i < 6; i++) system.runTimeout(() => { try { dim.spawnEntity("minecraft:arrow", { x: t.x + (Math.random() - 0.5) * 8, y: t.y + 9, z: t.z + (Math.random() - 0.5) * 8 }); } catch (e) {} }, i * 3); damageArea(p, t, 4, 6, "minecraft:basic_crit_particle"); }
    else if (key === "blink") { const t = lookPoint(p, 12); const y = surfaceY(dim, t.x, t.z); particles(dim, loc, "minecraft:endrod", 10); p.teleport({ x: t.x, y, z: t.z }); particles(dim, p.location, "minecraft:endrod", 10); }
    else if (key === "heal") { for (const q of world.getPlayers({ location: loc, maxDistance: 8 })) { try { q.addEffect("instant_health", 1, { amplifier: 2 }); } catch (e) {} } particles(dim, loc, "minecraft:heart_particle", 8); }
    else if (key === "judgment") { damageArea(p, lookPoint(p), 5, 13, "minecraft:endrod"); }
    else if (key === "aegis") { p.addEffect("resistance", 400, { amplifier: 1 }); p.addEffect("regeneration", 400, { amplifier: 0 }); }
    else if (key === "quake") { damageArea(p, loc, 7, 20, "minecraft:explosion_particle"); try { for (const e of dim.getEntities({ location: loc, maxDistance: 7 })) if (e.id !== p.id) { try { e.applyImpulse({ x: 0, y: 0.9, z: 0 }); } catch (err) {} } } catch (e) {} sound(dim, loc, "random.explode"); }
    else if (key === "nova") { particles(dim, loc, "minecraft:endrod", 16); damageArea(p, loc, 8, 18, "minecraft:basic_flame_particle"); }
    else if (key === "snipe") { const t = lookPoint(p, 20); damageArea(p, t, 2.5, 34, "minecraft:basic_crit_particle"); sound(dim, t, "random.bow"); }
    else if (key === "ascension") { for (const q of world.getPlayers({ location: loc, maxDistance: 12 })) { try { q.addEffect("instant_health", 1, { amplifier: 3 }); q.addEffect("resistance", 300, { amplifier: 1 }); } catch (e) {} } damageArea(p, loc, 12, 16, "minecraft:endrod"); particles(dim, loc, "minecraft:heart_particle", 12); }
    else if (key === "drain") { damageArea(p, lookPoint(p), 4, 11, "minecraft:basic_flame_particle"); try { p.addEffect("instant_health", 1, { amplifier: 1 }); } catch (e) {} }
    else if (key === "curse") { const t = lookPoint(p); damageArea(p, t, 5, 9, "minecraft:basic_flame_particle"); try { for (const e of dim.getEntities({ location: t, maxDistance: 5 })) if (e.id !== p.id && !e.typeId.startsWith("aetheria:npc_")) { try { e.addEffect("weakness", 300, { amplifier: 1 }); e.addEffect("poison", 200, { amplifier: 0 }); } catch (err) {} } } catch (e) {} }
    else if (key === "portal") { const t = lookPoint(p, 12); const y = surfaceY(dim, t.x, t.z); particles(dim, loc, "minecraft:endrod", 10); p.teleport({ x: t.x, y, z: t.z }); damageArea(p, p.location, 3.5, 8, "minecraft:basic_flame_particle"); }
    else if (key === "tentacles") { const t = lookPoint(p); for (let i = 0; i < 6; i++) system.runTimeout(() => { const c2 = { x: t.x + (Math.random() - 0.5) * 8, y: t.y, z: t.z + (Math.random() - 0.5) * 8 }; damageArea(p, c2, 2.5, 10, "minecraft:basic_flame_particle"); }, i * 5); }
    else if (key === "leech") { const hits = damageArea(p, loc, 3.5, 10, "minecraft:basic_crit_particle"); if (hits > 0) { try { p.addEffect("instant_health", 1, { amplifier: Math.min(3, hits) }); } catch (e) {} } }
    else if (key === "mist") { p.addEffect("invisibility", 200, { amplifier: 0 }); p.addEffect("speed", 200, { amplifier: 1 }); particles(dim, loc, "minecraft:endrod", 8); }
    else if (key === "bloodfury") { p.addEffect("strength", 400, { amplifier: 1 }); p.addEffect("regeneration", 400, { amplifier: 1 }); }
    else if (key === "crimson") { const hits = damageArea(p, loc, 7, 18, "minecraft:basic_crit_particle"); if (hits > 0) { try { p.addEffect("instant_health", 1, { amplifier: 3 }); } catch (e) {} } particles(dim, loc, "minecraft:heart_particle", 14); }
    else if (key === "songheal") { for (const q of world.getPlayers({ location: loc, maxDistance: 10 })) { try { q.addEffect("instant_health", 1, { amplifier: 1 }); q.addEffect("regeneration", 200, { amplifier: 0 }); } catch (e) {} } particles(dim, loc, "minecraft:heart_particle", 10); sound(dim, loc, "random.levelup"); }
    else if (key === "warsong") { for (const q of world.getPlayers({ location: loc, maxDistance: 10 })) { try { q.addEffect("strength", 300, { amplifier: 0 }); q.addEffect("speed", 300, { amplifier: 0 }); } catch (e) {} } particles(dim, loc, "minecraft:endrod", 8); }
    else if (key === "inspire") { p.addEffect("speed", 400, { amplifier: 1 }); p.addEffect("jump_boost", 400, { amplifier: 0 }); awardXp(p, 15, "Solo Inspirador"); }
    else if (key === "symphony") { damageArea(p, loc, 9, 15, "minecraft:endrod"); for (const q of world.getPlayers({ location: loc, maxDistance: 12 })) { try { q.addEffect("instant_health", 1, { amplifier: 2 }); } catch (e) {} } particles(dim, loc, "minecraft:heart_particle", 16); }
    else if (key === "silentcut") { const t = lookPoint(p, 14); const y = surfaceY(dim, t.x, t.z); p.teleport({ x: t.x, y, z: t.z }); damageArea(p, p.location, 2.5, 16, "minecraft:basic_crit_particle"); }
    else if (key === "venom") { const t = lookPoint(p); damageArea(p, t, 4, 7, "minecraft:basic_flame_particle"); try { for (const e of dim.getEntities({ location: t, maxDistance: 4 })) if (e.id !== p.id && !e.typeId.startsWith("aetheria:npc_")) { try { e.addEffect("poison", 300, { amplifier: 1 }); } catch (err) {} } } catch (e) {} }
    else if (key === "vanish") { p.addEffect("invisibility", 300, { amplifier: 0 }); p.addEffect("speed", 300, { amplifier: 2 }); }
    else if (key === "daggerstorm") { const t = lookPoint(p); for (let i = 0; i < 7; i++) system.runTimeout(() => { const c2 = { x: t.x + (Math.random() - 0.5) * 7, y: t.y, z: t.z + (Math.random() - 0.5) * 7 }; damageArea(p, c2, 2, 9, "minecraft:basic_crit_particle"); }, i * 4); }
  } catch (e) { bar(p, "§cA habilidade falhou. Tente olhar para um alvo mais perto."); }
}

async function quickSkillForm(p, c) {
  const q1 = getQuickAbility(p), q2 = getQuickAbility2(p);
  const slotPick = new ActionFormData()
    .title("⚡ Dual Quick-Cast Mobile")
    .body(`Configure seus 2 atalhos instantâneos de combate (sem abrir menu!):\n• §e⚡1 Arma (Agachar + Botão)§r: §b${q1?.n ?? "-"}\n• §d⚡2 Amuleto (Agachar + Botão)§r: §b${q2?.n ?? "-"}`)
    .button(`⚡1 Slot da Arma\n§8Atual: ${q1?.n ?? "-"}`, UI_ICONS["cls_" + CLASS_KEY[c.id]])
    .button(`⚡2 Slot do Amuleto\n§8Atual: ${q2?.n ?? "-"}`, UI_ICONS.hub_skills);
  const sr = await openForm(p, () => slotPick);
  if (!sr || sr.canceled || sr.selection === undefined) return;
  const isSlot2 = sr.selection === 1;
  const cur = isSlot2 ? q2 : q1;
  const f = new ActionFormData()
    .title(isSlot2 ? "⚡2 Magia do Amuleto" : "⚡1 Magia da Arma")
    .body(`Escolha qual habilidade será lançada ao §eAgachar + Toque no Botão§r segurando ${isSlot2 ? "o §dAmuleto" : "sua §eArma"}§r:`);
  for (const a of c.abilities) f.button(`${a.n}${cur?.k === a.k ? " §a[ATIVA]" : ""}\n§8Mana ${a.cost} · Recarga ${Math.round(a.cd / 20)}s`, UI_ICONS.hub_skills);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  const chosen = c.abilities[r.selection];
  p.setDynamicProperty(isSlot2 ? "aetheria_quick_skill2" : "aetheria_quick_skill", chosen.k);
  bar(p, `§a${isSlot2 ? "⚡2 Amuleto" : "⚡1 Arma"} definido: ${chosen.n}`);
  sound(p.dimension, p.location, "random.orb");
}

async function abilityForm(p) {
  const cls = p.getDynamicProperty("aetheria_class") || "";
  const c = CLASSES.find(x => x.id === cls);
  if (!c) { msg(p, "§eVocê ainda não tem classe. Use o §bPergaminho de Classe§e ou fale com o Treinador Kael."); classForm(p); return; }
  const q1 = getQuickAbility(p), q2 = getQuickAbility2(p), realm = currentRealm(p);
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1, xp = p.getDynamicProperty("aetheria_xp") ?? 0;
  const mana = Math.round(p.getDynamicProperty("aetheria_mana") ?? 100);
  const f = new ActionFormData()
    .title(`✦ ${c.id} — Central RPG`)
    .body(`Reino: ${realm.color}${realm.name}§r · Nv.§e${lvl}§r (${xp}/${lvl * 100} XP)\n💧 Mana: ${meterBar(mana, 100, 10, "§b", "§8")} §f${mana}/100\n⚡1 Arma: §e${q1?.n ?? "-"}§r · ⚡2 Amuleto: §d${q2?.n ?? "-"}§r`);
  const clsIcon = UI_ICONS["cls_" + CLASS_KEY[c.id]] || UI_ICONS.hub_skills;
  for (const a of c.abilities) {
    const cd = left(p, a.k);
    const badge = a.ult && lvl < 5 ? "§8🔒 Nv.5" : cd > 0 ? `§c⏳ ${cd}s` : "§a● PRONTA";
    f.button(`${a.n}  ${badge}\n§8Mana ${a.cost}${q1?.k === a.k ? " · ⚡1" : ""}${q2?.k === a.k ? " · ⚡2" : ""}`, clsIcon);
  }
  f.button("⚡ Configurar Dual Quick-Cast\n§8Atalhos ⚡1 (Arma) e ⚡2 (Amuleto)", UI_ICONS.hub_skills);
  f.button("🌀 Portal dos 4 Reinos\n§8Overworld · Ignis · Éter Celeste · Abismo", UI_ICONS.hub_portal);
  f.button("🌳 Árvore de Talentos\n§8Gaste pontos de nível", UI_ICONS.hub_tree);
  f.button("⚒ Forja Rúnica Mobile\n§8Raridade, Elementos e Reparo", UI_ICONS.hub_forge);
  f.button("🌀 Fenda Arcana (5 Ondas)\n§8Arena progressiva de recompensas", UI_ICONS.hub_rift);
  f.button("⚙ Layout HUD & Performance\n§8Card Top-Left / Compacto / FPS", UI_ICONS.hub_hud);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  const n = c.abilities.length;
  if (r.selection < n) useAbility(p, c.abilities[r.selection].k);
  else if (r.selection === n) quickSkillForm(p, c);
  else if (r.selection === n + 1) dimensionForm(p);
  else if (r.selection === n + 2) skillForm(p);
  else if (r.selection === n + 3) forgeForm(p);
  else if (r.selection === n + 4) riftForm(p);
  else perfForm(p);
}

// ---------- Forja Rúnica Mobile (Raridade, Lore Colorido, Elementos e Reparo) ----------
const RARITIES = [
  { name: "Comum", color: "§7", bonus: 0 },
  { name: "Incomum +1", color: "§a", bonus: 15 },
  { name: "Raro +2", color: "§9", bonus: 30 },
  { name: "Épico +3", color: "§5", bonus: 45 },
  { name: "Lendário +4", color: "§6", bonus: 60 },
  { name: "MÍTICO +5", color: "§d✦ ", bonus: 75 }
];
const ELEMENTS = {
  flame: { label: "§c🔥 Chama Solar", rune: "aetheria:rune_flame", desc: "Incendeia inimigos por 4s no golpe" },
  bolt: { label: "§b⚡ Trovão Etéreo", rune: "aetheria:rune_speed", desc: "Choque crítico + Velocidade curta no golpe" },
  blood: { label: "§4🩸 Sangue Vital", rune: "aetheria:rune_vitality", desc: "Drena vida do alvo a cada golpe" },
  force: { label: "§6💥 Impacto Rúnico", rune: "aetheria:rune_power", desc: "+3 de dano físico puro ao golpear" }
};

function prettyId(typeId) {
  return typeId.replace("aetheria:", "").replace("minecraft:", "").replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
}

function updateWeaponLore(item, rank, elemKey) {
  const rar = RARITIES[Math.min(5, rank)];
  const baseName = (item.nameTag || prettyId(item.typeId)).replace(/^§.[✦ ]*|\s*\[.*\]$/g, "").trim();
  item.nameTag = `${rar.color}${baseName} [${rar.name.replace("✦ ", "")}]`;
  const lore = [`§7Raridade: ${rar.color}${rar.name}`, `§7Poder de Habilidade: §a+${rar.bonus}%`];
  if (elemKey && ELEMENTS[elemKey]) {
    lore.push(`§7Elemento: ${ELEMENTS[elemKey].label}`);
    lore.push(`§8» ${ELEMENTS[elemKey].desc}`);
  }
  try { item.setLore(lore); } catch (e) {}
}

async function forgeForm(p) {
  const c = inv(p); if (!c) return;
  const found = [];
  for (let i = 0; i < c.size; i++) {
    const it = c.getItem(i);
    if (it && isForgeableWeapon(it.typeId)) found.push({ slot: i, item: it });
  }
  if (!found.length) {
    msg(p, "§eTenha pelo menos uma arma de Aetheria no inventário para usar a Forja Rúnica!");
    return;
  }
  let target = found[0];
  if (found.length > 1) {
    const pick = new ActionFormData().title("⚒ Forja Rúnica — Escolha a Arma").body("Selecione qual arma do seu inventário deseja aprimorar:");
    for (const w of found) pick.button(`${w.item.nameTag || prettyId(w.item.typeId)}\nSlot ${w.slot + 1}`);
    const pr = await openForm(p, () => pick);
    if (!pr || pr.canceled || pr.selection === undefined) return;
    target = found[pr.selection];
  }
  const curRank = p.getDynamicProperty("aetheria_rune_stacks") ?? 0;
  const curElem = p.getDynamicProperty("aetheria_weapon_elem") || "";
  const f = new ActionFormData()
    .title("⚒ Forja Rúnica Mobile")
    .body(`Arma: §e${target.item.nameTag || prettyId(target.item.typeId)}§r\nNível de Forja atual: §d+${curRank}/5§r (${RARITIES[Math.min(5, curRank)].name})\nElemento ativo: ${ELEMENTS[curElem]?.label ?? "§7Nenhum"}\n\nPepitas de Mithril: §b${countItem(p, "aetheria:mithril_nugget")}§r · Barras: §b${countItem(p, "aetheria:mithril_ingot")}§r`)
    .button(curRank >= 5 ? "✦ Raridade no MÁXIMO (+5)" : `⬆ Reforjar Raridade (+${curRank + 1})\n§8Custo: ${curRank < 3 ? "2 Pepitas de Mithril" : "1 Barra de Mithril"}`, UI_ICONS.hub_forge)
    .button("🔥 Infundir Chama Solar\n§81 Runa de Chama", "textures/items/rune_flame.png")
    .button("⚡ Infundir Trovão Etéreo\n§81 Runa de Velocidade", "textures/items/rune_speed.png")
    .button("🩸 Infundir Sangue Vital\n§81 Runa de Vitalidade", "textures/items/rune_vitality.png")
    .button("💥 Infundir Impacto Rúnico\n§81 Runa de Poder", "textures/items/rune_power.png")
    .button("🔧 Reparar Durabilidade 100%\n§81 Pepita de Mithril", "textures/items/mithril_nugget.png");
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  const fresh = c.getItem(target.slot);
  if (!fresh || fresh.typeId !== target.item.typeId) return;

  if (r.selection === 0) {
    if (curRank >= 5) { bar(p, "§d✦ Sua Forja Rúnica já está no nível MÍTICO +5!"); return; }
    const payId = curRank < 3 ? "aetheria:mithril_nugget" : "aetheria:mithril_ingot";
    const payAmt = curRank < 3 ? 2 : 1;
    if (!takeItem(p, payId, payAmt)) { bar(p, `§cFaltam materiais (${payAmt}x ${prettyId(payId)}).`); return; }
    const nextRank = curRank + 1;
    p.setDynamicProperty("aetheria_rune_stacks", nextRank);
    updateWeaponLore(fresh, nextRank, curElem);
    c.setItem(target.slot, fresh);
    particles(p.dimension, p.location, "minecraft:endrod", 14);
    sound(p.dimension, p.location, "random.anvil_use");
    title(p, `${RARITIES[nextRank].color}${RARITIES[nextRank].name}!`, `§7Poder de Habilidade +${RARITIES[nextRank].bonus}%`);
  } else if (r.selection >= 1 && r.selection <= 4) {
    const eKey = ["flame", "bolt", "blood", "force"][r.selection - 1];
    const info = ELEMENTS[eKey];
    if (!takeItem(p, info.rune, 1)) { bar(p, `§cVocê precisa de 1x ${prettyId(info.rune)}.`); return; }
    p.setDynamicProperty("aetheria_weapon_elem", eKey);
    updateWeaponLore(fresh, Math.max(1, curRank), eKey);
    if (curRank < 1) p.setDynamicProperty("aetheria_rune_stacks", 1);
    c.setItem(target.slot, fresh);
    particles(p.dimension, p.location, "minecraft:basic_flame_particle", 12);
    sound(p.dimension, p.location, "block.enchanting_table.use");
    msg(p, `§a⚒ Elemento ${info.label}§a infundido na sua arma! (${info.desc})`);
  } else if (r.selection === 5) {
    if (!takeItem(p, "aetheria:mithril_nugget", 1)) { bar(p, "§cVocê precisa de 1x Pepita de Mithril para reparar."); return; }
    try {
      const dur = fresh.getComponent(EntityComponentTypes.Durability) ?? fresh.getComponent("minecraft:durability");
      if (dur) dur.damage = 0;
    } catch (e) {}
    c.setItem(target.slot, fresh);
    sound(p.dimension, p.location, "random.anvil_use");
    bar(p, "§a🔧 Arma totalmente reparada!");
  }
}

// ---------- Fenda Arcana (Desafio Procedural de 5 Ondas) ----------
const RIFT_WAVES = [
  [["aetheria:goblin_scout", 4]],
  [["aetheria:goblin_scout", 3], ["aetheria:shadow_skeleton", 2]],
  [["aetheria:shadow_skeleton", 3], ["aetheria:crystal_golem", 2]],
  [["aetheria:crystal_golem", 3], ["aetheria:shadow_skeleton", 3]],
  [["aetheria:crystal_golem", 2], ["aetheria:ancient_golem", 1]]
];

function spawnRiftWave(p, state) {
  const dim = p.dimension, center = state.center;
  state.entities = [];
  const waveDef = RIFT_WAVES[state.wave - 1];
  title(p, `§d🌀 FENDA — ONDA ${state.wave}/5`, state.wave === 5 ? "§c⚠ GUARDIÃO DA FENDA DESPERTOU!" : "§eDerrote todos os monstros da fenda!");
  sound(dim, center, "mob.evocation_illager.prepare_summon");
  for (let a = 0; a < 12; a++) {
    const ang = (a / 12) * Math.PI * 2;
    particles(dim, { x: center.x + Math.cos(ang) * 8, y: center.y + 0.5, z: center.z + Math.sin(ang) * 8 }, "minecraft:endrod", 2);
  }
  for (const [mobId, count] of waveDef) {
    for (let i = 0; i < count; i++) {
      const ang = Math.random() * Math.PI * 2, dist = 5 + Math.random() * 4;
      const x = center.x + Math.cos(ang) * dist, z = center.z + Math.sin(ang) * dist;
      try {
        const m = dim.spawnEntity(mobId, { x, y: surfaceY(dim, x, z), z });
        m.nameTag = state.wave === 5 && mobId === "aetheria:ancient_golem" ? "§5⚡ Guardião da Fenda" : `§d[Fenda ${state.wave}/5] §f${MOB_NAMES[mobId] ?? "Invasor"}`;
        try { m.addTag("aetheria_rift_mob"); } catch (e) {}
        if (mobId === "aetheria:ancient_golem") bosses.add(m);
        state.entities.push(m);
      } catch (e) {}
    }
  }
}

async function riftForm(p) {
  const clears = p.getDynamicProperty("aetheria_rift_clears") ?? 0;
  const cur = activeRifts.get(p.id);
  const f = new ActionFormData()
    .title("🌀 Fenda Arcana — Arena de Ondas")
    .body(`Fendas concluídas: §d${clears}§r\n${cur ? `§eOnda ativa: ${cur.wave}/5 (${cur.entities.filter(valid).length} inimigos restantes)§r\n` : ""}\nEnfrente 5 ondas crescentes de monstros sem sair da arena (raio de 45 blocos) para ganhar §bXP massivo, Mithril, Runas e Adamantita§r!`)
    .button(cur ? "⚠ Cancelar Fenda Atual" : "🌀 Abrir Fenda Arcana Aqui!")
    .button("Fechar");
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection !== 0) return;
  if (cur) {
    for (const e of cur.entities) { if (valid(e)) { try { e.remove(); } catch (err) {} } }
    activeRifts.delete(p.id);
    msg(p, "§eFenda Arcana encerrada.");
    return;
  }
  const state = { wave: 1, center: { x: p.location.x, y: p.location.y, z: p.location.z }, entities: [] };
  activeRifts.set(p.id, state);
  spawnRiftWave(p, state);
}

const SKILL_BRANCHES = [
  { key: "power", name: "⚔ Fúria Bélica (Combate)", desc: "+8% dano das habilidades/nível · Java v4.3: 6 nós (Crítico, Frenesi, Ultimate)" },
  { key: "vital", name: "🛡 Bastião Imortal (Guardião)", desc: "+4 vida máxima/nível · Java v4.3: 6 nós (Armadura, Espinhos, Égide Fênix)" },
  { key: "arcane", name: "🔮 Fluxo Astral (Arcano)", desc: "+mana/s e recargas −6%/nível · Java v4.3: 6 nós (Mana, CDR, Ressonância)" },
  { key: "wise", name: "🏹 Senda do Caçador (Exploração)", desc: "+15% XP/nível · Java v4.3: 6 nós (Esquiva, Drops, Martelo +12%)" }
];
async function skillForm(p) {
  const pts = p.getDynamicProperty("aetheria_points") ?? 0;
  const f = new ActionFormData().title("🌳 Árvore de Habilidades (4 Ramos)").body(`Pontos disponíveis: §d${pts}§r (1 por nível)\n\n4 ramos sincronizados com Java v4.3:\n§cFúria Bélica§r · §bFluxo Astral§r · §6Bastião Imortal§r · §aSenda do Caçador§r\n\nDesbloqueie cada ramo em ordem (I → II → III).`);
  for (const b of SKILL_BRANCHES) {
    const t = skillTierSafe(p, b.key);
    f.button(`${b.name} — Nível ${t}/3\n§8${b.desc}${t >= 3 ? " · MÁXIMO" : pts >= 1 ? " · Aprimorar (1 ponto)" : " · Sem pontos"}`, UI_ICONS["branch_" + b.key]);
  }
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  const b = SKILL_BRANCHES[r.selection], t = skillTierSafe(p, b.key), cur = p.getDynamicProperty("aetheria_points") ?? 0;
  if (t >= 3) { bar(p, "§cEsse ramo já está no máximo."); return; }
  if (cur < 1) { bar(p, "§cSem pontos. Suba de nível para ganhar pontos."); return; }
  p.setDynamicProperty("aetheria_points", cur - 1);
  p.setDynamicProperty("aetheria_skill_" + b.key, t + 1);
  if (b.key === "vital") applyMaxHealth(p);
  msg(p, `§d🌳 ${b.name} → Nível ${t + 1}/3 desbloqueado! Pontos restantes: ${cur - 1}`);
  sound(p.dimension, p.location, "random.levelup");
}

const SUBCLASSES = [
  { id: "Minerador", desc: "Detector de mithril e pele de pedra no subsolo.", abilities: [{ k: "miner_scan", n: "⛏ Detectar Minérios", cost: 20, cd: 200 }, { k: "miner_skin", n: "🪨 Pele de Pedra", cost: 20, cd: 600 }] },
  { id: "Lenhador", desc: "Força da floresta e cura natural.", abilities: [{ k: "lumber_fury", n: "🌲 Fúria da Floresta", cost: 20, cd: 600 }, { k: "lumber_call", n: "🍃 Chamada da Natureza", cost: 25, cd: 400 }] },
  { id: "Explorador", desc: "Velocidade, salto e mapas do tesouro.", abilities: [{ k: "explorer_swift", n: "🧭 Passo do Viajante", cost: 15, cd: 600 }, { k: "explorer_treasure", n: "🗺 Marcar Tesouro", cost: 10, cd: 1200 }] },
  { id: "Lutador", desc: "Dano corpo a corpo e postura defensiva.", abilities: [{ k: "fighter_fist", n: "👊 Punho de Aço", cost: 20, cd: 200 }, { k: "fighter_stance", n: "🛡 Postura", cost: 20, cd: 600 }] },
  { id: "Comerciante", desc: "−1 no preço de tudo na Mira e sorte nos negócios.", abilities: [{ k: "merchant_luck", n: "🍀 Sorte do Mercado", cost: 10, cd: 600 }, { k: "merchant_bargain", n: "🪙 Pechincha (passiva)", cost: 0, cd: 0 }] }
];
async function subclassForm(p) {
  const cur = p.getDynamicProperty("aetheria_subclass") || "nenhuma";
  const f = new ActionFormData().title("🎓 Subclasse / Profissão").body(`Atual: §e${cur}§r\n\nAs subclasses são profissões secundárias: qualquer classe pode ter uma.`);
  for (const s of SUBCLASSES) f.button(`${s.id}\n${s.desc}`);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  p.setDynamicProperty("aetheria_subclass", SUBCLASSES[r.selection].id);
  msg(p, `§aProfissão escolhida: §e${SUBCLASSES[r.selection].id}§a! Fale com Kael para usar as habilidades dela.`);
  sound(p.dimension, p.location, "random.levelup");
}
function trySub(p, key, cd, cost, label) {
  const w = ready(p, key, cd);
  if (w > 0) { bar(p, `§c${label} em recarga: ${w}s`); return false; }
  if (cost > 0 && !spendMana(p, cost, label)) { cooldowns.delete(p.id + ":" + key); return false; }
  return true;
}
function minerScan(p) {
  if (minerScans.has(p.id)) { bar(p, "§e⛏ Varredura de minérios em andamento..."); return; }
  const dim = p.dimension, ox = Math.floor(p.location.x), oy = Math.floor(p.location.y), oz = Math.floor(p.location.z);
  const ORES = { "aetheria:mithril_ore": "Mithril", "aetheria:aco_ore": "Aço Rochoso", "aetheria:ambar_ore": "Âmbar", "aetheria:adamantita_ore": "Adamantita" };
  const coords = [];
  for (let dx = -28; dx <= 28; dx += 4) for (let dz = -28; dz <= 28; dz += 4) for (let y = oy - 32; y <= oy + 12; y += 3) coords.push({ x: ox + dx, y, z: oz + dz });
  let i = 0, best = null, bestD = 1e18;
  bar(p, "§b⛏ Varrendo minérios (fatiado para não travar no celular)...");
  const handle = system.runInterval(() => {
    const per = perfPresetOf(p) === "low" ? 80 : 200;
    const end = Math.min(coords.length, i + per);
    for (; i < end; i++) { const c = coords[i]; try { const b = dim.getBlock(c); if (b && ORES[b.typeId]) { const d2 = (c.x - ox) ** 2 + (c.z - oz) ** 2 + (c.y - oy) ** 2; if (d2 < bestD) { bestD = d2; best = { loc: b.location, name: ORES[b.typeId] }; } } } catch (e) {} }
    if (i >= coords.length) {
      system.clearRun(handle); minerScans.delete(p.id);
      if (best) { particles(dim, best.loc, "minecraft:endrod", 12); sound(dim, best.loc, "random.anvil_use"); msg(p, `§b⛏ ${best.name} detectado perto de §eX ${best.loc.x}, Y ${best.loc.y}, Z ${best.loc.z}§b!`); }
      else bar(p, "§cNenhum minério a 28 blocos. Profundidades: Aço −20..45 · Âmbar 5..65 · Mithril −55..−8 · Adamantita −55..−25.");
    }
  }, 1);
  minerScans.set(p.id, handle);
}
function subAbility(p, key) {
  const dim = p.dimension, loc = p.location;
  if (key === "merchant_bargain") { bar(p, "§e🪙 Pechincha ativa: −1 no preço de qualquer item da Mira."); return; }
  const defs = { miner_scan: [200, 20, "Detectar Minérios"], miner_skin: [600, 20, "Pele de Pedra"], lumber_fury: [600, 20, "Fúria da Floresta"], lumber_call: [400, 25, "Chamada da Natureza"], explorer_swift: [600, 15, "Passo do Viajante"], explorer_treasure: [1200, 10, "Marcar Tesouro"], fighter_fist: [200, 20, "Punho de Aço"], fighter_stance: [600, 20, "Postura"], merchant_luck: [600, 10, "Sorte do Mercado"] };
  const d = defs[key]; if (!d || !trySub(p, key, d[0], d[1], d[2])) return;
  try {
    if (key === "miner_scan") minerScan(p);
    else if (key === "miner_skin") p.addEffect("resistance", 400, { amplifier: 1 });
    else if (key === "lumber_fury") { p.addEffect("strength", 400, { amplifier: 1 }); p.addEffect("speed", 400, { amplifier: 0 }); }
    else if (key === "lumber_call") { p.addEffect("instant_health", 1, { amplifier: 2 }); p.addEffect("regeneration", 300, { amplifier: 1 }); particles(dim, loc, "minecraft:heart_particle", 10); }
    else if (key === "explorer_swift") { p.addEffect("speed", 600, { amplifier: 1 }); p.addEffect("jump_boost", 600, { amplifier: 0 }); }
    else if (key === "explorer_treasure") giveTreasure(p);
    else if (key === "fighter_fist") { damageArea(p, loc, 3.5, 13, "minecraft:basic_crit_particle"); p.addEffect("strength", 200, { amplifier: 0 }); }
    else if (key === "fighter_stance") p.addEffect("resistance", 400, { amplifier: 1 });
    else if (key === "merchant_luck") { const n = 1 + Math.floor(Math.random() * 3); addItem(p, "minecraft:emerald", n); awardXp(p, 10, "Sorte do Mercado"); msg(p, `§a🍀 O mercado sorriu: +${n} esmeralda(s)!`); }
  } catch (e) { bar(p, "§cA habilidade da profissão falhou aqui."); }
}
async function subAbilityForm(p) {
  const cur = p.getDynamicProperty("aetheria_subclass") || "";
  const s = SUBCLASSES.find(x => x.id === cur);
  if (!s) { msg(p, "§eEscolha uma subclasse/profissão com o Treinador Kael."); return; }
  const f = new ActionFormData().title(`🎓 ${s.id}`).body(s.desc + "\n\n" + summary(p));
  for (const a of s.abilities) f.button(`${a.n}\nMana ${a.cost}${a.cd ? ` · Recarga ${left(p, a.k)}s` : " · passiva"}`);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  subAbility(p, s.abilities[r.selection].k);
}

const EMOTES = [{ k: "dance", n: "💃 Dançar" }, { k: "wave", n: "👋 Acenar" }, { k: "bow", n: "🎩 Reverência" }, { k: "cheer", n: "🎉 Comemorar" }, { k: "spin", n: "🌀 Girar" }];
function emote(p, key) {
  try { p.playAnimation("animation.playeranim." + key, { blendOutTime: 0.2, stopExpression: "query.any_animation_finished || query.modified_move_speed > 0.1", controller: "aetheria_emote" }); } catch (e) {}
  if (key === "cheer") { particles(p.dimension, p.location, "minecraft:endrod", 6); sound(p.dimension, p.location, "random.levelup"); }
  bar(p, `§d🎬 ${EMOTES.find(e => e.k === key)?.n ?? key}`);
}
async function animatorForm(p) {
  const f = new ActionFormData().title("🎬 PlayerAnimator Mobile").body("Escolha um emote 3D (visível em 3ª pessoa e multiplayer, sem alterar sua skin!):");
  for (const e of EMOTES) f.button(e.n);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  emote(p, EMOTES[r.selection].k);
}

async function perfForm(p) {
  const preset = perfPresetOf(p), mode = hudModeOf(p);
  const modeLabel = mode === "card" ? "§aCard RPG Top-Left (3 linhas)" : mode === "compact" ? "§eBarra Compacta (1 linha)" : "§cOculto (apenas alertas)";
  const presetLabel = preset === "low" ? "§cBaixo (Android fraco)" : preset === "high" ? "§aAlto" : "§eMédio";
  const r = await openForm(p, () => new ActionFormData()
    .title("⚙ Layout HUD & Performance")
    .body(`• Layout do HUD: ${modeLabel}\n• Preset de performance: ${presetLabel}\n\nBaixo = sem partículas, HUD espaçado e scans fatiados (ideal p/ Android de entrada). Alto = tudo ligado. No Android, combine com Distância de Renderização 6–8 e Gráficos “Fancy” desligado nas configurações do jogo.`)
    .button("📱 HUD: Card RPG Top-Left (3 linhas)\n§8Barras de Vida/Mana + Reino + Dual Quick-Cast", UI_ICONS.hub_hud)
    .button("📱 HUD: Barra Compacta (1 linha)\n§8Econômica e discreta", UI_ICONS.hub_hud)
    .button("📱 HUD: Apenas Alertas de Combate\n§8Tela 100% limpa", UI_ICONS.hub_hud)
    .button(`🐢 Performance BAIXO${preset === "low" ? " ✓" : ""}\n§8Sem partículas · HUD 4s · scans leves`, "textures/items/performance_charm.png")
    .button(`⚡ Performance MÉDIO${preset === "med" ? " ✓" : ""}\n§8Partículas reduzidas · HUD 2s`, "textures/items/performance_charm.png")
    .button(`🚀 Performance ALTO${preset === "high" ? " ✓" : ""}\n§8Tudo ligado · HUD 1s`, "textures/items/performance_charm.png"));
  if (!r || r.canceled || r.selection === undefined) return;
  if (r.selection <= 2) {
    const nextMode = ["card", "compact", "off"][r.selection];
    p.setDynamicProperty("aetheria_hud_mode", nextMode);
    p.setDynamicProperty("aetheria_hud_off", nextMode === "off");
    msg(p, `§aLayout do HUD alterado para: §b${nextMode.toUpperCase()}§a.`);
  } else {
    const next = ["low", "med", "high"][r.selection - 3];
    p.setDynamicProperty("aetheria_perf_preset", next);
    world.setDynamicProperty("aetheria_perf_preset", next);
    world.setDynamicProperty("aetheria_perf", next === "low");
    msg(p, `§aPreset de performance: §e${next.toUpperCase()}§a (vale para o mundo/host).`);
  }
}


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


function spawnBoss(p) {
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
  if (lvl < 3) { msg(p, "§cO Golem Ancestral desperta apenas para aventureiros de Nível 3+. Suba de nível caçando goblins ou na Fenda Arcana!"); return; }
  const v = p.getViewDirection(); const x = p.location.x + v.x * 10, z = p.location.z + v.z * 10;
  try {
    const b = p.dimension.spawnEntity("aetheria:ancient_golem", { x, y: surfaceY(p.dimension, x, z), z });
    b.nameTag = "§4Golem Ancestral"; bosses.add(b);
    title(p, "§c⚠ GOLEM ANCESTRAL", "§7O guardião de pedra despertou!");
    sound(p.dimension, p.location, "random.explode");
  } catch (e) { msg(p, "§cNão foi possível despertar o chefe aqui. Tente um local aberto."); }
}

function spawnShadowQueen(p) {
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
  if (world.getDynamicProperty("aetheria_boss_down") !== true) { msg(p, "§cDerrote primeiro o Golem Ancestral."); return; }
  if (lvl < 8) { msg(p, "§cA Rainha Sombria só desperta para aventureiros de Nível 8+."); return; }
  const v = p.getViewDirection(); const x = p.location.x + v.x * 10, z = p.location.z + v.z * 10;
  try {
    const b = p.dimension.spawnEntity("aetheria:shadow_queen", { x, y: surfaceY(p.dimension, x, z), z });
    b.nameTag = "§5Rainha Sombria"; bosses.add(b);
    title(p, "§5🌑 RAINHA SOMBRIA", "§dAs sombras se curvam diante dela!");
    sound(p.dimension, p.location, "mob.evocation_illager.cast_spell");
  } catch (e) { msg(p, "§cNão foi possível despertar a Rainha aqui. Tente um local aberto."); }
}

function spawnEclipseArchon(p) {
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
  if (world.getDynamicProperty("aetheria_queen_down") !== true) { msg(p, "§cDerrote primeiro a Rainha Sombria para romper o selo astral."); return; }
  if (lvl < 12) { msg(p, "§cO Arconte do Eclipse exige Nível 12+."); return; }
  const v = p.getViewDirection(); const x = p.location.x + v.x * 11, z = p.location.z + v.z * 11;
  try {
    const b = p.dimension.spawnEntity("aetheria:eclipse_archon", { x, y: surfaceY(p.dimension, x, z), z });
    b.nameTag = "§b✦ Arconte do Eclipse ✦"; bosses.add(b);
    title(p, "§b✦ ARCONTE DO ECLIPSE ✦", "§eO céu escurece... o julgamento final começou!");
    sound(p.dimension, p.location, "mob.wither.spawn");
  } catch (e) { msg(p, "§cNão foi possível despertar o Arconte aqui. Tente um local aberto."); }
}

function giveTreasure(p) {
  let sp; try { sp = p.getSpawnPoint() ?? p.location; } catch (e) { sp = p.location; }
  const ang = Math.random() * Math.PI * 2, dist = 140 + Math.random() * 280;
  const x = Math.round(sp.x + Math.cos(ang) * dist), z = Math.round(sp.z + Math.sin(ang) * dist);
  p.setDynamicProperty("aetheria_treasure_x", x); p.setDynamicProperty("aetheria_treasure_z", z); p.setDynamicProperty("aetheria_treasure_state", 1);
  msg(p, `§e🗺 Mapa do tesouro marcado! Procure o brilho em §bX ${x}, Z ${z}§e (chegue perto para desenterrar).`);
}

function spawnNpcs(dim, origin) {
  const spots = [["aetheria:npc_elder", 3, 0, 0, "Ancião Rowan"], ["aetheria:npc_merchant", -3, 0, 2, "Mira — Mercador"], ["aetheria:npc_trainer", 0, 0, 4, "Treinador Kael"]];
  for (const [id, dx, , dz, name] of spots) {
    const x = origin.x + dx, z = origin.z + dz;
    try { const e = dim.spawnEntity(id, { x, y: surfaceY(dim, x, z), z }); e.nameTag = name; } catch (err) {}
  }
}

async function elderMenu(p) {
  const stage = p.getDynamicProperty("aetheria_quest") ?? 0, prog = p.getDynamicProperty("aetheria_quest_prog") ?? 0;
  if (stage === 2) { p.setDynamicProperty("aetheria_quest", 3); addItem(p, "aetheria:mithril_ingot", 3); addItem(p, "minecraft:diamond", 1); awardXp(p, 120, "Quest concluída"); msg(p, "§aAncião Rowan: 'Você derrotou os goblins! Tome esta recompensa.' §e+3 Mithril, +1 Diamante"); return; }
  const q2 = p.getDynamicProperty("aetheria_quest2") ?? 0, bossDown = world.getDynamicProperty("aetheria_boss_down") === true, queenDown = world.getDynamicProperty("aetheria_queen_down") === true, archonDown = world.getDynamicProperty("aetheria_archon_down") === true;
  const crystals = countItem(p, "minecraft:amethyst_shard");
  if (q2 === 1 && crystals >= 3) { takeItem(p, "minecraft:amethyst_shard", 3); p.setDynamicProperty("aetheria_quest2", 3); addItem(p, "aetheria:runestone_block", 2); addItem(p, "minecraft:diamond", 1); awardXp(p, 150, "Ritual concluído"); msg(p, "§aRowan: 'Os cristais brilham! O ritual está completo.' §e+2 Blocos de Runestone, +1 Diamante"); return; }
  let body = stage === 0 ? "Rowan: 'Os goblins do norte roubam nossas caravanas. Derrote 5 Batedores Goblins e volte. Recompensa: 3 barras de Mithril e 1 diamante.'" : stage === 1 ? `Rowan: 'Goblins derrotados: ${prog}/5. Eles surgem à noite ou na Fenda Arcana!'` : "Rowan: 'A terra treme a leste. Se estiver pronto (Nível 3+), desperte o Golem Ancestral.'";
  if (bossDown && q2 === 0) body += "\n\nRowan: 'O Golem caiu! Traga-me 3 Fragmentos de Amatista para o ritual.'";
  else if (q2 === 1) body += `\n\nRowan: 'Cristais com você: ${crystals}/3.'`;
  if (queenDown && !archonDown) body += "\n\n§bRowan: 'Além das sombras, o Arconte do Eclipse aguarda heróis de Nível 12+...'§r";
  if (archonDown) body += "\n\n§6Rowan: 'Você venceu o Arconte do Eclipse! Lenda eterna de Aetheria!'§r";
  const f = new ActionFormData()
    .title("🧙 Ancião Rowan")
    .body(body)
    .button(stage === 0 ? "Aceitar quest: Caça aos Goblins" : q2 === 0 && bossDown ? "Aceitar quest: Cristais do Ritual" : "Status das quests")
    .button("🏔 Despertar Golem Ancestral (Nv 3+)")
    .button("🌑 Despertar Rainha Sombria (Nv 8+)")
    .button("✦ Despertar Arconte do Eclipse (Nv 12+)")
    .button("🗺 Abrir Mapa de Aetheria");
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  if (r.selection === 0 && stage === 0) { p.setDynamicProperty("aetheria_quest", 1); p.setDynamicProperty("aetheria_quest_prog", 0); msg(p, "§aQuest aceita: derrote 5 Batedores Goblins."); }
  else if (r.selection === 0 && q2 === 0 && bossDown) { p.setDynamicProperty("aetheria_quest2", 1); msg(p, "§aQuest aceita: colete 3 Fragmentos de Amatista e volte."); }
  else if (r.selection === 1) spawnBoss(p);
  else if (r.selection === 2) spawnShadowQueen(p);
  else if (r.selection === 3) spawnEclipseArchon(p);
  else if (r.selection === 4) mapForm(p);
}

async function merchantMenu(p) {
  const f = new ActionFormData()
    .title("🛒 Mira — Mercador")
    .body(`Esmeraldas: §a${countItem(p, "minecraft:emerald")}§r · Mithril: §b${countItem(p, "aetheria:mithril_ingot")}§r\n\nCompre runas, cristais de fenda, portais e relíquias:`)
    .button("🌀 Núcleo de Portal Dimensional\n§85 esmeraldas · Coloque no chão da base", UI_ICONS.hub_portal)
    .button("🌀 Cristal da Fenda Arcana\n§84 esmeraldas", "textures/items/rift_crystal.png")
    .button("⚒ Martelo da Forja Rúnica\n§82 esmeraldas", "textures/items/runic_hammer.png")
    .button("🔵 Runa de Velocidade\n§83 esmeraldas", "textures/items/rune_speed.png")
    .button("🔴 Runa de Poder\n§83 esmeraldas", "textures/items/rune_power.png")
    .button("🟢 Runa de Vitalidade\n§83 esmeraldas", "textures/items/rune_vitality.png")
    .button("🟠 Runa de Chama\n§83 esmeraldas", "textures/items/rune_flame.png")
    .button("🏹 Arco do Crepúsculo\n§85 mithril", "textures/items/twilight_bow.png")
    .button("🐺 Amuleto do Companheiro\n§84 esmeraldas", "textures/items/companion_charm.png")
    .button("🌑 Totem Umbral\n§81 bloco de mithril", "textures/items/umbral_totem.png")
    .button("✦ Selo do Eclipse\n§82 blocos de mithril", "textures/items/eclipse_sigil.png")
    .button("🗺 Mapa do Tesouro\n§82 esmeraldas", "textures/items/aetheria_map.png")
    .button("🔩 Barra de Aço Rochoso\n§83 pepitas de mithril", "textures/items/aco_ingot.png")
    .button("🔮 Barra de Adamantita\n§81 bloco de mithril", "textures/items/adamantita_ingot.png");
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  const shop = [
    ["aetheria:portal_core_block", "minecraft:emerald", 5],
    ["aetheria:rift_crystal", "minecraft:emerald", 4],
    ["aetheria:runic_hammer", "minecraft:emerald", 2],
    ["aetheria:rune_speed", "minecraft:emerald", 3],
    ["aetheria:rune_power", "minecraft:emerald", 3],
    ["aetheria:rune_vitality", "minecraft:emerald", 3],
    ["aetheria:rune_flame", "minecraft:emerald", 3],
    ["aetheria:twilight_bow", "aetheria:mithril_ingot", 5],
    ["aetheria:companion_charm", "minecraft:emerald", 4],
    ["aetheria:umbral_totem", "aetheria:mithril_block", 1],
    ["aetheria:eclipse_sigil", "aetheria:mithril_block", 2],
    ["treasure", "minecraft:emerald", 2],
    ["aetheria:aco_ingot", "aetheria:mithril_nugget", 3],
    ["aetheria:adamantita_ingot", "aetheria:mithril_block", 1]
  ];
  const [item, pay, cost0] = shop[r.selection];
  const cost = p.getDynamicProperty("aetheria_subclass") === "Comerciante" ? Math.max(1, cost0 - 1) : cost0;
  if (item === "treasure") {
    if (takeItem(p, pay, cost)) giveTreasure(p);
    else msg(p, `§cVocê precisa de ${cost}x ${prettyId(pay)}.`);
    return;
  }
  if (takeItem(p, pay, cost)) { addItem(p, item, 1); msg(p, "§aCompra concluída!"); sound(p.dimension, p.location, "random.orb"); }
  else msg(p, `§cVocê precisa de ${cost}x ${prettyId(pay)}.`);
}

async function statsForm(p) {
  const combo = combos.get(p.id)?.n ?? 0;
  const elem = ELEMENTS[p.getDynamicProperty("aetheria_weapon_elem") || ""]?.label ?? "nenhum";
  const body = `${summary(p)}\n• Subclasse: ${p.getDynamicProperty("aetheria_subclass") || "nenhuma"} · Pontos: §d${p.getDynamicProperty("aetheria_points") ?? 0}§r\n• Magia Rápida (Agachar+Botão): §b${getQuickAbility(p)?.n ?? "nenhuma"}§r\n• Elemento da Forja: ${elem}\n• Árvore (4 Ramos) — Fúria Bélica ${skillTierSafe(p, "power")}/3 · Bastião Imortal ${skillTierSafe(p, "vital")}/3 · Fluxo Astral ${skillTierSafe(p, "arcane")}/3 · Senda do Caçador ${skillTierSafe(p, "wise")}/3\n\n• Fendas Arcanas vencidas: §d${p.getDynamicProperty("aetheria_rift_clears") ?? 0}§r\n• Combo atual: x${combo}\n• Quest Goblins: ${p.getDynamicProperty("aetheria_quest") ?? 0} (${p.getDynamicProperty("aetheria_quest_prog") ?? 0}/5)\n• Tesouro: ${p.getDynamicProperty("aetheria_treasure_state") === 1 ? `X ${p.getDynamicProperty("aetheria_treasure_x")}, Z ${p.getDynamicProperty("aetheria_treasure_z")}` : "nenhum ativo"}\n• Chefes: Golem [${world.getDynamicProperty("aetheria_boss_down") ? "§a✔§r" : "§7✖§r"}] · Rainha [${world.getDynamicProperty("aetheria_queen_down") ? "§a✔§r" : "§7✖§r"}] · Arconte [${world.getDynamicProperty("aetheria_archon_down") ? "§a✔§r" : "§7✖§r"}]\n• Lua Sangrenta: ${world.getDynamicProperty("aetheria_bloodmoon") === true ? "§cATIVA (XP x2)" : "inativa"}`;
  const f = new ActionFormData().title("📊 Ficha do Herói").body(body).button("Fechar");
  await openForm(p, () => f);
}

async function trainerMenu(p) {
  const f = new ActionFormData()
    .title("⚔ Treinador Kael")
    .body(summary(p) + `\nSubclasse: §e${p.getDynamicProperty("aetheria_subclass") || "nenhuma"}§r\n\nKael treina classes, profissões, conjuntos 3D e Forja Rúnica.`)
    .button("⚔ Escolher / trocar de classe", UI_ICONS.cls_guerreiro)
    .button("✨ Central RPG & Dual Quick-Cast", UI_ICONS.hub_skills)
    .button("⚒ Forja Rúnica (Raridade & Elementos)", UI_ICONS.hub_forge)
    .button("🛡 Conjunto 3D exclusivo da classe", UI_ICONS.hub_gear)
    .button("🎓 Escolher subclasse (profissão)", UI_ICONS.hub_tree)
    .button("🎓 Usar habilidade da subclasse", UI_ICONS.branch_arcane)
    .button("📊 Ficha completa do herói", UI_ICONS.hub_stats);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  if (r.selection === 0) classForm(p);
  else if (r.selection === 1) abilityForm(p);
  else if (r.selection === 2) forgeForm(p);
  else if (r.selection === 3) gearForm(p);
  else if (r.selection === 4) subclassForm(p);
  else if (r.selection === 5) subAbilityForm(p);
  else statsForm(p);
}

async function mapForm(p) {
  const sp = (() => { try { return p.getSpawnPoint() ?? p.location; } catch (e) { return p.location; } })();
  const f = new ActionFormData()
    .title("🗺 Mapa de Aetheria")
    .body("Viagem rápida instantânea:\n\n" + summary(p))
    .button("🏠 Vila Inicial (NPCs no spawn)", UI_ICONS.dim_overworld)
    .button("⛏ Montanhas de Mithril (+250, -180)", "textures/items/mithril_ingot.png")
    .button("🏔 Arena dos Chefões (+500, +320)", "textures/items/ancestral_totem.png")
    .button("🌀 Portal dos 4 Reinos (Nether / Éter / Abismo)", UI_ICONS.hub_portal)
    .button("🌀 Iniciar Fenda Arcana Aqui", UI_ICONS.hub_rift);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  if (r.selection === 3) { dimensionForm(p); return; }
  if (r.selection === 4) { riftForm(p); return; }
  const dest = r.selection === 0 ? sp : r.selection === 1 ? { x: sp.x + 250, z: sp.z - 180 } : { x: sp.x + 500, z: sp.z + 320 };
  const y = surfaceY(p.dimension, dest.x, dest.z);
  particles(p.dimension, p.location, "minecraft:endrod", 8);
  p.teleport({ x: dest.x, y, z: dest.z });
  msg(p, "§aViagem concluída!");
}

async function helpForm(p) {
  const f = new ActionFormData()
    .title("📖 Guia Aetheria RPG v4.0")
    .body(`§lAETHERIA RPG v4.0 — EDIÇÃO MOBILE§r\n\n• §bBotões Touch Nativos (sem Cheats!)§r — botões §6⚡1/⚡2 abaixo do botão de pular§r disparam suas Magias Rápidas instantaneamente sem tirar sua arma da mão (via slots 8/9 da hotbar; use §e!aetheria qtokens§r se precisar restaurar os emblemas).\n• §d8 Classes + Armas 3D 32x32 + Armadura Virtual§r — ao escolher sua classe você recebe sua arma 3D exclusiva e armadura virtual evolutiva (Nv 10/20).\n• §c🔥 Umbra Pyra (Nether Remake)§r — 8 novos blocos, 4 minérios/estruturas naturais, 3 monstros nativos (Demônio das Brasas, Rastejador de Magma, Ceifador de Almas) e catedral abobadada!\n• §b4 Chefões 3D Não-Humanoides§r — Golem Ancestral, Ignaroth, Rainha Sombria e Arconte do Eclipse com poderes especiais telegrafados!\n• §6⚒ Forja Rúnica & 🌀 Fenda Arcana§r — suba armas até §dMÍTICO +5§r e encare 5 ondas épicas!\n\n${summary(p)}`)
    .button("Entendi!");
  await openForm(p, () => f);
}

// ------------------------------------------------------------- eventos
world.afterEvents.playerSpawn.subscribe((ev) => {
  const p = ev.player;
  if (p.getDynamicProperty("aetheria_first") !== true) {
    p.setDynamicProperty("aetheria_first", true);
    p.setDynamicProperty("aetheria_level", 1);
    p.setDynamicProperty("aetheria_xp", 0);
    p.setDynamicProperty("aetheria_mana", 100);
    addItem(p, "aetheria:class_scroll", 1);
    addItem(p, "aetheria:ability_amulet", 1);
    addItem(p, "aetheria:dimensional_compass", 1);
    addItem(p, "aetheria:runic_hammer", 1);
    addItem(p, "aetheria:rift_crystal", 1);
    addItem(p, "aetheria:aetheria_map", 1);
    addItem(p, "aetheria:aetheria_guide", 1);
    addItem(p, "aetheria:animator_orb", 1);
    addItem(p, "minecraft:bread", 5);
    giveQuickCastTokens(p);
    system.runTimeout(() => {
      title(p, "§b⚔ AETHERIA RPG v4.0", "§eUmbra Pyra · 4 Bosses 3D · Quick-Cast Nativo!");
      msg(p, "§aBem-vindo a §bAetheria RPG v4.0§a! Use o §bPergaminho de Classe§a, o §dOrbe dos Reinos§a e os botões §e⚡1/⚡2§a abaixo do Pulo.");
    }, 30);
  }
  giveQuickCastTokens(p);
  const today = new Date().toDateString();
  if (ev.initialSpawn && p.getDynamicProperty("aetheria_daily") !== today) {
    if (p.getDynamicProperty("aetheria_daily") !== undefined) {
      addItem(p, "minecraft:bread", 2);
      addItem(p, "minecraft:emerald", 2);
      msg(p, "§e☀ Bônus diário: +2 pães, +2 esmeraldas!");
    }
    p.setDynamicProperty("aetheria_daily", today);
  }
  system.runTimeout(() => applyMaxHealth(p), 20);
  if (world.getDynamicProperty("aetheria_npcs") !== true) {
    system.runTimeout(() => {
      if (world.getDynamicProperty("aetheria_npcs") === true) return;
      try { world.setDynamicProperty("aetheria_npcs", true); spawnNpcs(p.dimension, p.location); } catch (e) {}
    }, 100);
  }
});

// --- Mochilas Portáteis v4.4 (5 tiers · armazenamento rápido via ActionFormData) ---
const BACKPACK_TIERS = {
  "aetheria:backpack_leather":   { key: "leather",   name: "Mochila de Couro",     slots: 27, icon: "textures/items/backpack_leather.png" },
  "aetheria:backpack_iron":      { key: "iron",      name: "Mochila de Ferro",     slots: 36, icon: "textures/items/backpack_iron.png" },
  "aetheria:backpack_gold":      { key: "gold",      name: "Mochila de Ouro",      slots: 45, icon: "textures/items/backpack_gold.png" },
  "aetheria:backpack_diamond":   { key: "diamond",   name: "Mochila de Diamante",  slots: 54, icon: "textures/items/backpack_diamond.png" },
  "aetheria:backpack_netherite": { key: "netherite", name: "Mochila de Netherita", slots: 54, icon: "textures/items/backpack_netherite.png", magnet: true }
};
const QUICK_STORE_IDS = new Set([
  "minecraft:raw_iron", "minecraft:iron_ingot", "minecraft:raw_gold", "minecraft:gold_ingot",
  "minecraft:raw_copper", "minecraft:copper_ingot", "minecraft:coal", "minecraft:diamond",
  "minecraft:emerald", "minecraft:lapis_lazuli", "minecraft:redstone", "minecraft:amethyst_shard",
  "minecraft:quartz", "minecraft:netherite_scrap", "minecraft:netherite_ingot",
  "minecraft:bone", "minecraft:rotten_flesh", "minecraft:string", "minecraft:gunpowder",
  "minecraft:ender_pearl", "minecraft:blaze_rod", "minecraft:blaze_powder", "minecraft:leather",
  "aetheria:raw_aco", "aetheria:aco_ingot", "aetheria:raw_mithril", "aetheria:mithril_ingot",
  "aetheria:mithril_nugget", "aetheria:raw_adamantita", "aetheria:adamantita_ingot", "aetheria:ambar",
  "aetheria:ignis_shard", "aetheria:ignis_ingot", "aetheria:aether_essence"
]);
function readBpStash(p, bpKey) {
  try {
    const raw = p.getDynamicProperty("aetheria_bp_" + bpKey);
    if (typeof raw !== "string" || !raw) return [];
    const arr = JSON.parse(raw);
    return Array.isArray(arr) ? arr.filter((e) => e && typeof e.id === "string" && e.amt > 0) : [];
  } catch (e) { return []; }
}
function writeBpStash(p, bpKey, list) {
  try { p.setDynamicProperty("aetheria_bp_" + bpKey, JSON.stringify(list)); return true; } catch (e) { return false; }
}
function bpNiceName(id) {
  return (id.split(":")[1] ?? id).replace(/_/g, " ");
}
function bpMaxStack(id) {
  try { return Math.max(1, new ItemStack(id, 1).maxAmount ?? 64); } catch (e) { return 1; }
}
async function backpackForm(p, bpId) {
  const meta = BACKPACK_TIERS[bpId];
  if (!meta) return;
  const stash = readBpStash(p, meta.key);
  const used = stash.length;
  const perk = meta.magnet ? "\n§6✦ Edição Netherita: §7resistente ao fogo · (Ímã nativo no Java Fabric v4.4)" : "";
  const f = new ActionFormData()
    .title(`🎒 ${meta.name}`)
    .body(`Espaço usado: §b${used}/${meta.slots}§r lotes empilháveis.${perk}\n\nGuarde minérios, drops e recursos sem lotar seu inventário!`)
    .button("⚡ Guardar Tudo (Minérios/Drops)", meta.icon)
    .button("📥 Guardar Item do Inventário", meta.icon)
    .button(`📤 Retirar Item (${used})`, meta.icon)
    .button("📦 Retirar Tudo", meta.icon);
  const r = await openForm(p, () => f);
  if (!r || r.canceled) return;
  if (r.selection === 0) {
    const c = inv(p); if (!c) return;
    let moved = 0;
    for (let i = 0; i < c.size; i++) {
      const st = c.getItem(i);
      if (!st || !QUICK_STORE_IDS.has(st.typeId)) continue;
      if (stash.length >= meta.slots && !stash.find((e) => e.id === st.typeId)) continue;
      const ex = stash.find((e) => e.id === st.typeId);
      if (ex) ex.amt += st.amount;
      else stash.push({ id: st.typeId, amt: st.amount });
      moved += st.amount;
      c.setItem(i, undefined);
    }
    if (moved > 0 && writeBpStash(p, meta.key, stash)) {
      sound(p.dimension, p.location, "random.pop");
      bar(p, `§a🎒 ${moved} item(ns) guardados na ${meta.name}!`);
    } else bar(p, "§eNenhum minério/drop elegível encontrado ou mochila cheia.");
  } else if (r.selection === 1) {
    const c = inv(p); if (!c) return;
    const picks = [];
    for (let i = 0; i < c.size; i++) {
      const st = c.getItem(i);
      if (!st || BACKPACK_TIERS[st.typeId] || st.typeId === "aetheria:quick_cast_1" || st.typeId === "aetheria:quick_cast_2") continue;
      picks.push({ slot: i, id: st.typeId, amt: st.amount });
    }
    if (!picks.length) { bar(p, "§eInventário sem itens elegíveis para guardar."); return; }
    const pf = new ActionFormData().title(`📥 Guardar em ${meta.name}`).body("Escolha uma pilha para mover para a mochila:");
    for (const pk of picks) pf.button(`${pk.amt}× ${bpNiceName(pk.id)}`, meta.icon);
    const pr = await openForm(p, () => pf);
    if (!pr || pr.canceled) return;
    const pk = picks[pr.selection];
    const st = c.getItem(pk.slot);
    if (!st || st.typeId !== pk.id) return;
    const ex = stash.find((e) => e.id === pk.id);
    if (!ex && stash.length >= meta.slots) { bar(p, "§cMochila cheia!"); return; }
    if (ex) ex.amt += st.amount;
    else stash.push({ id: pk.id, amt: st.amount });
    if (writeBpStash(p, meta.key, stash)) {
      c.setItem(pk.slot, undefined);
      sound(p.dimension, p.location, "random.pop");
      bar(p, `§aGuardou ${pk.amt}× ${bpNiceName(pk.id)}.`);
    } else bar(p, "§cLimite de armazenamento atingido.");
  } else if (r.selection === 2) {
    if (!stash.length) { bar(p, "§eSua mochila está vazia."); return; }
    const wf = new ActionFormData().title(`📤 Retirar de ${meta.name}`).body("Toque para retirar até 1 pilha de volta ao inventário:");
    for (const e of stash) wf.button(`${e.amt}× ${bpNiceName(e.id)}`, meta.icon);
    const wr = await openForm(p, () => wf);
    if (!wr || wr.canceled) return;
    const e = stash[wr.selection];
    if (!e) return;
    const take = Math.min(bpMaxStack(e.id), e.amt);
    addItem(p, e.id, take);
    e.amt -= take;
    const next = stash.filter((x) => x.amt > 0);
    writeBpStash(p, meta.key, next);
    sound(p.dimension, p.location, "random.pop");
    bar(p, `§aRetirou ${take}× ${bpNiceName(e.id)}.`);
  } else if (r.selection === 3) {
    if (!stash.length) { bar(p, "§eSua mochila está vazia."); return; }
    let moved = 0;
    for (const e of stash) {
      const cap = bpMaxStack(e.id);
      let rem = e.amt;
      while (rem > 0) { const n = Math.min(cap, rem); addItem(p, e.id, n); rem -= n; moved += n; }
    }
    writeBpStash(p, meta.key, []);
    sound(p.dimension, p.location, "random.pop");
    bar(p, `§aRetirou ${moved} item(ns) da ${meta.name}!`);
  }
}

world.afterEvents.itemUse.subscribe((ev) => {
  const p = ev.source, id = ev.itemStack?.typeId;
  if (!p || !id) return;
  if (BACKPACK_TIERS[id]) { backpackForm(p, id); return; }
  const w = weaponInfo(id);
  const myKey = CLASS_KEY[p.getDynamicProperty("aetheria_class")];
  if (w && w[0] !== "*" && w[0] !== myKey) {
    bar(p, "§cEsta arma pertence a outra classe.");
    return;
  }
  // Dual Quick-Cast Mobile: Agachar + Arma = ⚡1 · Agachar + Amuleto = ⚡2!
  if (w || id === "aetheria:ability_amulet") {
    if (p.isSneaking) {
      const qa = id === "aetheria:ability_amulet" ? getQuickAbility2(p) : getQuickAbility(p);
      if (qa) { useAbility(p, qa.k); return; }
    }
    abilityForm(p);
    return;
  }
  if (id === "aetheria:quick_cast_1") { castQuick(p, 1); return; }
  if (id === "aetheria:quick_cast_2") { castQuick(p, 2); return; }
  if (id === "aetheria:class_scroll") classForm(p);
  else if (id === "aetheria:dimensional_compass") dimensionForm(p);
  else if (id === "aetheria:aetheria_map") mapForm(p);
  else if (id === "aetheria:aetheria_guide") helpForm(p);
  else if (id === "aetheria:performance_charm") perfForm(p);
  else if (id === "aetheria:animator_orb") animatorForm(p);
  else if (id === "aetheria:runic_hammer") forgeForm(p);
  else if (id === "aetheria:rift_crystal") riftForm(p);
  else if (id === "aetheria:ancestral_totem") spawnBoss(p);
  else if (id === "aetheria:umbral_totem") spawnShadowQueen(p);
  else if (id === "aetheria:eclipse_sigil") spawnEclipseArchon(p);
  else if (id === "aetheria:companion_charm") {
    const wait = ready(p, "companion", 1200);
    if (wait > 0) bar(p, `§cCompanheiro em recarga: ${wait}s`);
    else {
      try {
        const wolf = p.dimension.spawnEntity("minecraft:wolf", { x: p.location.x + 1.5, y: p.location.y + 1, z: p.location.z });
        wolf.nameTag = "§e🐺 Guardião de Aetheria";
        try { wolf.addTag("aetheria_companion"); } catch (e) {}
        try { const t = wolf.getComponent(EntityComponentTypes.Tameable) ?? wolf.getComponent("minecraft:tameable"); if (t && typeof t.tame === "function") t.tame(p); } catch (e) {}
        msg(p, "§a🐺 Seu Guardião Lobo chegou!");
        sound(p.dimension, p.location, "mob.wolf.bark");
      } catch (e) { cooldowns.delete(p.id + ":companion"); msg(p, "§cNão foi possível invocar o companheiro aqui."); }
    }
  }
  else if (id.startsWith("aetheria:rune_")) {
    const eff = {
      "aetheria:rune_speed": ["speed", 600, 1],
      "aetheria:rune_power": ["strength", 600, 1],
      "aetheria:rune_vitality": ["regeneration", 600, 1],
      "aetheria:rune_flame": ["fire_resistance", 1200, 0]
    }[id];
    if (eff) {
      try { p.addEffect(eff[0], eff[1], { amplifier: eff[2] }); } catch (e) {}
      if (p.getGameMode?.() !== "creative") takeItem(p, id, 1);
      particles(p.dimension, p.location, "minecraft:endrod", 8);
      bar(p, "§b🔮 Runa consumida! (Dica: use a Forja Rúnica para gravar elementos permanentes na arma)");
    }
  }
});

world.beforeEvents.playerInteractWithEntity.subscribe((ev) => {
  const id = ev.target?.typeId;
  if (!id || !id.startsWith("aetheria:npc_")) return;
  ev.cancel = true;
  const p = ev.player;
  system.run(() => {
    if (id === "aetheria:npc_elder") elderMenu(p);
    else if (id === "aetheria:npc_merchant") merchantMenu(p);
    else if (id === "aetheria:npc_trainer") trainerMenu(p);
  });
});

world.afterEvents.entityDie.subscribe((ev) => {
  const dead = ev.deadEntity, src = ev.damageSource?.damagingEntity;
  if (!dead || !src || src.typeId !== "minecraft:player") return;
  const blood = world.getDynamicProperty("aetheria_bloodmoon") === true;
  const combo = combos.get(src.id)?.n ?? 0;
  if (combo >= 5) { awardXp(src, 20, `Combo x${combo}`); bar(src, `§6🔥 Bônus Combo x${combo}!`); }
  combos.delete(src.id);
  let xp = XP_TABLE[dead.typeId];
  if (xp) {
    if (blood) xp *= 2;
    awardXp(src, xp, (MOB_NAMES[dead.typeId] ?? "Monstro") + (blood ? " ☠ Lua Sangrenta x2" : ""));
    try { for (const q of world.getPlayers({ location: src.location, maxDistance: 16 })) if (q.id !== src.id) awardXp(q, Math.floor(xp / 2), "XP de grupo"); } catch (e) {}
  }
  if (dead.typeId === "aetheria:goblin_scout" && (src.getDynamicProperty("aetheria_quest") ?? 0) === 1) {
    const n = (src.getDynamicProperty("aetheria_quest_prog") ?? 0) + 1;
    src.setDynamicProperty("aetheria_quest_prog", n);
    if (n >= 5) { src.setDynamicProperty("aetheria_quest", 2); msg(src, "§aQuest pronta! Volte ao Ancião Rowan no spawn."); }
    else bar(src, `§eGoblins: ${n}/5`);
  }
  if (dead.typeId === "aetheria:ancient_golem" && !dead.hasTag?.("aetheria_rift_mob")) {
    world.setDynamicProperty("aetheria_boss_down", true);
    addItem(src, "aetheria:runeblade", 1);
    addItem(src, "aetheria:runestone_block", 4);
    title(src, "§6🏆 GOLEM DERROTADO!", "§e+Lâmina Rúnica & 4 Runestones");
  }
  if (dead.typeId === "aetheria:shadow_queen") {
    world.setDynamicProperty("aetheria_queen_down", true);
    addItem(src, "aetheria:mithril_block", 1);
    addItem(src, "aetheria:runestone_block", 8);
    addItem(src, "aetheria:eclipse_sigil", 1);
    title(src, "§d🏆 RAINHA DERROTADA!", "§bVocê obteve o Selo do Eclipse!");
  }
  if (dead.typeId === "aetheria:ignis_overlord") {
    world.setDynamicProperty("aetheria_ignis_down", true);
    addItem(src, "aetheria:ignis_greatsword", 1, (st) => {
      st.nameTag = "§c🔥 Espada Infernal de Ignis [LENDÁRIO]";
      st.setLore(["§7Relíquia do Submundo — Todas as Classes", "§7Dano Base: §c19 §7· Incendeia inimigos em área"]);
    });
    addItem(src, "aetheria:ignis_ingot", 3);
    title(src, "§c🔥 IGNAROTH DERROTADO!", "§6Espada Infernal de Ignis conquistada!");
  }
  if (dead.typeId === "aetheria:eclipse_archon") {
    world.setDynamicProperty("aetheria_archon_down", true);
    addItem(src, "aetheria:celestial_blade", 1, (st) => {
      st.nameTag = "§d✦ Lâmina Celestial de Aetheria [MÍTICO]";
      st.setLore([
        "§7Relíquia Suprema — Compatível com Todas as Classes",
        "§7Dano Base: §b22 §7· Poder Cósmico: §a+20%",
        "§b» Golpes invocam luz estelar nos inimigos",
        "§e» Agache + Botão: Dispara sua Magia Rápida"
      ]);
    });
    addItem(src, "aetheria:adamantita_ingot", 3);
    addItem(src, "aetheria:runestone_block", 12);
    title(src, "§b✦ ECLIPSE VENCIDO! ✦", "§dRelíquia Mítica: Lâmina Celestial obtida!");
    msg(src, "§b✦ O ARCONTE DO ECLIPSE CAIU! Você conquistou a §dLâmina Celestial de Aetheria§b!");
  }
});

// Combos + Efeitos Elementais da Forja Rúnica + Lâmina Celestial + Roubo de Vida Vampiro
world.afterEvents.entityHitEntity?.subscribe((ev) => {
  const p = ev.damagingEntity, t = ev.hitEntity;
  if (!p || p.typeId !== "minecraft:player" || !t || t.typeId.startsWith("aetheria:npc_")) return;

  // Combo
  if (t.typeId.startsWith("aetheria:") || t.hasTag?.("aetheria_rift_mob")) {
    const now = system.currentTick, cur = combos.get(p.id);
    const n = cur && now - cur.last < 70 ? Math.min(99, cur.n + 1) : 1;
    combos.set(p.id, { n, last: now });
    if (n >= 3) bar(p, `§6🔥 Combo x${n}`, 30);
  }

  // Vampiro Set Life Steal
  if (p.getDynamicProperty("aetheria_class") === "Vampiro") {
    const g = gearOf(p);
    if (g.pieces >= 2) {
      try { const h = p.getComponent(EntityComponentTypes.Health); h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + (g.pieces >= 4 ? 1 : 0.5) * g.tier)); } catch (e) {}
    }
  }

  // Arma equipada: Lâmina Celestial e Elementos da Forja Rúnica
  try {
    const eq = p.getComponent(EntityComponentTypes.Equippable);
    const main = eq?.getEquipment(EquipmentSlot.Mainhand);
    if (!main || !isForgeableWeapon(main.typeId)) return;

    if (main.typeId === "aetheria:celestial_blade") {
      particles(t.dimension, t.location, "minecraft:endrod", 6);
      try { t.applyDamage(5, { cause: EntityDamageCause.magic, damagingEntity: p }); } catch (e) {}
    } else if (main.typeId === "aetheria:ignis_greatsword" || main.typeId === "aetheria:ignis_battleaxe") {
      try { t.setOnFire(5, true); } catch (e) {}
      particles(t.dimension, t.location, "minecraft:basic_flame_particle", 6);
    } else if (main.typeId === "aetheria:aether_lance") {
      particles(t.dimension, t.location, "minecraft:endrod", 5);
      try { t.applyImpulse({ x: 0, y: 0.45, z: 0 }); } catch (e) {}
    }

    const elem = p.getDynamicProperty("aetheria_weapon_elem");
    if (elem === "flame") {
      try { t.setOnFire(4, true); } catch (e) {}
      particles(t.dimension, t.location, "minecraft:basic_flame_particle", 4);
    } else if (elem === "bolt") {
      particles(t.dimension, t.location, "minecraft:basic_crit_particle", 5);
      buff(p, "speed", 1);
    } else if (elem === "blood") {
      try { const h = p.getComponent(EntityComponentTypes.Health); h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + 1.5)); } catch (e) {}
      particles(t.dimension, t.location, "minecraft:heart_particle", 2);
    } else if (elem === "force") {
      try { t.applyDamage(3, { cause: EntityDamageCause.entityAttack, damagingEntity: p }); } catch (e) {}
    }
  } catch (e) {}
});

// Diagnóstico de compatibilidade (útil no Android, onde não há console visível)
async function diagForm(p) {
  const has = (label, ok) => `${ok ? "§a✔" : "§c✖"} ${label}`;
  let top = false, eqOk = false, near = "?";
  try { top = typeof p.dimension.getTopmostBlock === "function"; } catch (e) {}
  try { eqOk = !!p.getComponent(EntityComponentTypes.Equippable); } catch (e) {}
  try { near = p.dimension.getEntities({ location: p.location, maxDistance: 32 }).length; } catch (e) {}
  let dynBytes = "?"; try { dynBytes = world.getDynamicPropertyTotalByteCount?.() ?? "?"; } catch (e) {}
  const body = [
    has("Combos/Forja (entityHitEntity)", !!world.afterEvents.entityHitEntity),
    has("Comandos /scriptevent", !!system.afterEvents.scriptEventReceive),
    has("Comandos por chat !aetheria", !!world.beforeEvents.chatSend),
    has("getTopmostBlock (teleportes)", top),
    has("getDay (Lua Sangrenta)", typeof world.getDay === "function"),
    has("playAnimation (PlayerAnimator)", typeof p.playAnimation === "function"),
    has("Atalhos por gesto (playerButtonInput)", !!world.afterEvents.playerButtonInput),
    has("Equippable (trava de nível)", eqOk),
    "",
    `Preset: §e${perfPresetOf(p)}§r · HUD: §e${hudModeOf(p)}§r · Jogadores: §e${world.getPlayers().length}§r`,
    `Chefes rastreados: §e${bosses.size}§r · Entidades a ≤32 blocos: §e${near}§r`,
    `Bytes em dynamic properties (mundo): §e${dynBytes}§r`,
    "",
    "Se algo estiver ✖, o recurso ligado a ele fica desativado sem travar o addon. Tire um print desta tela ao reportar problemas no Android."
  ].join("\n");
  const f = new ActionFormData().title("🩺 Diagnóstico Android/Compatibilidade").body(body).button("Fechar");
  await openForm(p, () => f);
}
const BOSS_TYPES = new Set(["aetheria:ancient_golem", "aetheria:shadow_queen", "aetheria:eclipse_archon", "aetheria:ignis_overlord"]);
function addonCommand(p, cmd) {
  const cmds = {
    help: helpForm, classes: classForm, skills: abilityForm, perf: perfForm, diag: diagForm,
    boss: spawnBoss, queen: spawnShadowQueen, archon: spawnEclipseArchon, ignaroth: spawnIgnisOverlord,
    stats: statsForm, tree: skillForm, sub: subclassForm, emote: animatorForm,
    forge: forgeForm, rift: riftForm, reinos: dimensionForm, portal: dimensionForm,
    qcast1: (p) => castQuick(p, 1), qcast2: (p) => castQuick(p, 2),
    qtokens: (p) => { giveQuickCastTokens(p, true); bar(p, "§a⚡ Emblemas Quick-Cast restaurados nos slots 8 e 9!"); }
  };
  const fn = cmds[cmd]; if (!fn) return false; fn(p); return true;
}
try { world.afterEvents.entitySpawn?.subscribe((ev) => { const e = ev.entity; if (e && BOSS_TYPES.has(e.typeId)) bosses.add(e); }); } catch (e) {}
// Comandos via /scriptevent aetheria:help (exige cheats) — assinatura protegida
system.afterEvents.scriptEventReceive?.subscribe((ev) => {
  const p = ev.sourceEntity;
  if (!p || p.typeId !== "minecraft:player" || !ev.id.startsWith("aetheria:")) return;
  addonCommand(p, ev.id.slice(9));
});
// Comandos via chat !aetheria (sem cheats; fallback oficial)
try {
  world.beforeEvents.chatSend?.subscribe((ev) => {
    const m = ev.message.trim(); if (!m.startsWith("!aetheria")) return;
    const cmd = m.slice(9).trim().split(/\s+/)[0];
    if (addonCommand(ev.sender, cmd)) { try { ev.cancel = true; } catch (e) {} }
  });
} catch (e) {}

// Quick-Cast nativo mobile (sem Cheats): botões ⚡1/⚡2 selecionam slot 9/8 -> dispara skill e volta à arma!
try {
  world.afterEvents.playerHotbarSelectedSlotChange?.subscribe((ev) => {
    const p = ev.player;
    if (!p || p.typeId !== "minecraft:player") return;
    const item = ev.itemStack ?? inv(p)?.getItem(ev.newSlotSelected);
    const id = item?.typeId;
    if (id !== "aetheria:quick_cast_1" && id !== "aetheria:quick_cast_2") return;
    castQuick(p, id === "aetheria:quick_cast_1" ? 1 : 2);
    const prev = ev.previousSlotSelected;
    const prevId = typeof prev === "number" ? inv(p)?.getItem(prev)?.typeId : undefined;
    const back = (typeof prev === "number" && prev >= 0 && prev <= 8 && prev !== ev.newSlotSelected && prevId !== "aetheria:quick_cast_1" && prevId !== "aetheria:quick_cast_2") ? prev : 0;
    try { p.selectedSlotIndex = back; } catch (e) {}
  });
} catch (e) {}

// Atalhos por gesto (fallback dos botões ⚡1/⚡2 na tela): Pular agachado = ⚡1 · Agachar caindo = ⚡2
try {
  world.afterEvents.playerButtonInput?.subscribe((ev) => {
    if (ev.newButtonState !== "Pressed") return;
    const p = ev.player; if (!p || p.typeId !== "minecraft:player") return;
    if (ev.button === "Jump" && p.isSneaking) castQuick(p, 1);
    else if (ev.button === "Sneak") { let vy = 0; try { vy = p.getVelocity?.().y ?? 0; } catch (e) {} if (vy < -0.05) castQuick(p, 2); }
  });
} catch (e) {}

// ---------------------------------------------- loop escalonado (alta performance mobile)
let tick = 0;
system.runInterval(() => {
  tick += 10;
  const players = world.getPlayers();

  if (tick % 20 === 0) {
    // 1. Trava de nível + regeneração de mana + HUD Ao Vivo Mobile
    for (const p of players) {
      const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
      try {
        const eq = p.getComponent(EntityComponentTypes.Equippable);
        if (eq) {
          for (const slot of [EquipmentSlot.Mainhand, EquipmentSlot.Offhand, EquipmentSlot.Head, EquipmentSlot.Chest, EquipmentSlot.Legs, EquipmentSlot.Feet]) {
            const it = eq.getEquipment(slot);
            if (!it) continue;
            const req = LEVEL_REQ[it.typeId.split(":")[1]] ?? 0;
            if (req > lvl) {
              const copy = it.clone();
              const c = inv(p);
              const leftOver = c ? c.addItem(copy) : copy;
              if (leftOver) { try { p.dimension.spawnItem(leftOver, p.location); } catch (e) {} }
              eq.setEquipment(slot, undefined);
              const now = system.currentTick;
              if ((gearWarn.get(p.id) ?? -1) < now) {
                gearWarn.set(p.id, now + 400);
                msg(p, `§c🔒 ${prettyId(it.typeId)} requer Nível ${req} (você está no ${lvl}).`);
              }
            }
          }
        }
      } catch (e) {}

      // Regeneração de Mana (gearOf uma única vez por jogador/tick)
      const curMana = p.getDynamicProperty("aetheria_mana") ?? 100;
      const gNow = p.getDynamicProperty("aetheria_class") === "Mago" ? gearOf(p) : null;
      const newMana = Math.min(100, curMana + 2 + skillTierSafe(p, "arcane") + (gNow && gNow.pieces >= 2 ? gNow.tier : 0));
      if (newMana !== curMana) p.setDynamicProperty("aetheria_mana", newMana);

      // HUD RPG Ao Vivo Top-Left FIXO (JSON UI 9-slice): alertas de combate aparecem dentro do card, sem escondê-lo
      const hudInt = perfPresetOf(p) === "low" ? 80 : perfPresetOf(p) === "high" ? 20 : 40;
      const alertNow = hudAlerts.get(p.id);
      const alertTxt = alertNow && alertNow.until > system.currentTick ? alertNow.text : "";
      const alertFresh = !!alertTxt && hudAlertShown.get(p.id) !== alertNow.until;
      if (hudModeOf(p) !== "off" && ((hudNext.get(p.id) ?? 0) <= system.currentTick || alertFresh)) {
        hudNext.set(p.id, system.currentTick + hudInt);
        if (alertTxt) hudAlertShown.set(p.id, alertNow.until);
        const cls = p.getDynamicProperty("aetheria_class");
        if (cls) {
          let hpCur = 20, hpMax = 20;
          try { const h = p.getComponent(EntityComponentTypes.Health); if (h) { hpCur = h.currentValue; hpMax = h.effectiveMax; } } catch (e) {}
          const q1 = getQuickAbility(p), q2 = getQuickAbility2(p);
          const q1Short = q1 ? q1.n.split(" ").slice(1).join(" ") : "";
          const q2Short = q2 ? q2.n.split(" ").slice(1).join(" ") : "";
          const rift = activeRifts.get(p.id);
          const extra = rift ? ` §d🌀${rift.wave}/5 (${rift.entities.filter(valid).length})` : (world.getDynamicProperty("aetheria_bloodmoon") ? " §4🌑x2" : "");
          const txt = formatHudCard(p, cls, lvl, hpCur, hpMax, newMana, q1Short, q1 ? left(p, q1.k) : 0, q2Short, q2 ? left(p, q2.k) : 0, currentRealm(p), extra, classStageOf(p), alertTxt);
          if (txt && hudLast.get(p.id) !== txt) { hudLast.set(p.id, txt); try { p.onScreenDisplay.setActionBar(txt); } catch (e) {} }
        }
      }

      // Progresso da Fenda Arcana
      const rift = activeRifts.get(p.id);
      if (rift) {
        const dx = p.location.x - rift.center.x, dz = p.location.z - rift.center.z;
        if (dx * dx + dz * dz > 2200) {
          for (const e of rift.entities) if (valid(e)) { try { e.remove(); } catch (err) {} }
          activeRifts.delete(p.id);
          msg(p, "§c🌀 Você se afastou demais e a Fenda Arcana se fechou.");
        } else {
          rift.entities = rift.entities.filter(valid);
          if (rift.entities.length === 0) {
            if (rift.wave < 5) {
              rift.wave++;
              awardXp(p, 45 * rift.wave, `Onda ${rift.wave - 1} vencida`);
              addItem(p, "minecraft:emerald", 1);
              spawnRiftWave(p, rift);
            } else {
              activeRifts.delete(p.id);
              const clears = (p.getDynamicProperty("aetheria_rift_clears") ?? 0) + 1;
              p.setDynamicProperty("aetheria_rift_clears", clears);
              awardXp(p, 450, "Fenda Arcana Concluída!");
              addItem(p, "aetheria:mithril_ingot", 4);
              addItem(p, "minecraft:emerald", 6);
              addItem(p, clears % 2 === 0 ? "aetheria:adamantita_ingot" : "aetheria:rune_power", 1);
              title(p, "§6🏆 FENDA CONQUISTADA!", `§a+450 XP, +4 Mithril, +6 Esmeraldas (Total: ${clears})`);
              sound(p.dimension, p.location, "random.levelup");
            }
          }
        }
      }
    }
  }

  if (tick % 40 === 0) {
    for (const p of players) { try { applySet(p); } catch (e) {} }
  }

  if (tick % 200 === 0) {
    for (const p of players) {
      const cls = p.getDynamicProperty("aetheria_class"), lvl = p.getDynamicProperty("aetheria_level") ?? 1, amp = lvl >= 10 ? 1 : 0;
      try {
        if (cls === "Guerreiro" && lvl >= 5) p.addEffect("strength", 220, { amplifier: amp });
        else if (cls === "Mago" && lvl >= 5) p.addEffect("regeneration", 220, { amplifier: 0 });
        else if (cls === "Arqueiro" && lvl >= 5) p.addEffect("speed", 220, { amplifier: amp });
        else if (cls === "Paladino" && lvl >= 5) p.addEffect("resistance", 220, { amplifier: 0 });
        else if (cls === "Bruxo" && lvl >= 5) {
          for (const e of p.dimension.getEntities({ location: p.location, maxDistance: 6 })) {
            if (e.id !== p.id && !e.typeId.startsWith("aetheria:npc_") && e.typeId !== "minecraft:player") {
              try { e.addEffect("poison", 120, { amplifier: 0 }); } catch (err) {}
            }
          }
        }
        else if (cls === "Vampiro") {
          let night = false;
          try { const t = world.getTimeOfDay?.(); night = typeof t === "number" && t > 13000; } catch (e) {}
          if (night || world.getDynamicProperty("aetheria_bloodmoon") === true) p.addEffect("regeneration", 220, { amplifier: lvl >= 5 ? 1 : 0 });
        }
        else if (cls === "Bardo" && lvl >= 5) {
          for (const q of world.getPlayers({ location: p.location, maxDistance: 10 })) { try { q.addEffect("regeneration", 220, { amplifier: 0 }); } catch (e) {} }
        }
        else if (cls === "Assassino" && lvl >= 5 && p.isSneaking) p.addEffect("speed", 220, { amplifier: 1 });

        const sub = p.getDynamicProperty("aetheria_subclass");
        if (sub === "Minerador" && p.location.y < 20) p.addEffect("resistance", 220, { amplifier: 0 });
        else if (sub === "Lenhador" && p.location.y >= 60) p.addEffect("regeneration", 220, { amplifier: 0 });
        else if (sub === "Explorador") p.addEffect("speed", 220, { amplifier: 0 });
        else if (sub === "Lutador") p.addEffect("strength", 220, { amplifier: 0 });
      } catch (e) {}
    }
  }

  if (tick % 60 === 0) {
    // Mecânicas dos chefões rastreados (spawn/evento). Reconciliação completa só a cada ~60 s.
    if (tick % 1200 === 0) {
      for (const type of BOSS_TYPES) {
        try { for (const e of world.getDimension("overworld").getEntities({ type })) if (![...bosses].some(b => b.id === e.id)) bosses.add(e); } catch (e) {}
      }
    }
    for (const b of [...bosses]) {
      if (!valid(b)) { bosses.delete(b); continue; }
      const now = system.currentTick;
      if ((bossCd.get(b.id) ?? 0) > now) continue;
      const isArchon = b.typeId === "aetheria:eclipse_archon";
      const isQueen = b.typeId === "aetheria:shadow_queen";
      let near = false;
      try {
        for (const p of world.getPlayers({ location: b.location, maxDistance: isArchon ? 9 : 7 })) {
          near = true;
          try {
            p.applyDamage(isArchon ? 13 : 10, { cause: EntityDamageCause.entityAttack, damagingEntity: b });
            const d = p.location;
            p.applyKnockback(d.x - b.location.x, d.z - b.location.z, isArchon ? 1.7 : 1.4, 0.6);
          } catch (e) {}
        }
      } catch (e) {}
      if (near) {
        bossCd.set(b.id, now + (isArchon ? 85 : 100));
        particles(b.dimension, b.location, isArchon ? "minecraft:endrod" : "minecraft:explosion_particle", 8);
        sound(b.dimension, b.location, "random.explode");
      }
      try {
        const h = b.getComponent(EntityComponentTypes.Health);
        if (!h) continue;
        const ratio = h.currentValue / h.effectiveMax;
        if (ratio < 0.65 && b.getDynamicProperty("summoned") !== true) {
          b.setDynamicProperty("summoned", true);
          const minion = isArchon ? "aetheria:crystal_golem" : isQueen ? "aetheria:shadow_skeleton" : "aetheria:crystal_golem";
          for (let i = 0; i < 3; i++) b.dimension.spawnEntity(minion, { x: b.location.x + (i - 1) * 3, y: b.location.y + 1, z: b.location.z + 2 });
          if (isQueen || isArchon) {
            const pl = world.getPlayers({ location: b.location, maxDistance: 24 })[0];
            if (pl) b.teleport({ x: pl.location.x + 3, y: pl.location.y + 1, z: pl.location.z });
          }
          for (const pl of world.getPlayers({ location: b.location, maxDistance: 32 })) {
            msg(pl, isArchon ? "§b✦ FASE 2: O Arconte rasga o espaço e convoca Guardiões Astrais!" : isQueen ? "§5A Rainha invoca Esqueletos Sombrios e pisca até você!" : "§cO Golem invoca Golems de Cristal!");
          }
        }
        if (isArchon && ratio < 0.30 && b.getDynamicProperty("phase3") !== true) {
          b.setDynamicProperty("phase3", true);
          for (let i = 0; i < 3; i++) b.dimension.spawnEntity("aetheria:shadow_skeleton", { x: b.location.x + (i - 1) * 2.5, y: b.location.y + 1, z: b.location.z - 2 });
          for (const pl of world.getPlayers({ location: b.location, maxDistance: 36 })) {
            title(pl, "§b✦ ECLIPSE TOTAL! ✦", "§cFase Final do Arconte!");
            particles(pl.dimension, pl.location, "minecraft:endrod", 16);
          }
        }
      } catch (e) {}
    }
  }

  if (tick % 40 === 0) {
    try {
      const t = world.getTimeOfDay(), night = t > 13000 && t < 23000, day = world.getDay(), blood = world.getDynamicProperty("aetheria_bloodmoon") === true;
      if (night && world.getDynamicProperty("aetheria_moon_day") !== day) {
        world.setDynamicProperty("aetheria_moon_day", day);
        if (Math.random() < 0.25) {
          world.setDynamicProperty("aetheria_bloodmoon", true);
          for (const p of players) { title(p, "§4🌑 LUA SANGRENTA", "§cXP em dobro durante toda a noite!"); sound(p.dimension, p.location, "mob.evocation_illager.cast_spell"); }
        }
      } else if (!night && blood) {
        world.setDynamicProperty("aetheria_bloodmoon", false);
        for (const p of players) msg(p, "§a☀ A Lua Sangrenta se dissipou.");
      }
    } catch (e) {}

    for (const p of players) {
      if (p.getDynamicProperty("aetheria_treasure_state") === 1) {
        const dx = p.location.x - (p.getDynamicProperty("aetheria_treasure_x") ?? 1e9), dz = p.location.z - (p.getDynamicProperty("aetheria_treasure_z") ?? 1e9);
        if (dx * dx + dz * dz < 25) {
          p.setDynamicProperty("aetheria_treasure_state", 2);
          addItem(p, "aetheria:mithril_ingot", 2); addItem(p, "minecraft:emerald", 3); addItem(p, "minecraft:diamond", 1);
          if (Math.random() < 0.5) addItem(p, "aetheria:rune_power", 1);
          awardXp(p, 100, "Tesouro encontrado");
          particles(p.dimension, p.location, "minecraft:endrod", 14);
          sound(p.dimension, p.location, "random.levelup");
          title(p, "§6💰 TESOURO ENCONTRADO!", "§e+2 Mithril, +3 Esmeraldas, +1 Diamante");
        }
      }
    }
  }

  if (tick % 1200 === 0 && !perfMode()) {
    for (const p of players) {
      try {
        const near = p.dimension.getEntities({ type: "aetheria:goblin_scout", location: p.location, maxDistance: 48 }).length;
        if (near < 5 && Math.random() < 0.6) {
          const a = Math.random() * Math.PI * 2, x = p.location.x + Math.cos(a) * 24, z = p.location.z + Math.sin(a) * 24;
          p.dimension.spawnEntity("aetheria:goblin_scout", { x, y: surfaceY(p.dimension, x, z), z });
        }
      } catch (e) {}
    }
  }
  tickDimensions(tick);
  tickBossPowers(tick);
}, 10);
